# Graph Report - backend  (2026-12-13)

## Corpus Check
- 278 files · ~145,927 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 3, .onnx 3, .example 1)

## Summary
- 2925 nodes · 8972 edges · 119 communities (106 shown, 13 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 597 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b40a4be3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- analyze
- numpy
- test_scan_validation_integration.py
- ScanSummaryController
- sqlalchemy
- test_research_scripts.py
- datetime
- AIPredictionService
- research_collection.py
- json
- ai_prediction_service.py
- test_kaggle_weight_pipeline.py
- ScanBudget
- providers.py
- test_verified_count.py
- UserService
- auth_controller.py
- test_pipeline_integration.py
- test_scan_integrity.py
- test_segmentation.py
- pytest
- test_abstract_email_service.py
- Fake
- test_ai_orchestrator.py
- load_knowledge
- FarmController
- user_service.py
- agents.py
- EmailService
- health_engine.py
- gemini_client.py
- activity_log_route.py
- chicken_image_route.py
- test_scale_reading.py
- test_fat_oil_engine.py
- test_recognition.py
- cv2
- test_dual_vision.py
- test_enhanced_detection.py
- fat_oil_engine.py
- gemini_image_counter.py
- test_scan_cv.py
- gemini_disease_classifier.py
- test_weight_selection.py
- depth.py
- CreateNotificationSchema
- test_measurement_status.py
- test_farm_scenes.py
- extract_roi
- sqlalchemy_orm
- UserController
- screen_chicken
- JournalEntryController
- weight_model.py
- test_framing_feedback.py
- test_onnx_detector.py
- test_research_dataset.py
- NeuronLedger
- health_observation.py
- FastAPI
- math
- fit_weight_model.py
- re
- test_distance_robust.py
- ScanSummaryService
- torch_reference_detector.py
- calibrate
- accuracy.py
- ._effective_values
- post
- chicken_verifier.py
- extract
- ChickenObservation
- assess
- numpy
- view_angle.py
- test_email_verification_session.py
- benchmark_weight_models.py
- cobb_feasibility.py
- openrouter_vision.py
- get
- test_single_mode_counting.py
- run_chicken_detection
- Distance-robust weight prediction: ROI, scale-aware features, angle, tiers, provenance
- Weight and oil regression: collecting data, fitting, deploying
- Provider
- test_strict_weight_mode.py
- Kaggle "Inferring Broiler Chicken Weight" - audit, manifest and evaluation
- ImageQualityError
- assert_independent
- test_enhanced_scan.py
- test_recognition.py
- test_scan_integrity.py
- cobb_author_email_draft.md
- PROVENANCE.md
- ordered_image_results
- ask_secondary
- ScanSession
- landmarks.py
- weight_evidence.py
- AIPredictionController
- chicken_score
- Weight research: pipeline guide and pilot report
- enrich_detections
- run_dual_vision
- FakeDB
- test_automatic_pipeline.py
- _scene
- DetectorUnavailable
- enhance
- data
- NotEligible
- overlap
- test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 123 edges
2. `Fake` - 63 edges
3. `analyze()` - 54 edges
4. `screen_chicken()` - 52 edges
5. `Base` - 51 edges
6. `DetectionService` - 45 edges
7. `get()` - 45 edges
8. `UserService` - 44 edges
9. `ScanParams` - 42 edges
10. `ScanSession` - 42 edges

## Surprising Connections (you probably didn't know these)
- `2. Provider outages (investigated)` --references--> `run_secondary()`  [INFERRED]
  docs/WEIGHT_RESEARCH_REPORT.md → ai/dual_vision.py
- `test_invalid_and_expired_links_are_rejected_with_distinct_codes()` --uses--> `User`  [INFERRED]
  tests/test_email_verification_session.py → models/user.py
- `test_session_failure_keeps_the_account_verified()` --uses--> `User`  [INFERRED]
  tests/test_email_verification_session.py → models/user.py
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  tests/test_fat_oil_engine.py → models/research_sample.py
- `Poultry Health Knowledge Engine (PHKE) data` --references--> `validate_integrity()`  [INFERRED]
  knowledge_base/README.md → services/knowledge_loader.py

## Import Cycles
- None detected.

## Communities (119 total, 13 thin omitted)

### Community 0 - "analyze"
Cohesion: 0.06
Nodes (35): _coerce(), load_params(), detect(), analyze(), drop_weak_when_confident(), whole_photo_detection(), decode_image(), measure_quality() (+27 more)

### Community 1 - "numpy"
Cohesion: 0.05
Nodes (47): contour_mask(), complete(), consistency(), cross_dataset(), distance_set(), fat_oil_propagation(), feats_from(), kaggle_configs() (+39 more)

### Community 2 - "test_scan_validation_integration.py"
Cohesion: 0.23
Nodes (29): MeasurementSchema, bench_pipe(), DetectionService, test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_quick_scan_is_labelled_and_uses_features_when_the_outline_is_reliable(), test_retaking_the_top_photo_replaces_only_that_photo(), test_side_plus_top_gives_one_chicken_with_both_views_and_one_vision_request(), test_top_photo_before_the_side_photo_is_refused() (+21 more)

### Community 3 - "ScanSummaryController"
Cohesion: 0.14
Nodes (19): ScanSummaryController, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history(), get_scan_summary_by_id() (+11 more)

### Community 4 - "sqlalchemy"
Cohesion: 0.04
Nodes (15): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade() (+7 more)

### Community 5 - "test_research_scripts.py"
Cohesion: 0.06
Nodes (45): _resolve_ssl_ca_path(), approved_research_csv(), run_offline(), classify(), fetch_api(), fetch_db(), main(), sync_from_text() (+37 more)

### Community 6 - "datetime"
Cohesion: 0.14
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 7 - "AIPredictionService"
Cohesion: 0.11
Nodes (6): get_measurements(), save_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_unavailable_classification_is_unknown_not_healthy()

### Community 8 - "research_collection.py"
Cohesion: 0.11
Nodes (42): DetectedChicken, ResearchSample, ResearchSampleEvent, _ai_estimate(), _apply(), approved_rows(), DecisionError, eligibility() (+34 more)

### Community 9 - "json"
Cohesion: 0.05
Nodes (51): _flag(), main(), run(), dual_vision_report(), main(), notebook_labels(), summary(), collect() (+43 more)

### Community 10 - "ai_prediction_service.py"
Cohesion: 0.10
Nodes (22): Base, run_migrations_offline(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+14 more)

### Community 11 - "test_kaggle_weight_pipeline.py"
Cohesion: 0.10
Nodes (22): build(), frame_rows(), make_video(), _synthetic_base(), test_a_chicken_with_more_frames_does_not_get_more_weight(), test_audit_finds_corruption_duplicates_and_does_not_open_pickles(), test_audit_reports_missing_license_instead_of_assuming_one(), test_bootstrap_interval_contains_the_point_estimate_and_is_seeded() (+14 more)

### Community 12 - "ScanBudget"
Cohesion: 0.08
Nodes (24): _csv(), _env(), _flag(), _int(), load_settings(), Settings, extract_json(), Orchestrator (+16 more)

### Community 13 - "providers.py"
Cohesion: 0.09
Nodes (14): make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _data_url(), ProviderError, extract_cloudflare_text(), GeminiTextProvider (+6 more)

### Community 14 - "test_verified_count.py"
Cohesion: 0.21
Nodes (24): resolve(), box(), run(), scores(), test_a_checker_that_raises_leaves_the_count_uncertain(), boom(), test_a_single_box_is_untouched_and_costs_no_classifier_call(), test_ambiguity_resolved_by_vision_passes_and_is_labelled_as_vision_verified() (+16 more)

### Community 15 - "UserService"
Cohesion: 0.15
Nodes (5): User, UserService, test_update_email_change_checks_new_email(), test_a_new_link_replaces_the_old_one(), test_simultaneous_verification_has_exactly_one_winner()

### Community 16 - "auth_controller.py"
Cohesion: 0.15
Nodes (21): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+13 more)

