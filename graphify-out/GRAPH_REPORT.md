# Graph Report - Poultry Scanner  (2026-12-12)

## Corpus Check
- 448 files · ~181,822 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: (none) 6, .onnx 3, .css 2)

## Summary
- 771 nodes · 1425 edges · 187 communities (12 shown, 175 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e1719518`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ChickenCard.jsx
- AIPredictionService
- research_route.py
- ai_prediction_schema.py
- numpy
- json
- ai_prediction_service.py
- test_dual_vision.py
- apiClient.js
- ResearchApproval.jsx
- test_farm_scenes.py
- ChickenPredictionCard.jsx
- test_research_scripts.py
- research_collection.py

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 45 edges
2. `sync()` - 25 edges
3. `review()` - 23 edges
4. `add_chicken()` - 21 edges
5. `main()` - 18 edges
6. `loo_evaluate()` - 18 edges
7. `main()` - 17 edges
8. `approved_rows()` - 15 edges
9. `only()` - 14 edges
10. `verified_scale()` - 14 edges

## Surprising Connections (you probably didn't know these)
- `stats()` --calls--> `pred()`  [INFERRED]
  backend/services/research_collection.py → backend/tests/test_weight_selection.py
- `fetch_db()` --indirect_call--> `db()`  [INFERRED]
  backend/scripts/sync_research_dataset.py → backend/tests/test_research_collection.py
- `ChickenPredictionCard()` --calls--> `MeasurementEditor()`  [EXTRACTED]
  frontend/src/pages/scan-history/components/ChickenPredictionCard.jsx → frontend/src/pages/ai-scan/components/MeasurementEditor.jsx
- `scan_research_samples()` --calls--> `for_scan()`  [EXTRACTED]
  backend/routes/research_route.py → backend/services/research_collection.py
- `research_samples_by_chickens()` --calls--> `for_chickens()`  [EXTRACTED]
  backend/routes/research_route.py → backend/services/research_collection.py

## Import Cycles
- None detected.

## Communities (187 total, 175 thin omitted)

### Community 24 - "AIPredictionService"
Cohesion: 0.06
Nodes (24): AIPredictionService, run_dual_vision(), mark_scale_applied(), select_weight(), verified_scale(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), chicken() (+16 more)

### Community 38 - "research_route.py"
Cohesion: 0.12
Nodes (9): approved_research_csv(), export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), SampleReview, scan_research_samples() (+1 more)

### Community 53 - "ai_prediction_schema.py"
Cohesion: 0.19
Nodes (5): BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema, MeasurementResponseSchema, MeasurementSchema

### Community 57 - "numpy"
Cohesion: 0.10
Nodes (29): blank_display(), crop_display(), display_region(), find_lcd_fields(), assert_no_leakage(), _design(), _fit_ridge(), _inner_alpha() (+21 more)

### Community 58 - "json"
Cohesion: 0.07
Nodes (37): default_live_estimator(), run(), dual_vision_report(), main(), _mean(), _metrics(), recorded_ai_baseline(), render_markdown() (+29 more)

### Community 61 - "ai_prediction_service.py"
Cohesion: 0.06
Nodes (8): ai_weight_enabled(), assess(), depth_note(), hints(), mask_data(), _quality_reason(), _wanted(), weight_basis()

### Community 71 - "test_dual_vision.py"
Cohesion: 0.10
Nodes (27): _csv(), _env(), _flag(), _int(), load_settings(), ProviderConfig, Settings, compare() (+19 more)

### Community 113 - "apiClient.js"
Cohesion: 0.25
Nodes (7): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send()

### Community 157 - "ResearchApproval.jsx"
Cohesion: 0.24
Nodes (4): ResearchAPI, ResearchApproval(), scaleText(), ResultsView()

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.06
Nodes (27): _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape(), test_an_analog_dial_is_never_turned_into_a_number_even_if_the_model_returns_one() (+19 more)

### Community 186 - "test_research_scripts.py"
Cohesion: 0.06
Nodes (46): assert_prompt_leak_free(), build_prompt(), run_live(), run_offline(), classify(), fetch_api(), fetch_db(), main() (+38 more)

### Community 190 - "research_collection.py"
Cohesion: 0.06
Nodes (47): run_migrations_offline(), run_migrations_online(), downgrade(), upgrade(), ResearchSample, ResearchSampleEvent, review_research_sample(), _ai_estimate() (+39 more)

## Knowledge Gaps
- **175 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `test_farm_scenes.py`, `ai_prediction_service.py`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `AIPredictionService` (e.g. with `test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms()` and `test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight()`) actually correct?**
  _`AIPredictionService` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `ResultsView.jsx` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `sync()` connect `research_collection.py` to `AIPredictionService`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `AIPredictionService` be split into smaller, more focused modules?**
  _Cohesion score 0.05671466353217749 - nodes in this community are weakly interconnected._
- **Why does `main()` connect `json` to `numpy`, `test_research_scripts.py`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `research_route.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11692307692307692 - nodes in this community are weakly interconnected._