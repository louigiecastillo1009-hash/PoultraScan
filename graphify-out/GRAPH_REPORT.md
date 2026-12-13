# Graph Report - Poultry Scanner  (2026-12-13)

## Corpus Check
- 486 files · ~220,928 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 7, .onnx 3, .css 2)

## Summary
- 1544 nodes · 3556 edges · 248 communities (65 shown, 183 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 66 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `05ef7284`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ResultsView.jsx
- ChickenCard.jsx
- test_weight_selection.py
- main.py
- pipeline.py
- AIPredictionService
- cv2
- test_fat_oil_allometric.py
- test_dual_vision.py
- env.py
- apiClient.js
- benchmark_distance_consistency.py
- test_measurement_status.py
- test_farm_scenes.py
- math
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
- test_scan_validation_integration.py
- measurement_status.py
- Session
- fit_fat_oil_models.py
- fat_oil_engine.py
- json
- ._effective_values
- numpy
- gemini_client.py
- research_collection.py
- display_region
- fat_oil_training.py
- estimate_fat_oil
- os
- pytest
- extract_roi
- ResearchSample
- reset_cache
- distance_features.py
- csv
- _production_default_for_experimental_extrapolation
- test_real_photo_one_chicken_on_a_scale_beside_a_drum_is_one_chicken
- test_plain_language.py
- classify
- HealthScreeningPanel.jsx
- .predict
- sqlalchemy
- fat_oil_science.py
- _box
- allometric_problems
- extrapolation_enabled
- evaluate_unseen_fat_oil.py
- scanPresentation.js
- test_distance_robust.py
- benchmark_fat_oil_architectures.py
- assess
- main
- to_csv
- research_route.py
- assert_prompt_leak_free
- ai_prediction_schema.py
- report_fat_oil_validation.py
- ResearchApproval.jsx
- default_live_estimator
- load_model
- decide_market_readiness
- db
- unhandled_exception_handler
- assert_independent
- price_consistency
- assess_market_readiness
- env

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 60 edges
2. `estimate_oil()` - 28 edges
3. `sync()` - 25 edges
4. `est()` - 23 edges
5. `review()` - 23 edges
6. `analyze()` - 23 edges
7. `loo_evaluate()` - 21 edges
8. `resolve()` - 21 edges
9. `add_chicken()` - 21 edges
10. `extract_roi()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient()` --uses--> `AIPredictionService`  [INFERRED]
  backend/tests/test_distance_robust.py → backend/services/ai_prediction_service.py
- `test_a_crash_in_the_review_layer_never_breaks_the_scan()` --uses--> `AIPredictionService`  [INFERRED]
  backend/tests/test_scan_validation_integration.py → backend/services/ai_prediction_service.py
- `test_a_failure_while_saving_one_chicken_leaves_no_partial_rows()` --uses--> `AIPredictionService`  [INFERRED]
  backend/tests/test_scan_validation_integration.py → backend/services/ai_prediction_service.py
- `test_flagged_chicken_is_reviewed_persisted_and_market_decision_stays_deterministic()` --uses--> `AIPredictionService`  [INFERRED]
  backend/tests/test_scan_validation_integration.py → backend/services/ai_prediction_service.py
- `test_health_screening_and_weight_eligibility_are_separate()` --uses--> `AIPredictionService`  [INFERRED]
  backend/tests/test_scan_validation_integration.py → backend/services/ai_prediction_service.py

## Import Cycles
- None detected.

## Communities (248 total, 183 thin omitted)

### Community 7 - "ResultsView.jsx"
Cohesion: 0.12
Nodes (5): presentChicken(), ResultsView(), authoritativeFatG(), authoritativeOilMl(), totalOil()

### Community 11 - "ChickenCard.jsx"
Cohesion: 0.32
Nodes (14): apiRequest(), ChickenCard(), ChickenList(), oilCell(), ChickenTable(), oilCell(), MeasurementEditor(), ResearchDetails() (+6 more)

### Community 24 - "test_weight_selection.py"
Cohesion: 0.22
Nodes (18): verified_scale(), chicken(), digital(), pred(), test_analog_dial_selected_as_approximate(), test_dependent_oil_uses_the_scale_weight_not_the_earlier_guess(), test_market_readiness_uses_the_scale_weight(), test_multiple_chickens_never_share_one_reading() (+10 more)

### Community 38 - "main.py"
Cohesion: 0.09
Nodes (3): lifespan(), _log_model_status(), _maybe_warm_detector()

### Community 53 - "pipeline.py"
Cohesion: 0.12
Nodes (11): _coerce(), load_params(), ScanParams, analyze(), attach_segmentation(), drop_weak_when_confident(), guidance(), block() (+3 more)

### Community 57 - "AIPredictionService"
Cohesion: 0.12
Nodes (5): MeasurementSchema, AIPredictionService, public_record(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight()

### Community 58 - "cv2"
Cohesion: 0.10
Nodes (24): live_photo_only(), main(), pick_frames(), sharpness(), decode(), discover(), label_kg(), sha256_bytes() (+16 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.10
Nodes (26): MeasurementResponseSchema, est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_beyond_experimental_range_is_unavailable_with_a_specific_reason(), test_boundary_selection_reports_raw_and_processed_range_status_separately(), test_density_and_formulas_live_in_one_module() (+18 more)

### Community 71 - "test_dual_vision.py"
Cohesion: 0.10
Nodes (28): _csv(), _env(), _flag(), _int(), load_settings(), ProviderConfig, Settings, compare() (+20 more)

### Community 72 - "env.py"
Cohesion: 0.08
Nodes (3): run_migrations_offline(), run_migrations_online(), ai_weight_enabled()

### Community 113 - "apiClient.js"
Cohesion: 0.27
Nodes (6): BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send()

### Community 121 - "benchmark_distance_consistency.py"
Cohesion: 0.09
Nodes (26): stability(), complete(), consistency(), cross_dataset(), distance_set(), fat_oil_propagation(), feats_from(), kaggle_configs() (+18 more)

### Community 157 - "test_measurement_status.py"
Cohesion: 0.16
Nodes (8): codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range(), test_oil_needs_a_weight_and_says_so(), test_with_a_model_the_missing_marker_is_the_only_reason(), test_without_a_model_and_without_a_marker_both_real_blockers_are_reported()

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.16
Nodes (15): read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_an_analog_dial_is_never_turned_into_a_number_even_if_the_model_returns_one(), test_mostly_hidden_bird_reports_insufficient_evidence_never_healthy(), test_movement_signs_from_a_sitting_bird_are_never_treated_as_illness() (+7 more)

### Community 165 - "math"
Cohesion: 0.13
Nodes (12): measured_yield_or_none(), model_problems(), oil_yield_percent(), OilMeasurementError, to_grams(), test_classification_metrics_counts_inconclusive_separately(), test_invalid_measurements_raise_instead_of_returning_numbers(), test_oil_fit_script_refuses_small_data_and_writes_model_otherwise() (+4 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.08
Nodes (18): estimate_oil(), data(), _fresh_engine(), _models(), test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity(), test_disabled_flag_returns_unavailable_never_an_assumption(), test_edge_weights_are_supported_inclusive(), test_engine_needs_no_ai_provider_or_network() (+10 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.21
Nodes (24): resolve(), box(), run(), scores(), test_a_checker_that_raises_leaves_the_count_uncertain(), boom(), test_a_single_box_is_untouched_and_costs_no_classifier_call(), test_ambiguity_resolved_by_vision_passes_and_is_labelled_as_vision_verified() (+16 more)

### Community 180 - "chicken_count.py"
Cohesion: 0.15
Nodes (10): ask_secondary(), combine(), validate(), checker_for(), run(), orch_with(), test_combine_requires_agreement_and_never_guesses(), test_count_answers_are_validated() (+2 more)

### Community 181 - "counting.py"
Cohesion: 0.22
Nodes (3): _area(), _crop_score(), overlap()

### Community 183 - "scan_validation_service.py"
Cohesion: 0.18
Nodes (6): _count_check(), normalise_mode(), rejection_message(), validate_image(), _vision_check(), test_service_count_check_combines_primary_chain_and_dedicated_verifier()

### Community 186 - "test_research_scripts.py"
Cohesion: 0.22
Nodes (13): run_offline(), classify(), dataset_rows(), test_conflicting_readers_are_ambiguous_with_no_label(), test_interference_downgrades_a_verified_label(), test_live_outcomes_keep_unavailable_failed_ok_and_not_applicable_apart(), test_missing_crop_file_is_not_applicable(), test_missing_feature_is_not_applicable_not_a_failed_prediction() (+5 more)

### Community 187 - "verificationMachine.js"
Cohesion: 0.18
Nodes (13): classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, READY_AFTER, STABLE_AFTER (+5 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.23
Nodes (24): approved_rows(), history(), list_samples(), review(), stats(), sync(), add_chicken(), only() (+16 more)

### Community 191 - "sync_research_dataset.py"
Cohesion: 0.18
Nodes (10): fetch_api(), fetch_db(), main(), SyncError, validate_csv(), write_atomic(), write_historical(), test_api_failure_modes_are_reported_without_touching_files() (+2 more)

### Community 192 - "weight_evidence.py"
Cohesion: 0.18
Nodes (7): assess(), depth_note(), hints(), mask_data(), _quality_reason(), _wanted(), weight_basis()

### Community 193 - "test_scan_validation_integration.py"
Cohesion: 0.17
Nodes (22): AIPrediction, _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan(), test_a_failure_while_saving_one_chicken_leaves_no_partial_rows(), test_detector_failure_is_503_and_never_bypassed() (+14 more)

### Community 194 - "measurement_status.py"
Cohesion: 0.32
Nodes (3): oil_status(), _reason(), weight_status()

### Community 195 - "Session"
Cohesion: 0.21
Nodes (8): health_check(), approved_research_csv(), export_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), scan_research_samples(), scanner_accuracy()

### Community 196 - "fit_fat_oil_models.py"
Cohesion: 0.43
Nodes (5): _fit_allometric(), main(), _write(), test_fit_script_refuses_to_overwrite_an_approved_model(), test_shipped_artifacts_match_a_fresh_fit_and_are_experimental()

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.13
Nodes (12): artifact_problems(), consistency_problems(), experimental_range(), _finish(), _finite(), parse_record(), record_of(), _slope() (+4 more)

### Community 198 - "json"
Cohesion: 0.09
Nodes (33): audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), build() (+25 more)

### Community 199 - "._effective_values"
Cohesion: 0.39
Nodes (9): chicken(), pred(), test_experimental_weight_provenance_propagates(), test_measurement_response_schema_exposes_fat_oil_fields_so_edits_do_not_leave_stale_values(), test_missing_weight_withholds_fat_oil_without_touching_other_fields(), test_older_assumption_rows_keep_their_original_values_and_are_labelled_legacy(), test_out_of_range_weight_reports_the_range_reason_and_keeps_weight(), test_stored_prediction_reopens_with_identical_values_and_provenance() (+1 more)

### Community 200 - "numpy"
Cohesion: 0.14
Nodes (16): best_frames(), main(), evaluate(), fit_apply(), frame_status(), local_rows(), main(), read() (+8 more)

### Community 201 - "gemini_client.py"
Cohesion: 0.10
Nodes (10): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+2 more)

### Community 202 - "research_collection.py"
Cohesion: 0.10
Nodes (14): _ai_estimate(), DecisionError, eligibility(), _features(), for_chickens(), for_scan(), _group(), _latest_prediction() (+6 more)

### Community 203 - "display_region"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 204 - "fat_oil_training.py"
Cohesion: 0.11
Nodes (18): individual_yield_pct(), oil_volume_ml(), build_allometric_artifact(), build_artifact(), fit_allometric(), fit_interp(), fit_ols(), fit_origin() (+10 more)

### Community 205 - "estimate_fat_oil"
Cohesion: 0.12
Nodes (17): enabled(), _estimate(), estimate_fat_oil(), load_models(), parse_weight(), _predict(), _read(), _unavailable() (+9 more)

### Community 206 - "os"
Cohesion: 0.09
Nodes (22): main(), run(), collect(), main(), outcome(), main(), mask_for(), cache_key() (+14 more)

### Community 207 - "pytest"
Cohesion: 0.12
Nodes (14): test_error_range_scales_with_weight_error(), test_fixed_assumption_is_retired_and_research_regression_is_used(), test_percentage_error_formula(), test_regression_metrics_known_values(), _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts(), test_evaluation_script_reports_methods_and_distance_consistency(), test_fitting_produces_an_activatable_artifact_and_reports_what_it_dropped() (+6 more)

### Community 208 - "extract_roi"
Cohesion: 0.14
Nodes (16): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+8 more)

### Community 209 - "ResearchSample"
Cohesion: 0.24
Nodes (3): ResearchSample, ResearchSampleEvent, _apply()

### Community 210 - "reset_cache"
Cohesion: 0.50
Nodes (3): reset_cache(), data(), _env()

### Community 213 - "distance_features.py"
Cohesion: 0.17
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling(), test_relative_depth_is_never_metric() (+1 more)

### Community 214 - "csv"
Cohesion: 0.17
Nodes (7): dual_vision_report(), load_rows(), main(), digits_match(), load_dataset(), load_labels(), test_digits_match_corroborates_digits_but_never_rescales()

### Community 218 - "classify"
Cohesion: 0.18
Nodes (7): approved_models(), classify(), compatible_models(), _out(), test_angle_geometry_and_unknown_state(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 220 - "HealthScreeningPanel.jsx"
Cohesion: 0.32
Nodes (5): Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE

### Community 222 - "sqlalchemy"
Cohesion: 0.43
Nodes (4): downgrade(), upgrade(), downgrade(), upgrade()

### Community 224 - "_box"
Cohesion: 0.67
Nodes (4): _box(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape(), test_existing_rejections_still_apply_to_scale_photos(), validate()

### Community 225 - "allometric_problems"
Cohesion: 0.50
Nodes (3): allometric_problems(), test_artifacts_separate_observed_and_experimental_ranges_and_are_not_approved(), test_invalid_allometric_artifact_is_rejected()

### Community 227 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.25
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.17
Nodes (14): TotalsFooter(), CONCERN, displayWeight(), formatPercent(), formatScientific(), formatWeightKg(), formatWholeEstimate(), HEALTH_STATE (+6 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.14
Nodes (10): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_approved_angle_model_and_experimental_flag_ordering(), test_benchmark_loco_never_trains_on_the_held_out_chicken(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_provenance_matches_the_authoritative_selector() (+2 more)

### Community 230 - "benchmark_fat_oil_architectures.py"
Cohesion: 0.18
Nodes (9): architectures(), c3(), chicken6_attribution(), evaluate(), _logit_fit(), _logit_predict(), loo(), _m() (+1 more)

### Community 231 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 232 - "main"
Cohesion: 0.19
Nodes (12): main(), _mean(), _metrics(), recorded_ai_baseline(), render_markdown(), summarise_live(), _dataset_dir(), test_benchmark_counts_invalid_research_records_instead_of_using_them() (+4 more)

### Community 233 - "to_csv"
Cohesion: 0.26
Nodes (11): sync_from_text(), dataset_version(), _safe(), to_csv(), test_csv_injection_is_neutralised(), make_csv(), row(), test_sync_drops_duplicates_ai_labels_bad_units_and_bad_features() (+3 more)

### Community 234 - "research_route.py"
Cohesion: 0.20
Nodes (3): import_measurements(), review_research_sample(), SampleReview

### Community 235 - "assert_prompt_leak_free"
Cohesion: 0.27
Nodes (7): assert_prompt_leak_free(), build_prompt(), run_live(), test_benchmark_prompt_cannot_carry_the_label(), test_numeric_coincidence_between_a_feature_and_the_label_is_not_a_leak(), test_prompts_cannot_contain_the_label_or_the_scale(), test_provider_exception_is_unavailable_not_a_crash()

### Community 236 - "ai_prediction_schema.py"
Cohesion: 0.28
Nodes (3): BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema

### Community 237 - "report_fat_oil_validation.py"
Cohesion: 0.39
Nodes (7): fitted_rows(), main(), metrics(), show(), summarise(), table(), targets()

### Community 238 - "ResearchApproval.jsx"
Cohesion: 0.32
Nodes (3): ResearchAPI, ResearchApproval(), scaleText()

### Community 239 - "default_live_estimator"
Cohesion: 0.50
Nodes (3): default_live_estimator(), run(), _validate()

### Community 240 - "load_model"
Cohesion: 0.50
Nodes (3): last_problems(), load_model(), test_oil_artifact_guard()

### Community 242 - "db"
Cohesion: 0.50
Nodes (3): test_export_import_round_trip_validates_ownership_duplicates_and_pairs(), db(), test_manual_journal_log_is_owned_and_separate_from_estimates()

## Knowledge Gaps
- **183 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `test_scan_validation_integration.py`, `test_farm_scenes.py`, `math`, `test_distance_robust.py`, `env.py`, `gemini_client.py`, `test_fat_oil_engine.py`, `test_fat_oil_allometric.py`, `test_measurement_status.py`, `test_weight_selection.py`, `.predict`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `AIPredictionService` (e.g. with `test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient()` and `test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms()`) actually correct?**
  _`AIPredictionService` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Should `ResultsView.jsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11688311688311688 - nodes in this community are weakly interconnected._
- **Why does `distance_set()` connect `benchmark_distance_consistency.py` to `cv2`, `json`, `assess`, `extract_roi`, `pipeline.py`, `distance_features.py`, `classify`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08615384615384615 - nodes in this community are weakly interconnected._
- **Why does `aggregate()` connect `benchmark_distance_consistency.py` to `numpy`, `.predict`, `json`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `pipeline.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1225071225071225 - nodes in this community are weakly interconnected._