### Community 17 - "test_pipeline_integration.py"
Cohesion: 0.29
Nodes (14): assess(), chicken(), seg(), test_ai_estimate_is_designated_by_its_support(), test_contour_mask_covers_the_polygon(), test_corrective_instructions_are_specific_per_failure(), test_disagreement_or_unavailable_second_model_never_withholds(), test_health_screening_survives_when_weight_is_withheld() (+6 more)

### Community 18 - "test_scan_integrity.py"
Cohesion: 0.12
Nodes (6): save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), should_tile(), split_into_tiles()

### Community 19 - "test_segmentation.py"
Cohesion: 0.08
Nodes (29): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+21 more)

### Community 20 - "pytest"
Cohesion: 0.08
Nodes (31): last_problems(), load_model(), measured_yield_or_none(), oil_yield_percent(), OilMeasurementError, to_grams(), export_rows(), import_csv() (+23 more)

### Community 21 - "test_abstract_email_service.py"
Cohesion: 0.16
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 22 - "Fake"
Cohesion: 0.13
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 23 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 24 - "load_knowledge"
Cohesion: 0.09
Nodes (22): Editing rules, Poultry Health Knowledge Engine (PHKE) data, Provenance, Condition, KnowledgeBase, load_knowledge(), _read(), Reference (+14 more)

