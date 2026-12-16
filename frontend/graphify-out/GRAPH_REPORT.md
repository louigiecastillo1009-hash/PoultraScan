# Graph Report - frontend  (2026-12-16)

## Corpus Check
- 217 files · ~68,266 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 2, .css 2)

## Summary
- 773 nodes · 2413 edges · 25 communities (24 shown, 1 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9bcb018b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- scanPresentation.js
- react
- Button
- ScanDetailModal.jsx
- package.json
- Farm.jsx
- apiRequest
- Surface
- Reveal
- Profile.jsx
- AppLayout.jsx
- CameraCaptureModal.jsx
- useLocalDetection.js
- verificationMachine.js
- psgcApi.js
- useLiveValidation.js
- live.test.mjs
- tracker.js
- frameQuality.js
- prepare-live-assets.mjs
- yolo.js
- .oxlintrc.json
- cropInfo.test.mjs
- React + Vite
- vercel.json

## God Nodes (most connected - your core abstractions)
1. `react` - 75 edges
2. `react-icons` - 69 edges
3. `Button()` - 54 edges
4. `apiRequest()` - 51 edges
5. `react-router-dom` - 35 edges
6. `Notice()` - 35 edges
7. `AiScan()` - 28 edges
8. `useAuth()` - 24 edges
9. `Surface()` - 23 edges
10. `ModalShell()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `getScanSummaryBySession()` --calls--> `apiRequest()`  [EXTRACTED]
  src/pages/scan-history/api/scanHistoryApi.js → src/api/apiClient.js
- `ScanDetailModal()` --indirect_call--> `presentChicken()`  [INFERRED]
  src/pages/scan-history/components/ScanDetailModal.jsx → src/pages/ai-scan/components/resultPresentation.js
- `ev()` --calls--> `evaluate()`  [EXTRACTED]
  src/pages/ai-scan/live/live.test.mjs → src/pages/ai-scan/live/guidance.js
- `App()` --calls--> `AppRoutes()`  [EXTRACTED]
  src/App.jsx → src/routes/routes.jsx
- `predictDisease()` --calls--> `apiRequest()`  [EXTRACTED]
  src/pages/ai-scan/api/aiPrediction.js → src/api/apiClient.js

## Import Cycles
- 2-file cycle: `src/pages/home/components/CtaBanner.jsx -> src/pages/home/components/index.js -> src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `src/pages/home/components/FeatureGrid.jsx -> src/pages/home/components/index.js -> src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `src/pages/home/components/Hero.jsx -> src/pages/home/components/index.js -> src/pages/home/components/Hero.jsx`
- 2-file cycle: `src/pages/home/components/HeroVisual.jsx -> src/pages/home/components/index.js -> src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `src/pages/home/components/HowItWorks.jsx -> src/pages/home/components/index.js -> src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `src/components/BottomNav.jsx -> src/components/index.js -> src/components/BottomNav.jsx`
- 2-file cycle: `src/components/Footer.jsx -> src/components/index.js -> src/components/Footer.jsx`
- 3-file cycle: `src/pages/scan-history/components/ScanPhotoPreview.jsx -> src/pages/scan-history/components/ScanRow.jsx -> src/pages/scan-history/components/index.js -> src/pages/scan-history/components/ScanPhotoPreview.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/ChickenTable.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/EnhancedScanFlow.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/FarmRequiredModal.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/ResearchApproval.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/ScanMethodSelector.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/ScanModeSelector.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/ScanValidationSummary.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/ScanningView.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/QuickScanModal.jsx -> src/pages/ai-scan/components/index.js -> src/pages/ai-scan/components/SingleChickenResult.jsx -> src/components/index.js -> src/components/QuickScanModal.jsx`
- 4-file cycle: `src/components/BottomNav.jsx -> src/components/index.js -> src/components/app/index.js -> src/components/app/AppLayout.jsx -> src/components/BottomNav.jsx`
- 4-file cycle: `src/components/Footer.jsx -> src/components/index.js -> src/components/app/index.js -> src/components/app/AppLayout.jsx -> src/components/Footer.jsx`

## Communities (25 total, 1 thin omitted)

### Community 0 - "scanPresentation.js"
Cohesion: 0.06
Nodes (72): CameraDetectionOverlay(), ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb() (+64 more)

### Community 1 - "react"
Cohesion: 0.08
Nodes (50): react, react-icons, react-router-dom, FeedbackAPI, tones, TextField(), ContactSupportContent(), FeedbackModal() (+42 more)

### Community 2 - "Button"
Cohesion: 0.07
Nodes (48): Button(), buttonStyles(), sizes, variants, Notice(), Segmented(), QuickScanModal(), SEVERITY_STYLES (+40 more)

### Community 3 - "ScanDetailModal.jsx"
Cohesion: 0.08
Nodes (44): ActionMenu(), Badge(), sizes, tones, ModalShell(), ProtectedImage(), AppModal(), sizeMap (+36 more)

### Community 4 - "package.json"
Cohesion: 0.05
Nodes (45): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+37 more)

### Community 5 - "Farm.jsx"
Cohesion: 0.11
Nodes (30): EmptyState(), PageHeader(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms() (+22 more)

### Community 6 - "apiRequest"
Cohesion: 0.11
Nodes (30): apiBlob(), apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+22 more)

### Community 7 - "Surface"
Cohesion: 0.13
Nodes (23): ResearchAPI, SectionHeading(), paddings, radii, Surface(), tones, ResearchApproval(), scaleText() (+15 more)

### Community 8 - "Reveal"
Cohesion: 0.13
Nodes (20): CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual(), HowItWorks() (+12 more)

### Community 9 - "Profile.jsx"
Cohesion: 0.15
Nodes (13): MiniAvatar(), ProfileAPI, Avatar(), AvatarModal(), InfoRow(), useProfile(), Profile(), AVATAR_ICON_KEYS (+5 more)

### Community 10 - "AppLayout.jsx"
Cohesion: 0.18
Nodes (13): NotificationAPI, AppLayout(), readCollapsed(), BottomNav(), NotificationsMenu(), timeAgo(), ProfileMenu(), BrandMark() (+5 more)

### Community 11 - "CameraCaptureModal.jsx"
Cohesion: 0.12
Nodes (16): sizes, startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+8 more)

### Community 12 - "useLocalDetection.js"
Cohesion: 0.18
Nodes (18): box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), CAPTURE_CODES, DETECT (+10 more)

### Community 13 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 14 - "psgcApi.js"
Cohesion: 0.24
Nodes (15): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+7 more)

### Community 15 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 16 - "live.test.mjs"
Cohesion: 0.16
Nodes (10): createAutoCapture(), PHASES, step(), cfg, drive(), ev(), FRAME, GOOD (+2 more)

### Community 17 - "tracker.js"
Cohesion: 0.26
Nodes (12): run(), blend(), centre(), createTracker(), diag(), smallestFreeLabel(), update(), localDetectionSupported() (+4 more)

### Community 18 - "frameQuality.js"
Cohesion: 0.33
Nodes (7): captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 19 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 20 - "yolo.js"
Cohesion: 0.42
Nodes (6): detect(), decodeOutput(), filterFalseBoxes(), nms(), overlapShare(), rgbaToTensor()

### Community 21 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 22 - "cropInfo.test.mjs"
Cohesion: 0.53
Nodes (3): cropFraction(), defaultFill(), MAX_DEFAULT_CROP

### Community 23 - "React + Vite"
Cohesion: 0.50
Nodes (3): Expanding the Oxlint configuration, React Compiler, React + Vite

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `react` to `scanPresentation.js`, `Button`, `ScanDetailModal.jsx`, `package.json`, `Farm.jsx`, `apiRequest`, `Surface`, `Reveal`, `Profile.jsx`, `AppLayout.jsx`, `CameraCaptureModal.jsx`, `useLocalDetection.js`, `verificationMachine.js`, `psgcApi.js`, `useLiveValidation.js`?**
  _High betweenness centrality (0.292) - this node is a cross-community bridge._
- **Should `scanPresentation.js` be split into smaller, more focused modules?**
  _Cohesion score 0.055364905056051246 - nodes in this community are weakly interconnected._
- **Why does `react-icons` connect `react` to `scanPresentation.js`, `Button`, `ScanDetailModal.jsx`, `package.json`, `Farm.jsx`, `Surface`, `Reveal`, `Profile.jsx`, `AppLayout.jsx`, `CameraCaptureModal.jsx`?**
  _High betweenness centrality (0.197) - this node is a cross-community bridge._
- **Should `react` be split into smaller, more focused modules?**
  _Cohesion score 0.0766713417484806 - nodes in this community are weakly interconnected._
- **Why does `Button()` connect `Button` to `scanPresentation.js`, `react`, `ScanDetailModal.jsx`, `Farm.jsx`, `Surface`, `Profile.jsx`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `Button` be split into smaller, more focused modules?**
  _Cohesion score 0.06766917293233082 - nodes in this community are weakly interconnected._
- **Should `ScanDetailModal.jsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07672634271099744 - nodes in this community are weakly interconnected._