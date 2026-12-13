# Graph Report - Poultry Scanner  (2026-12-13)

## Corpus Check
- 481 files · ~214,650 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 7, .onnx 3, .css 2)

## Summary
- 1453 nodes · 3267 edges · 227 communities (54 shown, 173 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 68 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cbcfa28d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ResultsView.jsx
- ChickenCard.jsx
- test_weight_selection.py
- main.py
- pipeline.py
- numpy
- cv2
- test_fat_oil_allometric.py
- test_dual_vision.py
- env.py
- apiClient.js
- benchmark_distance_consistency.py
- test_measurement_status.py
- test_farm_scenes.py
- pytest
- ScanDetailModal.jsx
- test_fat_oil_engine.py
- test_verified_count.py
- chicken_count.py
- counting.py
- scan_validation_service.py
- test_research_scripts.py
- verificationMachine.js
- test_research_collection.py
- sync_research_dataset.py
- weight_evidence.py
- AIPredictionService
- measurement_status.py
- research_route.py
- argparse
- fat_oil_engine.py
- json
- ._effective_values
- evaluate_kaggle_weight.py
- gemini_client.py
- research_collection.py
- display_region
- fat_oil_training.py
- estimate_fat_oil
- os
- _public
- test_distance_robust.py
- ResearchSample
- reset_cache
- distance_features.py
- csv
- extract_chicken_features.py
- analyze
- test_plain_language.py
- classify
- HealthScreeningPanel.jsx
- kaggle_configs
- sqlalchemy
- fat_oil_science.py
- _box
- allometric_problems
- extrapolation_enabled

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 68 edges
2. `estimate_oil()` - 28 edges
3. `sync()` - 25 edges
4. `review()` - 23 edges
5. `analyze()` - 23 edges
6. `resolve()` - 21 edges
7. `add_chicken()` - 21 edges
8. `loo_evaluate()` - 21 edges
9. `extract_roi()` - 20 edges
10. `estimate_fat_oil()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `test_manual_journal_log_is_owned_and_separate_from_estimates()` --indirect_call--> `db()`  [INFERRED]
  backend/tests/test_visual_scan_estimates.py → backend/tests/test_research_collection.py
- `test_rejected_chickens_stay_visible_in_coverage()` --calls--> `metrics()`  [EXTRACTED]
  backend/tests/test_distance_robust.py → backend/scripts/benchmark_distance_consistency.py
- `test_benchmark_loco_never_trains_on_the_held_out_chicken()` --calls--> `loco_preds()`  [EXTRACTED]
  backend/tests/test_distance_robust.py → backend/scripts/benchmark_distance_consistency.py
- `test_fit_script_refuses_to_overwrite_an_approved_model()` --calls--> `main()`  [EXTRACTED]
  backend/tests/test_fat_oil_engine.py → backend/scripts/fit_fat_oil_models.py
- `test_shipped_artifacts_match_a_fresh_fit_and_are_experimental()` --calls--> `main()`  [EXTRACTED]
  backend/tests/test_fat_oil_engine.py → backend/scripts/fit_fat_oil_models.py

## Import Cycles
- None detected.

## Communities (227 total, 173 thin omitted)

### Community 7 - "ResultsView.jsx"
Cohesion: 0.11
Nodes (4): ResearchAPI, ResearchApproval(), scaleText(), ResultsView()

### Community 11 - "ChickenCard.jsx"
Cohesion: 0.19
Nodes (15): ChickenCard(), ChickenList(), oilCell(), ChickenTable(), oilCell(), CONCERN, fatView(), HEALTH_STATE (+7 more)

### Community 24 - "test_weight_selection.py"
Cohesion: 0.19
Nodes (19): mark_scale_applied(), verified_scale(), chicken(), digital(), pred(), test_analog_dial_selected_as_approximate(), test_dependent_oil_uses_the_scale_weight_not_the_earlier_guess(), test_market_readiness_uses_the_scale_weight() (+11 more)

### Community 38 - "main.py"
Cohesion: 0.07
Nodes (5): health_check(), lifespan(), _log_model_status(), _maybe_warm_detector(), unhandled_exception_handler()

### Community 53 - "pipeline.py"
Cohesion: 0.11
Nodes (8): ScanParams, attach_segmentation(), drop_weak_when_confident(), guidance(), block(), recognise(), _upload_text(), whole_photo_detection()

### Community 57 - "numpy"
Cohesion: 0.20
Nodes (9): fit_apply(), fit_interp(), fit_origin(), fit_ridge(), sklearn_crosscheck(), _design(), _fit_ridge(), _inner_alpha() (+1 more)

### Community 58 - "cv2"
Cohesion: 0.16
Nodes (13): main(), pick_frames(), sharpness(), discover(), sha256_bytes(), unique(), write_manifest(), test_picked_frames_respect_minimum_gap() (+5 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.14
Nodes (17): est(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_beyond_experimental_range_is_unavailable_with_a_specific_reason(), test_boundary_jumps_are_bounded_and_documented(), test_density_and_formulas_live_in_one_module(), test_estimation_makes_no_provider_or_network_calls(), test_every_available_estimate_is_physically_consistent_and_never_negative(), test_experimental_range_override_cannot_exclude_the_observed_range() (+9 more)

### Community 71 - "test_dual_vision.py"
Cohesion: 0.08
Nodes (31): _csv(), _env(), _flag(), _int(), load_settings(), ProviderConfig, Settings, compare() (+23 more)

### Community 72 - "env.py"
Cohesion: 0.08
Nodes (3): run_migrations_offline(), run_migrations_online(), ai_weight_enabled()

### Community 113 - "apiClient.js"
Cohesion: 0.29
Nodes (7): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send()

### Community 121 - "benchmark_distance_consistency.py"
Cohesion: 0.14
Nodes (12): complete(), cross_dataset(), fat_oil_propagation(), feats_from(), kaggle_distance_variation(), main(), observe_once(), photo_predictions() (+4 more)

### Community 157 - "test_measurement_status.py"
Cohesion: 0.16
Nodes (8): codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range(), test_oil_needs_a_weight_and_says_so(), test_with_a_model_the_missing_marker_is_the_only_reason(), test_without_a_model_and_without_a_marker_both_real_blockers_are_reported()

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.16
Nodes (15): read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_an_analog_dial_is_never_turned_into_a_number_even_if_the_model_returns_one(), test_mostly_hidden_bird_reports_insufficient_evidence_never_healthy(), test_movement_signs_from_a_sitting_bird_are_never_treated_as_illness() (+7 more)

### Community 165 - "pytest"
Cohesion: 0.05
Nodes (42): last_problems(), load_model(), measured_yield_or_none(), model_problems(), oil_yield_percent(), OilMeasurementError, to_grams(), assert_no_leakage() (+34 more)

### Community 170 - "ScanDetailModal.jsx"
Cohesion: 0.15
Nodes (4): MeasurementEditor(), presentChicken(), ChickenPredictionCard(), ScanDetailModal()

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.08
Nodes (20): estimate_oil(), data(), _fresh_engine(), _models(), test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity(), test_disabled_flag_returns_unavailable_never_an_assumption(), test_edge_weights_are_supported_inclusive(), test_engine_needs_no_ai_provider_or_network() (+12 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.21
Nodes (24): resolve(), box(), run(), scores(), test_a_checker_that_raises_leaves_the_count_uncertain(), boom(), test_a_single_box_is_untouched_and_costs_no_classifier_call(), test_ambiguity_resolved_by_vision_passes_and_is_labelled_as_vision_verified() (+16 more)

### Community 180 - "chicken_count.py"
Cohesion: 0.14
Nodes (11): ask_secondary(), combine(), validate(), enabled(), checker_for(), run(), orch_with(), test_combine_requires_agreement_and_never_guesses() (+3 more)

### Community 181 - "counting.py"
Cohesion: 0.25
Nodes (3): _area(), _crop_score(), overlap()

### Community 183 - "scan_validation_service.py"
Cohesion: 0.18
Nodes (6): _count_check(), normalise_mode(), rejection_message(), validate_image(), _vision_check(), test_service_count_check_combines_primary_chain_and_dedicated_verifier()

### Community 186 - "test_research_scripts.py"
Cohesion: 0.06
Nodes (49): assert_prompt_leak_free(), build_prompt(), default_live_estimator(), run(), dual_vision_report(), main(), _mean(), _metrics() (+41 more)

### Community 187 - "verificationMachine.js"
Cohesion: 0.18
Nodes (13): classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, READY_AFTER, STABLE_AFTER (+5 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.23
Nodes (24): approved_rows(), _latest_prediction(), list_samples(), review(), sync(), add_chicken(), only(), test_accepted_then_rejected_leaves_future_datasets_and_keeps_history() (+16 more)

### Community 191 - "sync_research_dataset.py"
Cohesion: 0.27
Nodes (6): fetch_api(), main(), write_atomic(), write_historical(), test_api_failure_modes_are_reported_without_touching_files(), test_atomic_write_leaves_no_partial_file_when_the_write_fails()

### Community 192 - "weight_evidence.py"
Cohesion: 0.14
Nodes (8): assess(), depth_note(), hints(), mask_data(), _quality_reason(), run_dual_vision(), _wanted(), weight_basis()

### Community 193 - "AIPredictionService"
Cohesion: 0.06
Nodes (27): AIPrediction, MeasurementSchema, AIPredictionService, test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), env(), photo() (+19 more)

### Community 194 - "measurement_status.py"
Cohesion: 0.20
Nodes (3): oil_status(), _reason(), weight_status()

### Community 195 - "research_route.py"
Cohesion: 0.12
Nodes (11): approved_research_csv(), export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), review_research_sample(), scan_research_samples() (+3 more)

### Community 196 - "argparse"
Cohesion: 0.16
Nodes (5): main(), run(), _fit_allometric(), main(), _write()

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.13
Nodes (15): artifact_problems(), consistency_problems(), experimental_range(), _finish(), _finite(), parse_record(), parse_weight(), _predict() (+7 more)

### Community 198 - "json"
Cohesion: 0.08
Nodes (34): audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), build() (+26 more)

### Community 199 - "._effective_values"
Cohesion: 0.29
Nodes (11): record_of(), test_oil_survives_when_health_is_unavailable(), chicken(), pred(), test_experimental_weight_provenance_propagates(), test_measurement_response_schema_exposes_fat_oil_fields_so_edits_do_not_leave_stale_values(), test_missing_weight_withholds_fat_oil_without_touching_other_fields(), test_older_assumption_rows_keep_their_original_values_and_are_labelled_legacy() (+3 more)

### Community 200 - "evaluate_kaggle_weight.py"
Cohesion: 0.22
Nodes (12): load_kaggle(), best_frames(), main(), aggregate(), evaluate(), _f(), frame_status(), local_rows() (+4 more)

### Community 201 - "gemini_client.py"
Cohesion: 0.10
Nodes (11): test_manual_journal_log_is_owned_and_separate_from_estimates(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights() (+3 more)

### Community 202 - "research_collection.py"
Cohesion: 0.11
Nodes (13): fetch_db(), _ai_estimate(), dataset_version(), DecisionError, eligibility(), _features(), _group(), NotEligible (+5 more)

### Community 203 - "display_region"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 204 - "fat_oil_training.py"
Cohesion: 0.17
Nodes (10): build_allometric_artifact(), build_artifact(), fit_allometric(), fit_ols(), leave_one_out(), load_dataset(), load_metadata(), predict() (+2 more)

### Community 205 - "estimate_fat_oil"
Cohesion: 0.20
Nodes (11): enabled(), estimate_fat_oil(), load_models(), _read(), model_diagnostics(), test_out_of_range_weight_is_not_extrapolated_into_fat_and_oil(), test_error_propagation_uses_the_power_law_derivative(), test_inconsistent_models_are_withheld_not_clamped() (+3 more)

### Community 206 - "os"
Cohesion: 0.22
Nodes (7): _coerce(), load_params(), collect(), main(), outcome(), cache_key(), main()

### Community 207 - "_public"
Cohesion: 0.29
Nodes (5): for_chickens(), for_scan(), _public(), test_for_chickens_is_owner_scoped_and_capped(), test_for_scan_is_scoped_to_the_scan_and_the_owner()

### Community 208 - "test_distance_robust.py"
Cohesion: 0.05
Nodes (37): assert_independent(), _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi() (+29 more)

### Community 209 - "ResearchSample"
Cohesion: 0.24
Nodes (3): ResearchSample, ResearchSampleEvent, _apply()

### Community 210 - "reset_cache"
Cohesion: 0.50
Nodes (3): reset_cache(), data(), _env()

### Community 213 - "distance_features.py"
Cohesion: 0.15
Nodes (10): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), stability(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling() (+2 more)

### Community 214 - "csv"
Cohesion: 0.21
Nodes (10): load_rows(), main(), main(), label_kg(), load_labels(), merge_labels(), save_labels(), to_float() (+2 more)

### Community 215 - "extract_chicken_features.py"
Cohesion: 0.17
Nodes (6): main(), mask_for(), main(), secondary_read(), default_raw(), _production_default_for_experimental_extrapolation()

### Community 216 - "analyze"
Cohesion: 0.21
Nodes (8): analyze(), distance_set(), live_photos(), live_photo_only(), extract(), decode(), prepare_image(), test_real_photo_one_chicken_on_a_scale_beside_a_drum_is_one_chicken()

### Community 218 - "classify"
Cohesion: 0.18
Nodes (7): approved_models(), classify(), compatible_models(), _out(), test_angle_geometry_and_unknown_state(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 220 - "HealthScreeningPanel.jsx"
Cohesion: 0.22
Nodes (5): Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE

### Community 221 - "kaggle_configs"
Cohesion: 0.24
Nodes (7): consistency(), kaggle_configs(), frame_cons(), put(), loco_preds(), metrics(), test_consistency_and_accuracy_are_reported_separately()

### Community 222 - "sqlalchemy"
Cohesion: 0.43
Nodes (4): downgrade(), upgrade(), downgrade(), upgrade()

### Community 223 - "fat_oil_science.py"
Cohesion: 0.25
Nodes (4): individual_yield_pct(), oil_volume_ml(), volume_ml(), yield_pct()

### Community 224 - "_box"
Cohesion: 0.67
Nodes (4): _box(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape(), test_existing_rejections_still_apply_to_scale_photos(), validate()

## Knowledge Gaps
- **173 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `weight_evidence.py`, `test_farm_scenes.py`, `._effective_values`, `env.py`, `gemini_client.py`, `test_fat_oil_engine.py`, `test_distance_robust.py`, `test_measurement_status.py`, `test_weight_selection.py`, `test_fat_oil_allometric.py`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `AIPredictionService` (e.g. with `test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient()` and `test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms()`) actually correct?**
  _`AIPredictionService` has 30 INFERRED edges - model-reasoned connections that need verification._
- **Should `ResultsView.jsx` be split into smaller, more focused modules?**
  _Cohesion score 0.10666666666666667 - nodes in this community are weakly interconnected._
- **Why does `MeasurementSchema` connect `AIPredictionService` to `test_fat_oil_engine.py`, `test_farm_scenes.py`, `test_measurement_status.py`, `test_dual_vision.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0735632183908046 - nodes in this community are weakly interconnected._
- **Why does `model_diagnostics()` connect `estimate_fat_oil` to `measurement_status.py`, `pytest`, `main.py`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `pipeline.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10822510822510822 - nodes in this community are weakly interconnected._