### Community 25 - "FarmController"
Cohesion: 0.13
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 26 - "user_service.py"
Cohesion: 0.10
Nodes (17): _as_utc(), _hash_token(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_resend_cooldown() (+9 more)

### Community 27 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 28 - "EmailService"
Cohesion: 0.09
Nodes (10): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _session_response(), _set_session_cookie(), _welcome_email_task_for(), app_url(), EmailService (+2 more)

### Community 29 - "health_engine.py"
Cohesion: 0.10
Nodes (14): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), summarize_screening(), _unavailable() (+6 more)

### Community 30 - "gemini_client.py"
Cohesion: 0.12
Nodes (7): test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch(), _sanitize_weight_confidence()

### Community 31 - "activity_log_route.py"
Cohesion: 0.17
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 32 - "chicken_image_route.py"
Cohesion: 0.16
Nodes (10): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+2 more)

### Community 33 - "test_scale_reading.py"
Cohesion: 0.06
Nodes (42): SceneContext, weight_errors(), _capacity_value(), _interpret_analog_dial(), interpret_scale_display(), _number(), scene_report(), test_percentage_error_helper_and_oil_yield_are_separate_quantities() (+34 more)

### Community 34 - "test_fat_oil_engine.py"
Cohesion: 0.10
Nodes (16): estimate_oil(), _models(), test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity(), test_disabled_flag_returns_unavailable_never_an_assumption(), test_edge_weights_are_supported_inclusive(), test_engine_needs_no_ai_provider_or_network(), test_every_in_range_prediction_is_consistent_and_finite(), test_inference_is_constant_time_and_artifacts_are_small() (+8 more)

### Community 35 - "test_recognition.py"
Cohesion: 0.21
Nodes (12): recognise(), Evidence, local_verdict(), LocalVerdict, settle(), ev(), test_a_confident_box_the_classifier_disagrees_with_is_not_trusted_alone(), test_an_ai_outage_never_makes_recognition_worse_than_the_detector_alone() (+4 more)

### Community 36 - "cv2"
Cohesion: 0.15
Nodes (16): blank_display(), crop_display(), display_region(), find_lcd_fields(), pick_frames(), sharpness(), test_picked_frames_respect_minimum_gap(), panel() (+8 more)

### Community 37 - "test_dual_vision.py"
Cohesion: 0.15
Nodes (13): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, ev() (+5 more)

