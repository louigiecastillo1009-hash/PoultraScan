# Graph Report - Poultry Scanner  (2026-12-13)

## Corpus Check
- 469 files · ~199,031 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: (none) 6, .onnx 3, .css 2)

## Summary
- 1219 nodes · 2666 edges · 213 communities (40 shown, 173 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 63 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b40a4be3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_weight_selection.py
- main.py
- pipeline.py
- test_research_dataset.py
- research_dataset.py
- ai_prediction_service.py
- test_dual_vision.py
- env.py
- apiClient.js
- test_regression_workflow.py
- ResearchApproval.jsx
- test_farm_scenes.py
- pytest
- ChickenPredictionCard.jsx
- test_fat_oil_engine.py
- test_verified_count.py
- chicken_count.py
- counting.py
- scan_validation_service.py
- test_research_scripts.py
- verificationMachine.js
- test_research_collection.py
- csv
- weight_evidence.py
- AIPredictionService
- measurement_status.py
- research_route.py
- json
- fat_oil_engine.py
- test_kaggle_weight_pipeline.py
- ._effective_values
- evaluate_kaggle_weight.py
- gemini_client.py
- research_collection.py
- display_region
- numpy
- model_diagnostics
- audit_weight_dataset.py
- _public
- weight_selection.py
- ResearchSample
- _fresh_engine

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 67 edges
2. `estimate_oil()` - 26 edges
3. `sync()` - 25 edges
4. `review()` - 23 edges
5. `resolve()` - 21 edges
6. `add_chicken()` - 21 edges
7. `loo_evaluate()` - 21 edges
8. `box()` - 18 edges
9. `main()` - 18 edges
10. `analyze()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `test_manual_journal_log_is_owned_and_separate_from_estimates()` --indirect_call--> `db()`  [INFERRED]
  backend/tests/test_visual_scan_estimates.py → backend/tests/test_research_collection.py
- `test_manifest_never_labels_by_appearance_or_ai()` --calls--> `build()`  [EXTRACTED]
  backend/tests/test_kaggle_weight_pipeline.py → backend/scripts/build_weight_manifest.py
- `test_unlabelled_and_unreadable_videos_are_excluded_with_reasons()` --calls--> `build()`  [EXTRACTED]
  backend/tests/test_kaggle_weight_pipeline.py → backend/scripts/build_weight_manifest.py
- `test_weight_labels_parse_from_filenames_in_kilograms()` --calls--> `build()`  [EXTRACTED]
  backend/tests/test_kaggle_weight_pipeline.py → backend/scripts/build_weight_manifest.py
- `test_manifest_cli_writes_csv_and_summary()` --calls--> `main()`  [EXTRACTED]
  backend/tests/test_kaggle_weight_pipeline.py → backend/scripts/build_weight_manifest.py

## Import Cycles
- None detected.

## Communities (213 total, 173 thin omitted)

### Community 24 - "test_weight_selection.py"
Cohesion: 0.25
Nodes (18): verified_scale(), chicken(), digital(), pred(), test_analog_dial_selected_as_approximate(), test_dependent_oil_uses_the_scale_weight_not_the_earlier_guess(), test_market_readiness_uses_the_scale_weight(), test_multiple_chickens_never_share_one_reading() (+10 more)

### Community 38 - "main.py"
Cohesion: 0.07
Nodes (5): health_check(), lifespan(), _log_model_status(), _maybe_warm_detector(), unhandled_exception_handler()

### Community 53 - "pipeline.py"
Cohesion: 0.10
Nodes (14): _coerce(), load_params(), ScanParams, analyze(), attach_segmentation(), drop_weak_when_confident(), guidance(), block() (+6 more)

### Community 57 - "test_research_dataset.py"
Cohesion: 0.14
Nodes (19): fit_apply(), assert_no_leakage(), _design(), _fit_ridge(), _inner_alpha(), loo_evaluate(), _predict(), test_cross_dataset_fit_uses_train_only_and_test_rows_never_enter_the_fit() (+11 more)

### Community 58 - "research_dataset.py"
Cohesion: 0.11
Nodes (21): main(), secondary_read(), main(), decode(), discover(), label_kg(), merge_labels(), save_labels() (+13 more)

### Community 71 - "test_dual_vision.py"
Cohesion: 0.07
Nodes (32): _csv(), _env(), _flag(), _int(), load_settings(), ProviderConfig, Settings, compare() (+24 more)

### Community 72 - "env.py"
Cohesion: 0.10
Nodes (6): run_migrations_offline(), run_migrations_online(), downgrade(), upgrade(), downgrade(), upgrade()

### Community 113 - "apiClient.js"
Cohesion: 0.27
Nodes (7): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send()

### Community 121 - "test_regression_workflow.py"
Cohesion: 0.16
Nodes (8): _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts(), test_evaluation_script_reports_methods_and_distance_consistency(), test_fitting_produces_an_activatable_artifact_and_reports_what_it_dropped(), test_fitting_refuses_to_write_an_unsupported_artifact(), test_incomplete_or_unsupported_weight_artifacts_are_never_activated(), test_unreadable_artifact_is_rejected_not_crashing(), _write()

### Community 157 - "ResearchApproval.jsx"
Cohesion: 0.24
Nodes (4): ResearchAPI, ResearchApproval(), scaleText(), ResultsView()

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.06
Nodes (30): _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape(), test_an_analog_dial_is_never_turned_into_a_number_even_if_the_model_returns_one() (+22 more)

### Community 165 - "pytest"
Cohesion: 0.11
Nodes (19): measured_yield_or_none(), oil_yield_percent(), OilMeasurementError, to_grams(), test_error_range_scales_with_weight_error(), test_fixed_assumption_is_retired_and_research_regression_is_used(), test_invalid_measurements_raise_instead_of_returning_numbers(), test_no_weight_means_no_oil_estimate_not_zero() (+11 more)

### Community 170 - "ChickenPredictionCard.jsx"
Cohesion: 0.16
Nodes (4): ChickenCard(), MeasurementEditor(), presentChicken(), ChickenPredictionCard()

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.09
Nodes (16): estimate_oil(), _models(), test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity(), test_disabled_flag_returns_unavailable_never_an_assumption(), test_edge_weights_are_supported_inclusive(), test_engine_needs_no_ai_provider_or_network(), test_every_in_range_prediction_is_consistent_and_finite(), test_fit_script_refuses_to_overwrite_an_approved_model() (+8 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.21
Nodes (24): resolve(), box(), run(), scores(), test_a_checker_that_raises_leaves_the_count_uncertain(), boom(), test_a_single_box_is_untouched_and_costs_no_classifier_call(), test_ambiguity_resolved_by_vision_passes_and_is_labelled_as_vision_verified() (+16 more)

### Community 180 - "chicken_count.py"
Cohesion: 0.14
Nodes (11): ask_secondary(), combine(), validate(), enabled(), checker_for(), run(), orch_with(), test_combine_requires_agreement_and_never_guesses() (+3 more)

### Community 181 - "counting.py"
Cohesion: 0.16
Nodes (6): _area(), _crop_score(), overlap(), collect(), main(), outcome()

### Community 183 - "scan_validation_service.py"
Cohesion: 0.13
Nodes (8): _count_check(), normalise_mode(), prepare_image(), rejection_message(), validate_image(), _vision_check(), test_real_photo_one_chicken_on_a_scale_beside_a_drum_is_one_chicken(), test_service_count_check_combines_primary_chain_and_dedicated_verifier()

### Community 186 - "test_research_scripts.py"
Cohesion: 0.06
Nodes (51): assert_prompt_leak_free(), build_prompt(), default_live_estimator(), run(), dual_vision_report(), main(), _mean(), _metrics() (+43 more)

### Community 187 - "verificationMachine.js"
Cohesion: 0.18
Nodes (13): classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, READY_AFTER, STABLE_AFTER (+5 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.21
Nodes (26): fetch_db(), approved_rows(), _latest_prediction(), list_samples(), review(), sync(), add_chicken(), db() (+18 more)

### Community 191 - "csv"
Cohesion: 0.19
Nodes (7): load_rows(), main(), write_atomic(), write_historical(), load_labels(), test_frame_extraction_is_bounded_resumable_and_keeps_identity(), test_atomic_write_leaves_no_partial_file_when_the_write_fails()

### Community 192 - "weight_evidence.py"
Cohesion: 0.19
Nodes (7): assess(), depth_note(), mask_data(), _quality_reason(), run_dual_vision(), _wanted(), weight_basis()

### Community 193 - "AIPredictionService"
Cohesion: 0.06
Nodes (25): AIPrediction, AIPredictionService, test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), env(), photo(), _result(), _ruffled_observation() (+17 more)

### Community 194 - "measurement_status.py"
Cohesion: 0.20
Nodes (3): oil_status(), _reason(), weight_status()

### Community 195 - "research_route.py"
Cohesion: 0.12
Nodes (11): approved_research_csv(), export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), review_research_sample(), scan_research_samples() (+3 more)

### Community 196 - "json"
Cohesion: 0.13
Nodes (15): main(), run(), build(), main(), notebook_labels(), summary(), main(), mask_for() (+7 more)

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.15
Nodes (14): artifact_problems(), consistency_problems(), estimate_fat_oil(), _finite(), load_models(), parse_record(), parse_weight(), public_record() (+6 more)

### Community 198 - "test_kaggle_weight_pipeline.py"
Cohesion: 0.12
Nodes (19): main(), pick_frames(), sharpness(), frame_rows(), make_video(), _synthetic_base(), test_a_chicken_with_more_frames_does_not_get_more_weight(), test_audit_finds_corruption_duplicates_and_does_not_open_pickles() (+11 more)

### Community 199 - "._effective_values"
Cohesion: 0.32
Nodes (10): record_of(), chicken(), pred(), test_experimental_weight_provenance_propagates(), test_measurement_response_schema_exposes_fat_oil_fields_so_edits_do_not_leave_stale_values(), test_missing_weight_withholds_fat_oil_without_touching_other_fields(), test_older_assumption_rows_keep_their_original_values_and_are_labelled_legacy(), test_out_of_range_weight_reports_the_range_reason_and_keeps_weight() (+2 more)

### Community 200 - "evaluate_kaggle_weight.py"
Cohesion: 0.18
Nodes (12): best_frames(), live_photo_only(), main(), aggregate(), evaluate(), _f(), frame_status(), local_rows() (+4 more)

### Community 201 - "gemini_client.py"
Cohesion: 0.10
Nodes (11): test_manual_journal_log_is_owned_and_separate_from_estimates(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights() (+3 more)

### Community 202 - "research_collection.py"
Cohesion: 0.12
Nodes (11): _ai_estimate(), dataset_version(), DecisionError, eligibility(), _features(), _group(), NotEligible, _safe() (+3 more)

### Community 203 - "display_region"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 204 - "numpy"
Cohesion: 0.17
Nodes (14): build_artifact(), fit_interp(), fit_ols(), fit_origin(), fit_ridge(), is_finite_number(), leave_one_out(), load_dataset() (+6 more)

### Community 205 - "model_diagnostics"
Cohesion: 0.25
Nodes (6): enabled(), model_diagnostics(), last_problems(), load_model(), model_problems(), test_oil_artifact_guard()

### Community 206 - "audit_weight_dataset.py"
Cohesion: 0.29
Nodes (8): audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), test_audit_reports_missing_license_instead_of_assuming_one()

### Community 207 - "_public"
Cohesion: 0.29
Nodes (5): for_chickens(), for_scan(), _public(), test_for_chickens_is_owner_scoped_and_capped(), test_for_scan_is_scoped_to_the_scan_and_the_owner()

### Community 209 - "ResearchSample"
Cohesion: 0.33
Nodes (3): ResearchSample, ResearchSampleEvent, _apply()

### Community 210 - "_fresh_engine"
Cohesion: 0.50
Nodes (3): reset_cache(), data(), _fresh_engine()

## Knowledge Gaps
- **173 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `test_farm_scenes.py`, `pytest`, `._effective_values`, `gemini_client.py`, `test_fat_oil_engine.py`, `test_weight_selection.py`, `ai_prediction_service.py`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 31 inferred relationships involving `AIPredictionService` (e.g. with `AIPrediction` and `OilMeasurementError`) actually correct?**
  _`AIPredictionService` has 31 INFERRED edges - model-reasoned connections that need verification._
- **Should `ResultsView.jsx` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `review()` connect `test_research_collection.py` to `ResearchSample`, `research_collection.py`, `research_route.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0735632183908046 - nodes in this community are weakly interconnected._
- **Why does `ask_secondary()` connect `chicken_count.py` to `scan_validation_service.py`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `pipeline.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10338680926916222 - nodes in this community are weakly interconnected._