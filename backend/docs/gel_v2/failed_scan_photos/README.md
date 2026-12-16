# Failed-scan photographs (add originals here)

The six-chicken photograph that produced four saved chickens is **not in this repository**, and screenshots of the app do not contain the original pixels,
so no replacement was invented and no ground truth was fabricated. To enable the regression test later:

1. Copy the ORIGINAL file the camera produced (not a screenshot) into this folder, e.g. `scan_six_chickens_001.jpg`. Images here are git-ignored.
2. Create `scan_six_chickens_001.json` next to it, written by a human who looked at the photo:
   `{"visible_chickens": 6, "boxes_xyxy_px": [[x1,y1,x2,y2], ...], "non_chicken_objects": ["blue container (bottom-left)", "..."], "annotator": "<name>", "notes": ""}`
3. Run (offline, no AI provider is called):
   `venv/Scripts/python.exe scripts/survey_local_scan_photos.py` can be pointed at this folder by adding it to `DIRS`; for a per-stage trace use the existing
   `scripts/trace_group_assessment.py` (belongs to the assessment pipeline; mock the providers) and compare raw detections, post-processed detections,
   verified chickens, assessment-eligible chickens and persisted rows as listed in docs/GEL_V2_MODEL_EVALUATION.md section 10.
4. A photo like this is a diagnostic case, not a benchmark: one image proves nothing about accuracy.