### Community 38 - "test_enhanced_detection.py"
Cohesion: 0.12
Nodes (19): tile_grid(), _area(), _clip(), display_box(), _framing_status(), _inter(), validate_detections(), b() (+11 more)

### Community 39 - "fat_oil_engine.py"
Cohesion: 0.16
Nodes (14): artifact_problems(), consistency_problems(), enabled(), estimate_fat_oil(), _finite(), load_models(), parse_record(), parse_weight() (+6 more)

### Community 40 - "gemini_image_counter.py"
Cohesion: 0.14
Nodes (10): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), _get_image_dimensions(), _iou_and_containment() (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.14
Nodes (24): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_box_extending_past_frame_is_partial(), test_cm_features_use_calibrated_scale() (+16 more)

### Community 42 - "gemini_disease_classifier.py"
Cohesion: 0.12
Nodes (15): test_named_disease_requires_confirmed_visible_signs(), fail_gemini(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), DiseaseClassificationError (+7 more)

### Community 43 - "test_weight_selection.py"
Cohesion: 0.19
Nodes (19): mark_scale_applied(), verified_scale(), chicken(), digital(), pred(), test_analog_dial_selected_as_approximate(), test_dependent_oil_uses_the_scale_weight_not_the_earlier_guess(), test_market_readiness_uses_the_scale_weight() (+11 more)

### Community 44 - "depth.py"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

### Community 45 - "CreateNotificationSchema"
Cohesion: 0.17
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 46 - "test_measurement_status.py"
Cohesion: 0.14
Nodes (19): weight_status(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), codes(), Row, test_a_nonspecific_sign_is_named_not_described_generically(), test_an_available_weight_has_no_reasons() (+11 more)

### Community 47 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 48 - "extract_roi"
Cohesion: 0.17
Nodes (11): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+3 more)

### Community 49 - "sqlalchemy_orm"
Cohesion: 0.10
Nodes (11): _detect_ssl_mode(), _ensure_database_exists(), get_db(), count_chickens(), ChickenPredictionSchema, ImageTypeSchema, MeasurementResponseSchema, BoundingBox (+3 more)

### Community 50 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 51 - "screen_chicken"
Cohesion: 0.20
Nodes (22): ChickenObservation, screen_chicken(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate() (+14 more)

### Community 52 - "JournalEntryController"
Cohesion: 0.19
Nodes (12): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+4 more)

### Community 53 - "weight_model.py"
Cohesion: 0.16
Nodes (14): last_problems(), load_model(), predict_weight(), _unavailable(), oil_status(), _reason(), estimate_weight(), _synthetic_weight_csv() (+6 more)

### Community 54 - "test_framing_feedback.py"
Cohesion: 0.20
Nodes (18): guidance(), block(), _upload_text(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther() (+10 more)

### Community 55 - "test_onnx_detector.py"
Cohesion: 0.11
Nodes (18): detect_tiled(), filter_false_positives(), letterbox(), postprocess(), preprocess(), _touches_interior_edge(), _box(), raw() (+10 more)

### Community 56 - "test_research_dataset.py"
Cohesion: 0.12
Nodes (19): discover(), sha256_bytes(), assert_no_leakage(), test_feature_names_cannot_carry_the_target_or_scale_evidence(), _jpg(), _rows(), test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not(), test_discovers_all_supported_extensions_and_ignores_others() (+11 more)

### Community 57 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 58 - "health_observation.py"
Cohesion: 0.09
Nodes (17): map_bounded(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom(), build_prompt(), _facts_block() (+9 more)

### Community 59 - "FastAPI"
Cohesion: 0.12
Nodes (11): FeedbackController, _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), unhandled_exception_handler(), submit_feedback() (+3 more)

### Community 60 - "math"
Cohesion: 0.16
Nodes (14): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), run(), _validate(), classification_metrics(), seg() (+6 more)

### Community 61 - "fit_weight_model.py"
Cohesion: 0.20
Nodes (12): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+4 more)

