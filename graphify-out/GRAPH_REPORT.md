# Graph Report - Poultry Scanner  (2026-12-15)

## Corpus Check
- 602 files · ~342,658 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 24 file(s) not represented in the graph (top: (none) 9, .csv 3, .onnx 3)

## Summary
- 5101 nodes · 14898 edges · 162 communities (142 shown, 20 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 642 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8bb97622`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- agents.py
- ScanSessionController
- ScanSummaryController
- pio_common.py
- decide_market_readiness
- test_segmentation.py
- routes.jsx
- test_resilience.py
- test_abstract_email_service.py
- AuthController
- Fake
- test_object_validation.py
- frontend/package.json
- Surface
- ScanDetailModal.jsx
- chicken_image_route.py
- UnionFind
- src/components/index.js
- time
- activity_log_route.py
- useAuth
- fit_weight_model.py
- health_engine.py
- test_dual_vision.py
- AIPredictionService
- args.yaml
- benchmark_distance_consistency.py
- project.yml
- test_research_dataset.py
- training_config.yaml
- typing
- validate
- v2_common.py
- load_settings
- farm_route.py
- ScanParams
- ._effective_values
- evaluate_gel_models.py
- gemini_client.py
- openrouter_vision.py
- test_measurement_status.py
- psgcApi.js
- datetime
- test_ai_orchestrator.py
- test_scale_reading.py
- pio_v2/training_config.yaml
- test_smartphone_benchmark.py
- photo_storage.py
- prepare-live-assets.mjs
- test_enhanced_scan.py
- UserService
- ScanParams
- UserController
- hashlib
- regression_metrics
- re
- .oxlintrc.json
- OpenRouterVisionError
- math
- screen_chicken
- vercel.json
- test_fat_oil_allometric.py
- evaluate_unseen_fat_oil.py
- useLocalDetection.js
- providers.py
- chicken_verifier.py
- Farm.jsx
- io
- Provider
- pytest
- test_individual_assessment.py
- gemini_image_counter.py
- CameraDetectionOverlay.jsx
- NeuronLedger
- test_provider_failure_kind.py
- ScanBudget
- CameraCaptureModal.jsx
- test_pipeline_integration.py
- benchmark_assessment_coverage.py
- benchmark_fat_oil_architectures.py
- assess
- journal_entry_route.py
- BottomNav.jsx
- cv2
- guards
- test_recognition.py
- weight_evidence.py
- database.py
- local_verdict
- test_output_adapter.py
- test_geometry.py
- landmarks.py
- health_engine.py
- test_v2_notebook.py
- build_components
- gate.py
- resilience.py
- object_validation.py
- export
- post
- smoke
- ai_prediction_route.py
- pilot
- test_single_mode_counting.py
- inits
- test_benchmark_coverage_script.py
- roboflow_client.py
- check_ai_providers.py
- apiRequest
- count_chickens
- ordered_image_results
- match
- main.py
- report_fat_oil_validation.py
- json
- test_automatic_pipeline.py
- fixture
- trace_group_assessment.py
- test_final_photos_always_pass_the_object_verifier
- ndarray
- local_screen
- assert_independent
- health_observation.py
- test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest
- plainLanguage.js
- fake
- get
- ChickenObservation
- scene
- test_farm_scenes.py
- sqlalchemy
- AiScan.jsx
- test_fat_oil_engine.py
- test_verified_count.py
- test_group_limit_and_recovery.py
- EmailService
- test_research_collection.py
- cv2
- .predict
- fat_oil_engine.py
- test_research_scripts.py
- load_model
- extract_roi
- distance_features.py
- classify
- react
- scale_reader.py
- fat_oil_training.py
- scanPresentation.js
- test_distance_robust.py

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 114 edges
2. `ScanParams` - 86 edges
3. `analyze()` - 79 edges
4. `react` - 75 edges
5. `react-icons` - 69 edges
6. `Fake` - 63 edges
7. `ScanSession` - 60 edges
8. `Base` - 58 edges
9. `screen_chicken()` - 52 edges
10. `apiRequest()` - 51 edges

## Surprising Connections (you probably didn't know these)
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `test_scan_summaries_are_owner_scoped()` --uses--> `ScanSummary`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_summary.py
- `run()` --indirect_call--> `c()`  [INFERRED]
  backend/scripts/check_ai_providers.py → backend/scripts/benchmark_fat_oil_architectures.py
- `install()` --indirect_call--> `b()`  [INFERRED]
  backend/tests/test_group_limit_and_recovery.py → backend/tests/test_enhanced_detection.py
- `install()` --indirect_call--> `b()`  [INFERRED]
  backend/tests/test_object_validation.py → backend/tests/test_enhanced_detection.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 3-file cycle: `frontend/src/pages/scan-history/components/ScanPhotoPreview.jsx -> frontend/src/pages/scan-history/components/ScanRow.jsx -> frontend/src/pages/scan-history/components/index.js -> frontend/src/pages/scan-history/components/ScanPhotoPreview.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenTable.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanMethodSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (162 total, 20 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.07
Nodes (24): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+16 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.09
Nodes (23): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+15 more)

### Community 3 - "pio_common.py"
Cohesion: 0.04
Nodes (51): audit_split(), cross_split_leakage(), main(), markdown(), pct(), read_image_info(), sequence_adjacency(), sha256() (+43 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.13
Nodes (15): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready() (+7 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (29): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+21 more)

### Community 6 - "routes.jsx"
Cohesion: 0.12
Nodes (34): LoadingScreen(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, AuthCard(), AuthField(), AuthLayout() (+26 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.13
Nodes (15): CircuitBreaker, classify(), Clock, Http, test_a_429_that_names_a_daily_cap_is_daily_quota_exhaustion(), test_a_429_with_a_per_minute_message_is_a_temporary_rate_limit_with_its_retry_delay(), test_a_model_level_circuit_does_not_block_the_other_models_but_a_provider_level_one_blocks_all(), test_a_non_provider_failure_never_opens_a_circuit() (+7 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.11
Nodes (24): AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production() (+16 more)

### Community 9 - "AuthController"
Cohesion: 0.12
Nodes (24): AuthController, _session_response(), _set_session_cookie(), forgot_password(), get_current_user(), google_login(), login(), logout() (+16 more)

### Community 10 - "Fake"
Cohesion: 0.16
Nodes (37): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+29 more)

### Community 11 - "test_object_validation.py"
Cohesion: 0.13
Nodes (40): box(), grid(), _install(), reply(), run(), _scene_reply(), test_a_box_reason_hint_alone_keeps_the_first_verdict_when_the_second_look_cannot_tell(), test_a_confident_local_classifier_verifies_without_any_api_call() (+32 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (41): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+33 more)

### Community 13 - "Surface"
Cohesion: 0.11
Nodes (24): buttonStyles(), sizes, variants, tones, PageHeader(), SectionHeading(), paddings, radii (+16 more)

### Community 14 - "ScanDetailModal.jsx"
Cohesion: 0.06
Nodes (34): Badge(), sizes, tones, createScanSession(), deleteScanSession(), getScanSessionById(), getScanSessionsByFarm(), formatDate() (+26 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.14
Nodes (11): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+3 more)

### Community 16 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 17 - "src/components/index.js"
Cohesion: 0.08
Nodes (35): Button(), EmptyState(), ModalShell(), TextField(), AppModal(), sizeMap, ContactSupportContent(), FeedbackModal() (+27 more)

### Community 18 - "time"
Cohesion: 0.05
Nodes (34): get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), _coerce(), load_params(), iou(), main() (+26 more)

### Community 19 - "activity_log_route.py"
Cohesion: 0.18
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 20 - "useAuth"
Cohesion: 0.11
Nodes (24): SettingsMenu(), useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero() (+16 more)

### Community 21 - "fit_weight_model.py"
Cohesion: 0.09
Nodes (24): model_problems(), main(), measure(), photos_of(), design(), distance_consistency(), fit(), grouped_cv() (+16 more)

### Community 22 - "health_engine.py"
Cohesion: 0.10
Nodes (20): get_reportable_symptoms(), Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom (+12 more)

### Community 23 - "test_dual_vision.py"
Cohesion: 0.08
Nodes (27): ask_secondary(), validate(), compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg() (+19 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.08
Nodes (6): get_measurements(), get_predictions_by_session(), predict_disease(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "benchmark_distance_consistency.py"
Cohesion: 0.04
Nodes (59): stability(), contour_mask(), _flag(), analyze(), classify(), complete(), consistency(), cross_dataset() (+51 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "test_research_dataset.py"
Cohesion: 0.15
Nodes (16): discover(), sha256_bytes(), _jpg(), _rows(), test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not(), test_discovers_all_supported_extensions_and_ignores_others(), test_exact_duplicates_and_invalid_files_are_flagged_not_dropped(), test_grouped_validation_keeps_one_chickens_photos_together() (+8 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.04
Nodes (30): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+22 more)

### Community 31 - "validate"
Cohesion: 0.16
Nodes (12): batch_prompt(), depiction_prompt(), _depiction_recheck(), merge_outcomes(), Outcome, recover_missed(), validate(), test_a_depicted_chicken_never_becomes_a_verified_candidate() (+4 more)

### Community 32 - "v2_common.py"
Cohesion: 0.05
Nodes (41): assign_benchmark_splits(), audit_rows(), cmd_audit(), cmd_finalize(), cmd_init(), cmd_propose(), count_bucket(), labels_equal_proposal() (+33 more)

### Community 33 - "load_settings"
Cohesion: 0.16
Nodes (13): _csv(), _env(), _flag(), _int(), load_settings(), Settings, test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped() (+5 more)

### Community 34 - "farm_route.py"
Cohesion: 0.13
Nodes (13): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+5 more)

### Community 35 - "ScanParams"
Cohesion: 0.04
Nodes (71): candidate_path(), _create_session(), detect(), detect_tiled(), DetectorUnavailable, filter_false_positives(), _get_model(), letterbox() (+63 more)

### Community 36 - "._effective_values"
Cohesion: 0.14
Nodes (25): ai_weight_enabled(), mark_scale_applied(), verified_scale(), chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental(), test_strict_mode_does_not_affect_measured_or_regression_weights(), test_strict_mode_reports_weight_unavailable_not_an_ai_guess() (+17 more)

### Community 37 - "evaluate_gel_models.py"
Cohesion: 0.14
Nodes (18): bucket_of(), dhash256(), draw(), DSU, failure_categories(), load_gt(), main(), make_params() (+10 more)

### Community 38 - "gemini_client.py"
Cohesion: 0.13
Nodes (12): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+4 more)

### Community 39 - "openrouter_vision.py"
Cohesion: 0.13
Nodes (17): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+9 more)

### Community 40 - "test_measurement_status.py"
Cohesion: 0.12
Nodes (23): oil_status(), _reason(), validation_reason_code(), weight_status(), one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size(), test_a_complete_assessment_has_no_reason_codes(), test_a_small_share_of_a_high_resolution_frame_is_not_too_far_when_the_bird_has_enough_pixels() (+15 more)

### Community 41 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 42 - "datetime"
Cohesion: 0.16
Nodes (13): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+5 more)

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.12
Nodes (37): classify_cloudflare_error(), make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result() (+29 more)

### Community 44 - "test_scale_reading.py"
Cohesion: 0.16
Nodes (25): interpret_scale_display(), analog(), _attach(), Chick, raw(), test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used() (+17 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "test_smartphone_benchmark.py"
Cohesion: 0.11
Nodes (23): cv_predict(), grouped_folds(), main(), metrics(), list_archive(), main(), parse_stamp(), test_arabic_indic_timestamps_are_parsed() (+15 more)

### Community 47 - "photo_storage.py"
Cohesion: 0.14
Nodes (17): main(), test_durable_storage_is_off_without_credentials(), _cloudinary(), derived_jpeg(), dimensions(), _download(), durable_enabled(), exists_locally() (+9 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "test_enhanced_scan.py"
Cohesion: 0.15
Nodes (18): DetectionService, aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other() (+10 more)

### Community 50 - "UserService"
Cohesion: 0.05
Nodes (28): User, _as_utc(), EmailNotVerifiedError, EmailVerificationError, _hash_token(), UserService, env(), make_user() (+20 more)

### Community 51 - "ScanParams"
Cohesion: 0.03
Nodes (87): _allowed_ids(), calibrate(), _failure(), _get_detector(), ScanParams, enhance(), _lenient(), merge_boxes() (+79 more)

### Community 52 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "hashlib"
Cohesion: 0.13
Nodes (20): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), load_slices(), main(), sha256_file() (+12 more)

### Community 54 - "regression_metrics"
Cohesion: 0.14
Nodes (13): _metrics(), main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), _pairs() (+5 more)

### Community 55 - "re"
Cohesion: 0.06
Nodes (35): audit(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), build(), _col() (+27 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "OpenRouterVisionError"
Cohesion: 0.22
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 58 - "math"
Cohesion: 0.07
Nodes (32): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+24 more)

### Community 59 - "screen_chicken"
Cohesion: 0.20
Nodes (22): ChickenObservation, screen_chicken(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate() (+14 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.09
Nodes (29): est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_beyond_experimental_range_is_unavailable_with_a_specific_reason(), test_boundary_selection_reports_raw_and_processed_range_status_separately(), test_density_and_formulas_live_in_one_module(), test_disabled_flag_never_falls_back_to_the_linear_model_for_out_of_range_weights() (+21 more)

### Community 63 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.06
Nodes (55): createAutoCapture(), PHASES, step(), detect(), box(), boxProblems(), evaluate(), median() (+47 more)

### Community 65 - "providers.py"
Cohesion: 0.06
Nodes (18): extract_json(), build_providers(), make(), ChatCompletionsProvider, CloudflareProvider, _daily_quota(), _data_url(), ProviderError (+10 more)

### Community 66 - "chicken_verifier.py"
Cohesion: 0.11
Nodes (12): CircuitOpen, guarded(), cv(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_the_object_validation_chain_stops_hitting_an_exhausted_gemini_model(), generate_content(), test_one_request_per_photo_cached_and_failures_not_cached() (+4 more)

### Community 67 - "Farm.jsx"
Cohesion: 0.18
Nodes (10): buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm(), useFarm() (+2 more)

### Community 68 - "io"
Cohesion: 0.07
Nodes (19): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image() (+11 more)

### Community 69 - "Provider"
Cohesion: 0.22
Nodes (7): ProviderConfig, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 70 - "pytest"
Cohesion: 0.17
Nodes (14): counting_by_actual(), counting_metrics(), over_limit_detection(), test_invalid_measurement_rejected(), test_out_of_range_measurements_rejected(), box(), image(), test_average_precision_known_value() (+6 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.10
Nodes (26): assess_verified_chicken(), ChickenContext, _eligible_for_weight(), finalize_isolated(), IndependentAssessment, retry_missing_observations(), small_frame_allowed(), chick() (+18 more)

### Community 72 - "gemini_image_counter.py"
Cohesion: 0.07
Nodes (14): mask_summary(), rejection_message(), test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible() (+6 more)

### Community 73 - "CameraDetectionOverlay.jsx"
Cohesion: 0.13
Nodes (24): ResearchAPI, Notice(), AccuracyNotice(), CameraDetectionOverlay(), ResearchApproval(), scaleText(), statusOf(), ResultsView() (+16 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "test_provider_failure_kind.py"
Cohesion: 0.16
Nodes (11): failure_kind(), ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage() (+3 more)

### Community 76 - "ScanBudget"
Cohesion: 0.14
Nodes (7): Orchestrator, ScanBudget, TaskResult, default_live_estimator(), run(), _validate(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 77 - "CameraCaptureModal.jsx"
Cohesion: 0.06
Nodes (50): sizes, validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS (+42 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.16
Nodes (24): enrich_detections(), assess(), chicken(), det(), _dv_orch(), seg(), test_ai_estimate_is_designated_by_its_support(), test_contour_mask_covers_the_polygon() (+16 more)

### Community 79 - "benchmark_assessment_coverage.py"
Cohesion: 0.14
Nodes (9): estimate_requests(), install_simulation(), load_done(), main(), plan(), provider_counters(), providers_exhausted(), run_photo() (+1 more)

### Community 80 - "benchmark_fat_oil_architectures.py"
Cohesion: 0.18
Nodes (10): architectures(), c(), c3(), chicken6_attribution(), evaluate(), _logit_fit(), _logit_predict(), loo() (+2 more)

### Community 81 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 82 - "journal_entry_route.py"
Cohesion: 0.16
Nodes (14): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+6 more)

### Community 83 - "BottomNav.jsx"
Cohesion: 0.14
Nodes (14): App(), AppLayout(), readCollapsed(), BottomNav(), ProfileMenu(), QuickScanModal(), BrandMark(), Sidebar() (+6 more)

### Community 84 - "cv2"
Cohesion: 0.08
Nodes (36): blank_display(), crop_display(), display_region(), find_lcd_fields(), audit(), dhash(), hamming(), read_labels() (+28 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "test_recognition.py"
Cohesion: 0.24
Nodes (11): _jpeg(), test_agreement_does_not_call_the_vision_model(), test_ai_confirms_a_chicken_the_detector_cannot_box_as_a_whole_photo_region(), test_ai_saying_no_removes_confident_boxes_and_rejects(), test_framing_distinguishes_small_from_large_without_inventing_a_distance(), test_live_frames_never_run_recognition_or_ask_the_vision_model(), test_recognition_does_not_depend_on_the_marker_or_weight_model(), test_several_chickens_without_boxes_is_unconfirmed_not_a_guess() (+3 more)

### Community 87 - "weight_evidence.py"
Cohesion: 0.18
Nodes (5): depth_note(), hints(), mask_data(), _quality_reason(), weight_basis()

### Community 88 - "database.py"
Cohesion: 0.09
Nodes (14): _detect_ssl_mode(), _ensure_database_exists(), get_db(), get_current_user_id(), optional_user_id(), get_chicken_crop_file(), get_scan_photo_file(), list_scan_photos() (+6 more)

### Community 89 - "local_verdict"
Cohesion: 0.21
Nodes (12): recognise(), Evidence, local_verdict(), LocalVerdict, settle(), ev(), test_a_confident_box_the_classifier_disagrees_with_is_not_trusted_alone(), test_an_ai_outage_never_makes_recognition_worse_than_the_detector_alone() (+4 more)

### Community 90 - "test_output_adapter.py"
Cohesion: 0.17
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.25
Nodes (10): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), seg(), test_centimetres_only_with_calibration(), test_ellipsoid_formula_and_invalid_inputs(), test_fusion_needs_session_calibration_and_consistent_lengths() (+2 more)

### Community 95 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 96 - "health_engine.py"
Cohesion: 0.10
Nodes (14): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), summarize_screening(), _unavailable() (+6 more)

### Community 97 - "test_v2_notebook.py"
Cohesion: 0.24
Nodes (4): test_config_yaml_matches_notebook_config(), test_every_code_cell_parses(), test_notebook_never_reads_the_test_split_and_never_starts_unprompted(), test_selection_rule_is_present_and_frozen()

### Community 99 - "gate.py"
Cohesion: 0.19
Nodes (7): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), _rescore()

### Community 100 - "resilience.py"
Cohesion: 0.20
Nodes (4): _env_float(), Failure, SingleFlight, test_identical_concurrent_questions_are_asked_once()

### Community 101 - "object_validation.py"
Cohesion: 0.09
Nodes (21): assign_ids(), CandidateDecision, CandidateVerdict, crop_prompt(), _decision_from(), new_boxes(), parse_response(), ParsedVerification (+13 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "ai_prediction_route.py"
Cohesion: 0.20
Nodes (8): AIPredictionController, _parse_reported(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema, MeasurementResponseSchema, MeasurementSchema

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "test_benchmark_coverage_script.py"
Cohesion: 0.21
Nodes (6): Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out(), test_rate_limit_alone_does_not_count_as_exhausted()

### Community 111 - "roboflow_client.py"
Cohesion: 0.27
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 112 - "check_ai_providers.py"
Cohesion: 0.13
Nodes (16): call(), classify(), error_message(), evaluate_vision(), fmt(), _gemini_call(), _gemini_text(), _openai_chat() (+8 more)

### Community 113 - "apiRequest"
Cohesion: 0.11
Nodes (27): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+19 more)

### Community 116 - "match"
Cohesion: 0.28
Nodes (4): average_precision(), detection_metrics(), iou_matrix(), match()

### Community 117 - "main.py"
Cohesion: 0.11
Nodes (10): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), _maybe_warm_detector(), warm(), PublicStaticFiles (+2 more)

### Community 118 - "report_fat_oil_validation.py"
Cohesion: 0.39
Nodes (7): fitted_rows(), main(), metrics(), show(), summarise(), table(), targets()

### Community 119 - "json"
Cohesion: 0.04
Nodes (50): main(), main(), main(), run(), dual_vision_report(), main(), notebook_labels(), summary() (+42 more)

### Community 120 - "test_automatic_pipeline.py"
Cohesion: 0.31
Nodes (6): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), env()

### Community 121 - "fixture"
Cohesion: 0.22
Nodes (6): reset_cache(), _fresh_circuit_breaker(), _production_default_for_experimental_extrapolation(), _default_env(), data(), _env()

### Community 122 - "trace_group_assessment.py"
Cohesion: 0.32
Nodes (4): _resolve_ssl_ca_path(), bench_pipe(), main(), trace_one()

### Community 124 - "ndarray"
Cohesion: 0.32
Nodes (5): annotate(), context_crop(), _crop_score(), _jpeg(), test_annotated_image_marks_judged_and_context_boxes()

### Community 125 - "local_screen"
Cohesion: 0.40
Nodes (4): local_screen(), _valid_box(), test_malformed_and_duplicate_boxes_are_dropped_but_overlapping_chickens_are_kept(), test_two_heavily_overlapping_real_chickens_are_not_merged()

### Community 130 - "health_observation.py"
Cohesion: 0.11
Nodes (18): get_orchestrator(), ai_status(), observe_once(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom() (+10 more)

### Community 133 - "plainLanguage.js"
Cohesion: 0.09
Nodes (20): apiBlob(), ProtectedImage(), cache, useProtectedImage(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL (+12 more)

### Community 141 - "get"
Cohesion: 0.09
Nodes (23): approved_research_csv(), export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), review_research_sample(), review_scan_samples() (+15 more)

### Community 142 - "ChickenObservation"
Cohesion: 0.12
Nodes (8): ImageQuality, Observation, ScaleReading, SceneContext, _capacity_value(), _interpret_analog_dial(), _number(), scene_report()

### Community 143 - "scene"
Cohesion: 0.25
Nodes (6): db(), local_scores(), scene(), install(), test_live_frames_are_untouched_boxes_stay_provisional(), test_validation_can_be_switched_off_for_rollback()

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.12
Nodes (27): interpret_scale_reading(), raw_obs(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed() (+19 more)

### Community 165 - "sqlalchemy"
Cohesion: 0.05
Nodes (48): Base, run_migrations_offline(), AIPrediction, ChickenImage, ImageType, DetectedChicken, Farm, ScanPhoto (+40 more)

### Community 170 - "AiScan.jsx"
Cohesion: 0.09
Nodes (36): Segmented(), SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), EnhancedScanFlow() (+28 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (31): _fit_allometric(), main(), _write(), estimate_oil(), chicken(), data(), _fresh_engine(), _models() (+23 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.13
Nodes (31): combine(), resolve(), _count_check(), box(), orch_with(), run(), scores(), test_a_checker_that_raises_leaves_the_count_uncertain() (+23 more)

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.09
Nodes (37): _area(), overlap(), verify_group_count(), _long_side(), recover(), signals(), uncovered_weak(), box() (+29 more)

### Community 183 - "EmailService"
Cohesion: 0.08
Nodes (11): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), FeedbackController, submit_feedback(), FeedbackSchema, build() (+3 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.08
Nodes (53): ResearchSample, ResearchSampleEvent, _ai_estimate(), _apply(), approved_rows(), _basis(), dataset_version(), DecisionError (+45 more)

### Community 192 - "cv2"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

### Community 193 - ".predict"
Cohesion: 0.19
Nodes (24): test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan() (+16 more)

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.06
Nodes (37): allometric_problems(), artifact_problems(), consistency_problems(), enabled(), _estimate(), estimate_fat_oil(), experimental_range(), extrapolation_enabled() (+29 more)

### Community 206 - "test_research_scripts.py"
Cohesion: 0.06
Nodes (51): assert_prompt_leak_free(), build_prompt(), main(), _mean(), recorded_ai_baseline(), render_markdown(), run_live(), run_offline() (+43 more)

### Community 207 - "load_model"
Cohesion: 0.13
Nodes (16): last_problems(), load_model(), predict_weight(), _unavailable(), model_diagnostics(), estimate_weight(), test_no_top_view_candidate_is_registered_as_the_active_weight_model(), test_model_diagnostics_report_the_missing_weight_model_without_secrets() (+8 more)

### Community 208 - "extract_roi"
Cohesion: 0.13
Nodes (16): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+8 more)

### Community 213 - "distance_features.py"
Cohesion: 0.16
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling(), test_relative_depth_is_never_metric() (+1 more)

### Community 218 - "classify"
Cohesion: 0.22
Nodes (5): approved_models(), compatible_models(), _out(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 219 - "react"
Cohesion: 0.10
Nodes (20): NotificationAPI, MiniAvatar(), NotificationsMenu(), timeAgo(), PoultryScanLoader(), SEVERITY_STYLES, useNotifications(), ProfileAPI (+12 more)

### Community 221 - "scale_reader.py"
Cohesion: 0.15
Nodes (10): test_parse_handles_fences_and_garbage(), ask_objects(), ask(), client_ip(), enforce(), RateLimiter, parse(), read_scale() (+2 more)

### Community 227 - "fat_oil_training.py"
Cohesion: 0.08
Nodes (20): individual_yield_pct(), oil_mass_from_yield(), oil_volume_ml(), truncate_weight_kg(), build_allometric_artifact(), build_artifact(), fit_allometric(), fit_interp() (+12 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.11
Nodes (39): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb(), OilText() (+31 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.14
Nodes (10): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_angle_geometry_and_unknown_state(), test_approved_angle_model_and_experimental_flag_ordering(), test_benchmark_loco_never_trains_on_the_held_out_chicken(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_provenance_matches_the_authoritative_selector() (+2 more)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `test_farm_scenes.py`, `._effective_values`, `sqlalchemy`, `gemini_client.py`, `test_measurement_status.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `test_enhanced_scan.py`, `ScanParams`, `OpenRouterVisionError`, `test_fat_oil_allometric.py`, `.predict`, `io`, `test_pipeline_integration.py`, `weight_evidence.py`, `database.py`, `test_distance_robust.py`, `ai_prediction_route.py`, `count_chickens`, `test_automatic_pipeline.py`, `trace_group_assessment.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Are the 60 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 60 INFERRED edges - model-reasoned connections that need verification._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07400555041628122 - nodes in this community are weakly interconnected._
- **Why does `ScanSession` connect `sqlalchemy` to `ScanSessionController`, `.predict`, `ScanSummaryController`, `io`, `Provider`, `gemini_client.py`, `test_object_validation.py`, `get`, `chicken_image_route.py`, `benchmark_assessment_coverage.py`, `test_enhanced_scan.py`, `journal_entry_route.py`, `ScanParams`, `scene`, `test_automatic_pipeline.py`, `trace_group_assessment.py`, `test_research_collection.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `local_verdict()` connect `local_verdict` to `ScanParams`, `test_recognition.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.09437386569872959 - nodes in this community are weakly interconnected._