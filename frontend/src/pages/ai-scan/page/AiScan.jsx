import { createLatestRun } from '../utils/latestRun';
import { enhancedAllowed, sourceOf } from '../utils/enhancedSteps';
import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { MdHistory } from 'react-icons/md';

import { Button, Notice, PageHeader } from '../../../components/index';
import { useAuth } from '../../../middleware/AuthContext';
import { useActiveFarm } from '../../../context/activeFarmContext';
import { isFarmMissingError } from '../../../utils/farmMissingHandler';
import { useScanCache, getCachedScan, fileToBase64 } from '../hooks/useScanCache';
import { useDetection } from '../hooks/useDetection';
import { useAiPrediction } from '../hooks/useAiPrediction';
import { createScanSession } from '../api/scanSession';
import { validateScanImage } from '../api/scanValidation';
import { prepareUpload } from '../../../utils/imagePrep';
import {
  CameraCaptureModal,
  EnhancedScanFlow,
  FarmRequiredModal,
  NoActiveFarmNotice,
  ResultsView,
  ReportedSymptomsPicker,
  ScanMethodSelector,
  ScanModeSelector,
  ScanningView,
} from '../components/index';

const DEFAULT_IMAGE_TYPE = 'FRONT';
const ANGLES = ['FRONT', 'BACK', 'LEFT', 'RIGHT'];