### Community 62 - "re"
Cohesion: 0.12
Nodes (14): audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), _col() (+6 more)

### Community 63 - "test_distance_robust.py"
Cohesion: 0.13
Nodes (10): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_approved_angle_model_and_experimental_flag_ordering(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_out_of_range_weight_is_not_extrapolated_into_fat_and_oil(), test_provenance_matches_the_authoritative_selector() (+2 more)

### Community 65 - "torch_reference_detector.py"
Cohesion: 0.13
Nodes (10): _maybe_warm_detector(), warm(), _get_model(), _threads(), detect(), DetectorUnavailable, _get_model(), memory_limit_mb() (+2 more)

### Community 66 - "calibrate"
Cohesion: 0.21
Nodes (11): _allowed_ids(), calibrate(), _failure(), _get_detector(), ScanParams, _scene(), test_marker_gives_scale_and_structured_fields(), test_missing_marker_is_explicit_and_not_a_scale() (+3 more)

### Community 67 - "accuracy.py"
Cohesion: 0.29
Nodes (4): compare_methods(), evaluate(), _float(), method_group()

### Community 68 - "._effective_values"
Cohesion: 0.26
Nodes (11): ai_weight_enabled(), record_of(), chicken(), pred(), test_experimental_weight_provenance_propagates(), test_measurement_response_schema_exposes_fat_oil_fields_so_edits_do_not_leave_stale_values(), test_missing_weight_withholds_fat_oil_without_touching_other_fields(), test_older_assumption_rows_keep_their_original_values_and_are_labelled_legacy() (+3 more)

### Community 69 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 70 - "chicken_verifier.py"
Cohesion: 0.20
Nodes (8): cv(), main(), metrics(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), _ask_models(), _shrink(), verify_chicken()

### Community 71 - "extract"
Cohesion: 0.16
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling(), test_relative_depth_is_never_metric() (+1 more)

### Community 72 - "ChickenObservation"
Cohesion: 0.21
Nodes (3): ImageQuality, Observation, ScaleReading

### Community 73 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 74 - "numpy"
Cohesion: 0.08
Nodes (27): stability(), cv_predict(), grouped_folds(), main(), metrics(), fit(), grouped_cv(), load() (+19 more)

### Community 75 - "view_angle.py"
Cohesion: 0.18
Nodes (7): approved_models(), classify(), compatible_models(), _out(), test_angle_geometry_and_unknown_state(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 76 - "test_email_verification_session.py"
Cohesion: 0.09
Nodes (6): EmailNotVerifiedError, EmailVerificationError, env(), make_user(), test_invalid_and_expired_links_are_rejected_with_distinct_codes(), test_session_failure_keeps_the_account_verified()

### Community 77 - "benchmark_weight_models.py"
Cohesion: 0.14
Nodes (16): get_orchestrator(), assert_prompt_leak_free(), build_prompt(), default_live_estimator(), main(), _mean(), _metrics(), recorded_ai_baseline() (+8 more)

### Community 78 - "cobb_feasibility.py"
Cohesion: 0.23
Nodes (7): main(), measure(), photos_of(), list_archive(), main(), parse_stamp(), test_arabic_indic_timestamps_are_parsed()

### Community 79 - "openrouter_vision.py"
Cohesion: 0.18
Nodes (10): fail_router(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), _compute_oil_ml(), _sanitize_weight(), _detect_mime_type(), _extract_json_array(), get_disease_insights_batch_openrouter(), _image_to_data_url() (+2 more)

### Community 80 - "get"
Cohesion: 0.08
Nodes (19): get_current_user_id(), optional_user_id(), ai_status(), export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens() (+11 more)

### Community 81 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 82 - "run_chicken_detection"
Cohesion: 0.27
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 83 - "Distance-robust weight prediction: ROI, scale-aware features, angle, tiers, provenance"
Cohesion: 0.22
Nodes (8): Confirmed cause of the 1.50 kg, Distance-robust weight prediction: ROI, scale-aware features, angle, tiers, provenance, Fat / oil, Follow-up: complete tables and answers (all numbers from `results/distance_consistency.json`), Limitations, Measured findings (grouped leave-one-chicken-out, 29 chickens, strict production framing), The 2.13 kg chicken (diagnostic development samples, one animal; NOT independent validation), What was added

### Community 84 - "Weight and oil regression: collecting data, fitting, deploying"
Cohesion: 0.25
Nodes (7): 1. Collect, 2. Fit (offline, no GPU, no paid service), 3. Deploy, Camera distance, Experimental collected-fat / extractable-oil regression (research data, 5 chickens), Weight and oil regression: collecting data, fitting, deploying, What each number means

### Community 85 - "Provider"
Cohesion: 0.12
Nodes (9): ProviderConfig, build_providers(), Provider, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__() (+1 more)

### Community 86 - "test_strict_weight_mode.py"
Cohesion: 0.57
Nodes (5): chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental(), test_strict_mode_does_not_affect_measured_or_regression_weights(), test_strict_mode_reports_weight_unavailable_not_an_ai_guess()

### Community 87 - "Kaggle "Inferring Broiler Chicken Weight" - audit, manifest and evaluation"
Cohesion: 0.29
Nodes (6): Commands (all resumable; run from `backend/`), Kaggle "Inferring Broiler Chicken Weight" - audit, manifest and evaluation, Measured results (39 labelled chicken groups, 345 frames, leave-one-chicken-out; `results/*.json`), Original methodology (from `TrainWeight.ipynb`, read as text, never executed), Verified weight labels (`manifests/kaggle_video_manifest.csv`), What the data actually is (confirmed by audit, `manifests/kaggle_audit.json`)

### Community 88 - "ImageQualityError"
Cohesion: 0.11
Nodes (6): DetectionController, mask_summary(), rejection_message(), GeminiCountingError, ImageQualityError, save_compressed_image()

### Community 90 - "test_enhanced_scan.py"
Cohesion: 0.17
Nodes (11): aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other(), test_centimetres_use_each_photos_own_scale_never_the_other_photos() (+3 more)

### Community 91 - "test_recognition.py"
Cohesion: 0.18
Nodes (12): fake(), _jpeg(), test_agreement_does_not_call_the_vision_model(), test_ai_confirms_a_chicken_the_detector_cannot_box_as_a_whole_photo_region(), test_ai_saying_no_removes_confident_boxes_and_rejects(), test_framing_distinguishes_small_from_large_without_inventing_a_distance(), test_live_frames_never_run_recognition_or_ask_the_vision_model(), test_recognition_does_not_depend_on_the_marker_or_weight_model() (+4 more)

### Community 92 - "test_scan_integrity.py"
Cohesion: 0.16
Nodes (12): BatchPredictionResponseSchema, healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe() (+4 more)

### Community 97 - "ask_secondary"
Cohesion: 0.14
Nodes (11): ask_secondary(), combine(), validate(), _count_check(), _vision_check(), orch_with(), test_combine_requires_agreement_and_never_guesses(), test_count_answers_are_validated() (+3 more)

### Community 98 - "ScanSession"
Cohesion: 0.33
Nodes (11): Farm, ScanSession, ScanType, env(), test_summary_does_not_count_low_confidence_findings_as_disease(), test_user_correction_replaces_display_and_totals_but_keeps_ai_estimate(), test_measurement_roundtrip_ownership_and_partial_update(), test_export_import_round_trip_validates_ownership_duplicates_and_pairs() (+3 more)

### Community 99 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 100 - "weight_evidence.py"
Cohesion: 0.15
Nodes (4): depth_note(), hints(), _quality_reason(), weight_basis()

### Community 101 - "AIPredictionController"
Cohesion: 0.23
Nodes (5): AIPredictionController, get_predictions_by_session(), _parse_reported(), predict_disease(), test_http_response_contract_keeps_every_new_field()

### Community 102 - "chicken_score"
Cohesion: 0.21
Nodes (6): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor()

### Community 103 - "Weight research: pipeline guide and pilot report"
Cohesion: 0.22
Nodes (8): 1. How research data now flows, 2. Provider outages (investigated), 3. The eight questions, 4. Remaining limitations, Controlled evaluation / training input, Local sync (your computer; Render cannot write into your repo), Rollback, Weight research: pipeline guide and pilot report

### Community 104 - "enrich_detections"
Cohesion: 0.33
Nodes (7): enrich_detections(), det(), test_depth_failure_never_breaks_enrichment(), test_depth_features_use_the_shared_map_and_mask(), test_depth_model_is_released_after_each_photo_by_default(), test_enrichment_adds_geometry_but_no_depth_when_disabled(), test_unreliable_mask_gets_no_optional_evidence()

### Community 105 - "run_dual_vision"
Cohesion: 0.29
Nodes (6): run_dual_vision(), _wanted(), _dv_orch(), test_dual_vision_request_cap_per_scan(), test_dual_vision_runs_conditionally_records_conflict_and_keeps_scale_reading(), test_dual_vision_step_is_inert_and_safe_when_disabled()

### Community 106 - "FakeDB"
Cohesion: 0.25
Nodes (4): FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked()

### Community 107 - "test_automatic_pipeline.py"
Cohesion: 0.52
Nodes (5): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image()

### Community 108 - "_scene"
Cohesion: 0.33
Nodes (5): _scene(), test_branches_are_separate_and_original_is_untouched(), test_invalid_crops_raise_instead_of_returning_the_whole_photo(), test_roi_rejects_misaligned_mask_and_anchor_is_explicit(), test_roi_without_mask_is_plain_crop_and_says_so()

### Community 109 - "DetectorUnavailable"
Cohesion: 0.40
Nodes (4): DetectorUnavailable, test_detector_failure_is_503_and_never_bypassed(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one()

### Community 110 - "enhance"
Cohesion: 0.33
Nodes (4): enhance(), _lenient(), merge_boxes(), _typical_long_side()

### Community 111 - "data"
Cohesion: 0.33
Nodes (5): checker_for(), run(), reset_cache(), data(), _fresh_engine()

## Knowledge Gaps
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `analyze`, `test_scan_validation_integration.py`, `research_collection.py`, `ai_prediction_service.py`, `test_pipeline_integration.py`, `test_scan_integrity.py`, `pytest`, `agents.py`, `gemini_client.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `test_enhanced_detection.py`, `gemini_disease_classifier.py`, `test_weight_selection.py`, `CreateNotificationSchema`, `test_measurement_status.py`, `test_farm_scenes.py`, `sqlalchemy_orm`, `test_distance_robust.py`, `ScanSummaryService`, `._effective_values`, `openrouter_vision.py`, `test_strict_weight_mode.py`, `test_enhanced_scan.py`, `test_scan_integrity.py`, `ScanSession`, `weight_evidence.py`, `AIPredictionController`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `analyze` be split into smaller, more focused modules?**
  _Cohesion score 0.058276333789329685 - nodes in this community are weakly interconnected._
- **Why does `get()` connect `get` to `chicken_image_route.py`, `analyze`, `ScanSummaryController`, `AIPredictionController`, `test_research_scripts.py`, `AIPredictionService`, `datetime`, `json`, `CreateNotificationSchema`, `auth_controller.py`, `UserController`, `JournalEntryController`, `FarmController`, `FastAPI`, `activity_log_route.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.05388151174668029 - nodes in this community are weakly interconnected._
- **Why does `CreateNotificationSchema` connect `CreateNotificationSchema` to `test_scan_validation_integration.py`, `datetime`, `AIPredictionService`, `ai_prediction_service.py`, `auth_controller.py`, `EmailService`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._