export default function AiScan() {
  const navigate = useNavigate();
  const { activeFarmId } = useActiveFarm();
  const { user } = useAuth();
  const farmId = activeFarmId;
  const userId = user?.id;

  const initialCache = farmId && userId ? getCachedScan(userId, farmId) : null;

  const [scanState, setScanState] = useState(initialCache ? 'results' : 'scanning');
  const [previewUrl, setPreviewUrl] = useState(initialCache?.previewUrl ?? null);
  const [resultData, setResultData] = useState(
    initialCache
      ? { detectionData: initialCache.detectionData, predictionData: initialCache.predictionData }
      : null
  );
  const [errorMsg, setErrorMsg] = useState(null);
  const [showFarmModal, setShowFarmModal] = useState(false);
  const [cameraOpen, setCameraOpen] = useState(false);
  const [multiAngle, setMultiAngle] = useState(false);
  const [scanMode, setScanMode] = useState('multiple'); // 'single' | 'multiple'
  const [scanMethod, setScanMethod] = useState('quick'); // 'quick' (one photo) | 'enhanced' (two photos); separate from scanMode
  const [validation, setValidation] = useState(null);
  const [reportedSymptoms, setReportedSymptoms] = useState([]);
  const [angle, setAngle] = useState('FRONT');
  const [photos, setPhotos] = useState([]);
  const [busy, setBusy] = useState(false);
  // Which real request is in flight: 'detecting' (validate + detect + weight) or 'analyzing' (health review).
  const [phase, setPhase] = useState(null);
  const [providerNotice, setProviderNotice] = useState(null);
  const [stageNotice, setStageNotice] = useState(null);
  const submitting = useRef(false);
  // Identifies the newest photo the person chose. Anything still running for an older choice is
  // ignored when it finishes, so a slow or stale answer can never overwrite the current photo.
  const latestRun = useRef(createLatestRun());
  const prepAbort = useRef(null); // cancels photo optimisation when another photo is chosen or the page is left
  useEffect(() => () => prepAbort.current?.abort(), []);

  const uploadInputRef = useRef(null);

  const { runDetection, loading: detectionLoading } = useDetection();
  const { runPrediction, loading: predictionLoading } = useAiPrediction();
  const { saveCache, clearCache } = useScanCache(farmId);

  const isProcessing = busy || detectionLoading || predictionLoading;

  // Switching modes discards staged photos, previews and previous detections.
  const handleModeChange = (nextMode) => {
    if (isProcessing || nextMode === scanMode) return;
    setScanMode(nextMode);
    if (!enhancedAllowed(nextMode)) setScanMethod('quick');   // Enhanced Scan is for one chicken
    setMultiAngle(false);
    setPhotos([]);
    setAngle('FRONT');
    setStageNotice(null);
    setErrorMsg(null);
    setValidation(null);
    setPreviewUrl(null);
  };

  // Same deterministic backend check the live camera uses; rejects before a
  // session exists so a bad photo never creates an empty scan record.
  const precheckFile = async (file, current) => {
    try {
      const verdict = await validateScanImage({ image: file, mode: scanMode, final: true });
      if (!current()) return false;
      setValidation(verdict);
      if (!verdict.accepted && !verdict.legacy_fallback) {
        // A photo can't be re-aimed, so show the upload wording ("Upload a photo taken closer…").
        setErrorMsg(verdict.guidance?.upload_message || verdict.guidance?.message || 'This photo didn’t pass the check.');
        return false;
      }
      return true;
    } catch (error) {
      if (!current()) return false;
      setValidation(null);
      setErrorMsg(error.message || 'Couldn’t check the photo. Try again.');
      return false;
    }
  };

  // Stages one or many files. In multi-angle mode each file takes the next
  // free angle, so a single multi-select can fill FRONT/BACK/LEFT/RIGHT.
  const stageFiles = (files, scanType) => {
    if (!multiAngle) {
      if (files[0]) runFullScan(files[0], scanType, scanType === 'UPLOAD');
      return;
    }

    const used = new Set(photos.map((photo) => photo.angle));
    const staged = [...photos];
    let skipped = 0;

    for (const file of files) {
      const nextAngle = [angle, ...ANGLES].find((value) => !used.has(value));
      if (!nextAngle) {
        skipped += 1;
        continue;
      }
      used.add(nextAngle);
      const existingIndex = staged.findIndex((photo) => photo.angle === nextAngle);
      const entry = { file, angle: nextAngle, scanType };
      if (existingIndex >= 0) staged[existingIndex] = entry;
      else staged.push(entry);
    }

    setPhotos(staged);
    const freeAngle = ANGLES.find((value) => !used.has(value));
    if (freeAngle) setAngle(freeAngle);
    setStageNotice(
      skipped
        ? `Only ${ANGLES.length} angles (${ANGLES.join(', ')}) are supported. ${skipped} extra photo${skipped === 1 ? '' : 's'} skipped — remove one first.`
        : null
    );
  };

  const runAngles = async () => {
    if (!farmId || !photos.length || submitting.current) return;
    submitting.current = true;
    setBusy(true);
    setErrorMsg(null);
    try {
      const { session } = await createScanSession({
        farmId,
        scanType: photos.some((photo) => photo.scanType === 'WEBCAM') ? 'WEBCAM' : 'UPLOAD',
      });
      const detected = [];
      const failures = [];
      setPhase('detecting');
      for (const photo of photos) {
        try {
          const result = await runDetection({ scanSessionId: session.id, imageFile: photo.file, angle: photo.angle, mode: scanMode });
          detected.push({ ...photo, result });
        } catch (error) {
          failures.push(`${photo.angle}: ${error.message}`);
        }
      }
      if (!detected.length) throw new Error(failures.join(' '));
      setPhase('analyzing');
      const predictionData = await runPrediction({ scanSessionId: session.id, imageType: DEFAULT_IMAGE_TYPE, reportedSymptoms });
      // Results are independent observations, never a deduplicated flock count.
      // Boxes belong to the previewed photo only, so they stay aligned.
      const detectionData = {
        total_chickens: predictionData.total_chickens,
        detections: detected[0].result?.detections ?? [],
      };
      const preview = await fileToBase64(detected[0].file);
      setPreviewUrl(preview);
      setResultData({ detectionData, predictionData });
      setScanState('results');
      saveCache({ previewUrl: preview, detectionData, predictionData });
      if (failures.length || predictionData.quota_exhausted) {
        setProviderNotice([predictionData.quota_message, ...failures].filter(Boolean).join(' '));
      }
    } catch (error) {
      setErrorMsg(error.message || 'Scan failed. Try again.');
      setProviderNotice(error.message || 'Analysis is temporarily unavailable. Try again later.');
    } finally {
      submitting.current = false;
      setBusy(false);
      setPhase(null);
    }
  };

  const lastAttempt = useRef(null);

  const runFullScan = async (file, scanType, needsPrecheck = false) => {
    lastAttempt.current = { file, scanType, needsPrecheck };
    if (!farmId) {
      setShowFarmModal(true);
      return;
    }

    // A new photo replaces whatever was chosen before: its result, errors and check are cleared.
    const current = latestRun.current.start();
    setErrorMsg(null);
    setValidation(null);
    setResultData(null);
    submitting.current = true;
    setBusy(true);
    const blobPreview = URL.createObjectURL(file);
    setPreviewUrl((old) => {
      if (old && old.startsWith('blob:')) URL.revokeObjectURL(old);
      return blobPreview;
    });

    try {
      // Oversized photos are optimized automatically (the status only shows if that actually happens). The prepared file
      // is the one checked, uploaded and cached; the original is never sent.
      prepAbort.current?.abort();
      prepAbort.current = new AbortController();
      file = await prepareUpload(file, { signal: prepAbort.current.signal, onOptimizing: () => current() && setPhase('preparing') });
      if (!current()) return;
      if (needsPrecheck && !(await precheckFile(file, current))) return;
      if (!current()) return;
      const sessionResult = await createScanSession({ farmId, scanType });
      if (!current()) return;
      const newScanSessionId = sessionResult.session.id;

      setPhase('detecting');
      const detectionResult = await runDetection({
        scanSessionId: newScanSessionId,
        imageFile: file,
        mode: scanMode,
      });
      if (!current()) return;
      setPhase('analyzing');
      const predictionResult = await runPrediction({
        scanSessionId: newScanSessionId,
        imageType: DEFAULT_IMAGE_TYPE,
        reportedSymptoms,
      });

      if (!current()) return;
      setResultData({ detectionData: detectionResult, predictionData: predictionResult });
      setScanState('results');
      if (predictionResult.quota_exhausted) setProviderNotice(predictionResult.quota_message);

      const base64Preview = await fileToBase64(file);
      setPreviewUrl(base64Preview);
      saveCache({
        previewUrl: base64Preview,
        detectionData: detectionResult,
        predictionData: predictionResult,
      });
    } catch (err) {
      if (!current()) return;
      const message = err.message || 'Scan failed. Try again.';

      if (isFarmMissingError(message)) {
        setPreviewUrl(null);
        setShowFarmModal(true);
        return;
      }

      setErrorMsg(message);
      if (!err.rejection && /unavailable|quota|limit|busy/i.test(message)) setProviderNotice(message);
    } finally {
      if (current()) {
        submitting.current = false;
        setBusy(false);
        setPhase(null);
      }
    }
  };

  // Enhanced Scan: side photo, then top photo of the SAME chicken, then one analysis. Same guards as a
  // quick scan: the newest start wins and an older run can never overwrite it.
  const runEnhanced = async ({ side, top, sameChicken }) => {
    if (!farmId) {
      setShowFarmModal(true);
      return;
    }
    const current = latestRun.current.start();
    setErrorMsg(null);
    setValidation(null);
    setResultData(null);
    submitting.current = true;
    setBusy(true);
    try {
      const sessionResult = await createScanSession({ farmId, scanType: sourceOf([side, top]) });
      const sessionId = sessionResult.session.id;
      setPhase('detecting');
      const detectionResult = await runDetection({ scanSessionId: sessionId, imageFile: side, angle: 'SIDE', mode: 'single' });
      if (!current()) return;
      await runDetection({ scanSessionId: sessionId, imageFile: top, angle: 'TOP', mode: 'single', sameChicken });
      if (!current()) return;
      setPhase('analyzing');
      const predictionResult = await runPrediction({
        scanSessionId: sessionId, imageType: 'SIDE', reportedSymptoms,
      });
      if (!current()) return;
      setResultData({ detectionData: detectionResult, predictionData: predictionResult });
      setScanState('results');
      if (predictionResult.quota_exhausted) setProviderNotice(predictionResult.quota_message);
      const base64Preview = await fileToBase64(side);
      setPreviewUrl(base64Preview);
      saveCache({ previewUrl: base64Preview, detectionData: detectionResult, predictionData: predictionResult });
    } catch (err) {
      if (!current()) return;
      const message = err.message || 'Scan failed. Try again.';
      if (isFarmMissingError(message)) {
        setShowFarmModal(true);
        return;
      }
      setErrorMsg(message);
      if (!err.rejection && /unavailable|quota|limit|busy/i.test(message)) setProviderNotice(message);
    } finally {
      if (current()) {
        submitting.current = false;
        setBusy(false);
        setPhase(null);
      }
    }
  };

  const handleFileSelected = (event) => {
    const files = Array.from(event.target.files || []);
    if (files.length) stageFiles(files, 'UPLOAD');
    event.target.value = '';
  };

  // Upload never depends on the camera, its permission or live checking. It also works while an
  // earlier photo is still being processed: the new choice simply replaces it.
  const handleUpload = () => {
    if (!farmId) {
      setShowFarmModal(true);
      return;
    }
    uploadInputRef.current?.click();
  };

  // From inside the camera: close it first (stops the stream and live checks), then open the picker
  // in the same tap so the browser still treats it as a user action.
  const handleUploadFromCamera = () => {
    setCameraOpen(false);
    handleUpload();
  };

  const handleCapture = () => {
    if (!farmId) {
      setShowFarmModal(true);
      return;
    }
    setCameraOpen(true);
  };

  const handleCameraCapture = (file) => {
    setCameraOpen(false);
    stageFiles([file], 'WEBCAM');
  };

  const handleScanAgain = () => {
    clearCache();
    setResultData(null);
    setPreviewUrl(null);
    setErrorMsg(null);
    setScanState('scanning');
    setReportedSymptoms([]);
    setValidation(null);
    setPhotos([]);
    setAngle('FRONT');
    setStageNotice(null);
  };

  return (
    <div>
      <PageHeader
        title="Scan Flock"
        description="Count chickens and estimate weight, oil and visible condition."
        actions={
          <Button variant="secondary" onClick={() => navigate('/scan/history')}>
            <MdHistory className="text-lg" aria-hidden="true" />
            Scan History
          </Button>
        }
      />

      <div className="mt-6">
        {scanState === 'scanning' && farmId && (
          <ScanModeSelector mode={scanMode} onChange={handleModeChange} disabled={isProcessing} />
        )}
        {scanState === 'scanning' && farmId && (
          <ScanMethodSelector
            method={scanMethod}
            onChange={setScanMethod}
            enhancedAvailable={enhancedAllowed(scanMode)}
            disabled={isProcessing}
          />
        )}
        {scanState === 'scanning' && farmId && (
          <ReportedSymptomsPicker
            selected={reportedSymptoms}
            onChange={setReportedSymptoms}
            disabled={isProcessing}
          />
        )}
        {scanState === 'scanning' && farmId && scanMode === 'multiple' && scanMethod === 'quick' && (
          <div className="mx-auto mb-5 max-w-3xl rounded-lg border border-line bg-paper px-3 py-2">
            <label className="flex min-h-9 items-center gap-2 text-[13px] font-medium text-ink">
              <input type="checkbox" className="h-4 w-4 accent-[#4D6938]" checked={multiAngle} disabled={isProcessing}
                onChange={(event) => {
                  setMultiAngle(event.target.checked);
                  setPhotos([]);
                  setAngle('FRONT');
                  setStageNotice(null);
                }} />
              Multiple angles
            </label>
            {multiAngle && <>
              <p className="mt-1 text-xs leading-5 text-muted">Add front, back, left or right photos. Each angle is analyzed on its own, so the same chicken may appear more than once. Counts are observations, not a unique flock count.</p>
              <label className="mt-3 flex items-center gap-2 text-[13px] text-soft">
                Next angle
                <select value={angle} disabled={isProcessing} onChange={(event) => setAngle(event.target.value)}
                  className="input-field w-auto py-1">
                  {ANGLES.map((value) => <option key={value}>{value}</option>)}
                </select>
              </label>
              {photos.length > 0 && (
                <ul className="mt-3 space-y-2">
                  {photos.map((photo) => (
                    <li key={photo.angle} className="flex items-center justify-between gap-3 rounded-lg bg-cream-deep/60 px-3 py-2 text-[13px]">
                      <span className="truncate"><strong>{photo.angle}</strong> · {photo.file.name}</span>
                      <button type="button" disabled={isProcessing}
                        className="text-xs font-semibold text-sage-dark underline"
                        onClick={() => {
                          setPhotos((items) => items.filter((p) => p.angle !== photo.angle));
                          setAngle(photo.angle);
                          setStageNotice(null);
                        }}>
                        Remove
                      </button>
                    </li>
                  ))}
                </ul>
              )}
              {stageNotice && (
                <p role="status" className="mt-3 rounded-lg bg-warn-soft px-3 py-2 text-xs text-warn">
                  {stageNotice}
                </p>
              )}
              <Button className="mt-3" disabled={!photos.length || isProcessing} onClick={runAngles}>
                Analyze {photos.length} photo{photos.length === 1 ? '' : 's'}
              </Button>
            </>}
          </div>
        )}
        {!farmId ? (
          <NoActiveFarmNotice />
        ) : scanState === 'scanning' && scanMethod === 'enhanced' && enhancedAllowed(scanMode) ? (
          <>
            <EnhancedScanFlow onStart={runEnhanced} onCancel={() => setScanMethod('quick')} busy={isProcessing} />
            {errorMsg && (
              <Notice tone="error" title="Scan not completed" className="mx-auto mt-4 max-w-3xl">{errorMsg}</Notice>
            )}
          </>
        ) : scanState === 'scanning' ? (
          <ScanningView
            onCapture={handleCapture}
            onUpload={handleUpload}
            uploadInputRef={uploadInputRef}
            onFileSelected={handleFileSelected}
            isProcessing={isProcessing}
            phase={phase}
            previewUrl={previewUrl}
            allowMultiple={multiAngle}
            errorMsg={errorMsg}
            validation={validation}
            onRetry={lastAttempt.current ? () => {
              const { file, scanType, needsPrecheck } = lastAttempt.current;
              runFullScan(file, scanType, needsPrecheck);
            } : null}
          />
        ) : (
          <ResultsView
            onScanAgain={handleScanAgain}
            detectionData={resultData?.detectionData}
            predictionData={resultData?.predictionData}
            previewUrl={previewUrl}
            framingAdvisory={validation?.guidance?.advisory}
          />
        )}
      </div>

      {cameraOpen && (
        <CameraCaptureModal
          mode={scanMode}
          onCapture={handleCameraCapture}
          onUpload={handleUploadFromCamera}
          onClose={() => setCameraOpen(false)}
        />
      )}

      {providerNotice && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-ink/60 p-4">
          <section role="dialog" aria-modal="true" aria-labelledby="provider-notice-title" className="max-w-md rounded-xl bg-paper p-5 shadow-pop">
            <h2 id="provider-notice-title" className="text-lg font-semibold text-ink">Analysis unavailable</h2>
            <p className="my-3 text-[13px] leading-5 text-soft">{providerNotice}</p>
            <p className="mb-4 text-xs leading-5 text-muted">Available results are kept. Free limits may reset later or tomorrow; an exact reset time is not available.</p>
            <Button autoFocus onClick={() => setProviderNotice(null)}>Close</Button>
          </section>
        </div>
      )}

      {showFarmModal && (
        <FarmRequiredModal
          onClose={() => setShowFarmModal(false)}
          onNavigate={() => navigate('/farm')}
        />
      )}
    </div>
  );
}
