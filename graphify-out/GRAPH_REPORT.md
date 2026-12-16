# Graph Report - Poultry Scanner  (2026-12-16)

## Corpus Check
- 696 files · ~3,187,187 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: (none) 12, .csv 7, .onnx 3)

## Summary
- 6019 nodes · 17033 edges · 196 communities (173 shown, 23 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 689 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d913e568`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- secondary_vision.py
- scan_session_service.py
- ScanSummaryController
- pio_common.py
- decide_market_readiness
- test_segmentation.py
- routes.jsx
- test_resilience.py
- test_abstract_email_service.py
- AuthController
- Fake
- numpy
- frontend/package.json
- test_scan_validation_integration.py
- ScanPhotoPreview.jsx
- chicken_image_route.py
- AIPredictionService
- react
- test_research_scripts.py
- test_final_integration.py
- useAuth
- criteria
- agents.py
- test_secondary_vision.py
- ._effective_values
- args.yaml
- src/components/index.js
- project.yml
- analyze
- training_config.yaml
- typing
- test_distance_robust.py
- pytest
- gel_v2/training_config.yaml
- get_orchestrator
- _get_model
- research_data.py
- detect
- test_upload_limits.py
- openrouter_vision.py
- pio_v1_artifacts_from_git_HEAD/args.yaml
- psgcApi.js
- datetime
- test_ai_orchestrator.py
- test_scale_reading.py
- pio_v2/training_config.yaml
- agents.py
- verificationMachine.js
- prepare-live-assets.mjs
- evaluate_gel_models.py
- UserService
- validate_detections
- UserController
- hashlib
- photo_storage.py
- .oxlintrc.json
- farm_route.py
- imagePrep.js
- screen_chicken
- vercel.json
- object_validation.py
- Surface
- useLocalDetection.js
- providers.py
- test_assessment_completeness.py
- distance_features.py
- io
- test_scan_cv.py
- evaluate_unseen_fat_oil.py
- test_individual_assessment.py
- scan_validation_service.py
- ResultsView.jsx
- NeuronLedger
- fat_oil_training.py
- FastAPI
- orchestrator.py
- test_pipeline_integration.py
- validation.py
- test_framing_feedback.py
- test_enhanced_scan.py
- journal_entry_route.py
- ScanParams
- parse_response
- guards
- argparse
- evaluate_gel_v2.py
- activity_log_route.py
- test_recognition.py
- depth.py
- analyze_gel_v2.py
- test_geometry.py
- landmarks.py
- health_engine.py
- estimate_fat_oil
- test_gel_v2_tools.py
- chicken_verifier.py
- useLiveValidation.js
- loo_evaluate
- export
- answer
- smoke
- test_performance.py
- pilot
- test_fat_oil_allometric.py
- inits
- accuracy.py
- CameraCaptureModal.jsx
- test_adaptive_visibility.py
- apiRequest
- fit_weight_model.py
- hashlib
- Farm.jsx
- _fake_world
- assessment_completeness.py
- gate.py
- prepare_gel_v2_dataset.py
- fixture
- post
- test_automatic_pipeline.py
- test_object_validation_tools.py
- test_oil_estimator.py
- test_weak_verification.py
- secondary_recovery.py
- health_observation.py
- benchmark_fat_oil_architectures.py
- frameQuality.js
- test_smartphone_benchmark.py
- UnionFind
- gel_v2/selection_rule.yaml
- evaluate_kaggle_weight.py
- benchmark_distance_consistency.py
- test_email_verification_session.py
- evaluate_object_validation.py
- json
- perspective_evidence.py
- checkpoint_selection
- guards_on_gel_heldout_test
- ref_node_assert
- check_ai_providers.py
- test_benchmark_coverage_script.py
- predict_disease
- smoke
- original
- export
- chicken_verifier.py
- pio_v1
- full_training_acceptance_on_val_selection
- resources
- postprocessing_freeze
- pilot
- torch_reference_detector.py
- e2e_scan.py
- decision
- test_farm_scenes.py
- eval_fixed
- ai_prediction_service.py
- inits
- count_chickens
- test_group_assessment_readiness.py
- budget
- AiScan.jsx
- pilot
- report_fat_oil_validation.py
- test_object_validation.py
- test_fat_oil_engine.py
- test_verified_count.py
- fat_oil_engine.py
- test_single_mode_counting.py
- db
- test_group_limit_and_recovery.py
- query
- EmailService
- ChickenObservation
- fat_oil_science.py
- detection_schema.py
- build_components
- test_research_collection.py
- types
- weight_model.py
- scanPresentation.js

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 122 edges
2. `ScanParams` - 109 edges
3. `analyze()` - 96 edges
4. `react` - 74 edges
5. `react-icons` - 68 edges
6. `ScanSession` - 64 edges
7. `Fake` - 63 edges
8. `Base` - 60 edges
9. `load_params()` - 59 edges
10. `screen_chicken()` - 52 edges

## Surprising Connections (you probably didn't know these)
- `test_chicken_images_are_owner_scoped()` --uses--> `ChickenImage`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/chicken_image.py
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `test_scan_summaries_are_owner_scoped()` --uses--> `ScanSummary`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_summary.py
- `test_invalid_and_expired_links_are_rejected_with_distinct_codes()` --uses--> `User`  [INFERRED]
  backend/tests/test_email_verification_session.py → backend/models/user.py
- `test_session_failure_keeps_the_account_verified()` --uses--> `User`  [INFERRED]
  backend/tests/test_email_verification_session.py → backend/models/user.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (196 total, 23 thin omitted)

### Community 0 - "secondary_vision.py"
Cohesion: 0.07
Nodes (21): build_prompt(), DailyBudget, default_format(), encode_scene(), _env(), _flag(), _json_object(), load_config() (+13 more)

### Community 1 - "scan_session_service.py"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.10
Nodes (22): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+14 more)

### Community 3 - "pio_common.py"
Cohesion: 0.04
Nodes (67): audit(), dhash(), hamming(), main(), read_labels(), audit_split(), cross_split_leakage(), main() (+59 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.13
Nodes (15): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready() (+7 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (30): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+22 more)

### Community 6 - "routes.jsx"
Cohesion: 0.11
Nodes (42): ContactSupportContent(), FeedbackModal(), Footer(), InfoModal(), LoadingScreen(), PrivacyPolicyContent(), TermsOfServiceContent(), useAuth() (+34 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.10
Nodes (20): CircuitBreaker, classify(), _env_float(), Failure, guarded(), Clock, Http, test_a_429_that_names_a_daily_cap_is_daily_quota_exhaustion() (+12 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.11
Nodes (24): AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production() (+16 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (25): AuthController, _session_response(), _set_session_cookie(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login(), login() (+17 more)

### Community 10 - "Fake"
Cohesion: 0.17
Nodes (37): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+29 more)

### Community 11 - "numpy"
Cohesion: 0.05
Nodes (44): blank_display(), crop_display(), display_region(), find_lcd_fields(), main(), main(), metrics(), count_inside() (+36 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (41): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+33 more)

### Community 13 - "test_scan_validation_integration.py"
Cohesion: 0.20
Nodes (25): _run(), test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation() (+17 more)

### Community 14 - "ScanPhotoPreview.jsx"
Cohesion: 0.06
Nodes (36): Badge(), sizes, tones, ProtectedImage(), useProtectedImage(), detectionToNorm(), createScanSession(), deleteScanSession() (+28 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.12
Nodes (16): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+8 more)

### Community 16 - "AIPredictionService"
Cohesion: 0.09
Nodes (6): get_measurements(), trace_one(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_multi_angle_persistence_history_and_duplicate_submission()

### Community 17 - "react"
Cohesion: 0.08
Nodes (24): NotificationAPI, AppLayout(), readCollapsed(), BottomNav(), MiniAvatar(), NotificationsMenu(), timeAgo(), ProfileMenu() (+16 more)

### Community 18 - "test_research_scripts.py"
Cohesion: 0.06
Nodes (48): assert_prompt_leak_free(), build_prompt(), default_live_estimator(), run(), dual_vision_report(), main(), _mean(), _metrics() (+40 more)

### Community 19 - "test_final_integration.py"
Cohesion: 0.15
Nodes (19): edge_det(), test_a_bird_touching_the_edge_is_assessed_like_the_others_and_all_three_identities_are_kept(), test_a_missing_individual_response_never_borrows_another_chickens_weight(), test_different_raw_weights_share_one_regression_input_but_stay_distinct_internally(), test_legitimately_identical_raw_weights_are_not_flagged_as_truncation(), test_no_default_weight_exists_a_chicken_without_a_provider_weight_gets_none_and_keeps_its_identity(), test_regression_effect_of_truncation_is_reported_not_changed(), test_result_objects_are_independent_no_shared_mutable_state() (+11 more)

### Community 20 - "useAuth"
Cohesion: 0.12
Nodes (22): SettingsMenu(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+14 more)

### Community 21 - "criteria"
Cohesion: 0.05
Nodes (39): baseline, chicken_category_exact_count_agreement_max_drop_points, non_chicken_category_images_with_added_detections_max, criteria, C10_downstream_contract, C1_missed_birds_1to6_images_relative_reduction_min, C2_exact_count_1to6_min_gain_points, C3_precision_max_drop (+31 more)

### Community 22 - "agents.py"
Cohesion: 0.10
Nodes (20): get_reportable_symptoms(), Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom (+12 more)

### Community 23 - "test_secondary_vision.py"
Cohesion: 0.13
Nodes (30): accepted_outcome(), box(), localizer_returning(), px(), recover(), stub_classifier(), test_a_localizer_that_raises_never_breaks_the_scan(), boom() (+22 more)

### Community 24 - "._effective_values"
Cohesion: 0.14
Nodes (24): ai_weight_enabled(), parse_record(), signals_from(), mark_scale_applied(), verified_scale(), test_oil_survives_when_health_is_unavailable(), test_confirmed_scale_weight_wins_and_the_original_estimate_is_preserved(), chicken() (+16 more)

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "src/components/index.js"
Cohesion: 0.05
Nodes (41): FeedbackAPI, Button(), buttonStyles(), sizes, variants, EmptyState(), ModalShell(), sizes (+33 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "analyze"
Cohesion: 0.03
Nodes (64): _coerce(), load_params(), contour_mask(), analyze(), drop_weak_when_confident(), group_limit(), whole_photo_detection(), decode_image() (+56 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.03
Nodes (22): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+14 more)

### Community 31 - "test_distance_robust.py"
Cohesion: 0.06
Nodes (34): assert_independent(), _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi() (+26 more)

### Community 32 - "pytest"
Cohesion: 0.05
Nodes (42): assign_benchmark_splits(), audit_rows(), cmd_audit(), cmd_finalize(), cmd_init(), cmd_propose(), count_bucket(), labels_equal_proposal() (+34 more)

### Community 33 - "gel_v2/training_config.yaml"
Cohesion: 0.05
Nodes (37): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+29 more)

### Community 34 - "get_orchestrator"
Cohesion: 0.12
Nodes (16): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, run_dual_vision() (+8 more)

### Community 35 - "_get_model"
Cohesion: 0.05
Nodes (65): candidate_path(), _create_session(), detect(), _get_model(), model_info(), requested_mode(), reset(), _select() (+57 more)

### Community 36 - "research_data.py"
Cohesion: 0.10
Nodes (21): export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), review_research_sample(), review_scan_samples(), SampleReview (+13 more)

### Community 37 - "detect"
Cohesion: 0.06
Nodes (32): detect_tiled(), DetectorUnavailable, enhance(), filter_false_positives(), letterbox(), postprocess(), preprocess(), _typical_long_side() (+24 more)

### Community 38 - "test_upload_limits.py"
Cohesion: 0.07
Nodes (20): _TooLarge, UploadSizeLimit, counting_receive(), make_app(), png_header_claiming(), test_a_large_jpeg_is_decoded_at_reduced_scale_and_comes_out_bounded(), test_a_request_within_the_limit_passes_and_other_paths_are_not_limited(), test_a_streamed_body_without_content_length_is_cut_off_at_the_limit() (+12 more)

### Community 39 - "openrouter_vision.py"
Cohesion: 0.06
Nodes (32): test_named_disease_requires_confirmed_visible_signs(), test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml() (+24 more)

### Community 40 - "pio_v1_artifacts_from_git_HEAD/args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 41 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 42 - "datetime"
Cohesion: 0.17
Nodes (13): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+5 more)

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.12
Nodes (37): classify_cloudflare_error(), make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result() (+29 more)

### Community 44 - "test_scale_reading.py"
Cohesion: 0.17
Nodes (24): interpret_scale_display(), analog(), _attach(), Chick, raw(), test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used() (+16 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 47 - "verificationMachine.js"
Cohesion: 0.20
Nodes (16): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, READY_AFTER (+8 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "evaluate_gel_models.py"
Cohesion: 0.14
Nodes (18): bucket_of(), dhash256(), draw(), DSU, failure_categories(), load_gt(), main(), make_params() (+10 more)

### Community 50 - "UserService"
Cohesion: 0.07
Nodes (23): User, _as_utc(), _hash_token(), UserService, env(), make_user(), test_a_new_link_replaces_the_old_one(), test_simultaneous_verification_has_exactly_one_winner() (+15 more)

### Community 51 - "validate_detections"
Cohesion: 0.25
Nodes (14): flock_region(), validate_detections(), box(), grid(), test_a_bird_filling_the_frame_is_still_too_close_in_groups(), test_a_genuinely_tiny_or_distant_bird_in_a_group_is_still_too_far(), test_below_the_count_only_floor_a_bird_is_counted_but_never_assessed(), test_flock_region_covers_every_chicken_stays_in_the_image_and_is_context_only() (+6 more)

### Community 52 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "hashlib"
Cohesion: 0.07
Nodes (29): estimate_requests(), load_done(), main(), plan(), provider_counters(), providers_exhausted(), run_photo(), summarise() (+21 more)

### Community 54 - "photo_storage.py"
Cohesion: 0.14
Nodes (17): main(), test_durable_storage_is_off_without_credentials(), _cloudinary(), derived_jpeg(), dimensions(), _download(), durable_enabled(), exists_locally() (+9 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "farm_route.py"
Cohesion: 0.13
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 58 - "imagePrep.js"
Cohesion: 0.12
Nodes (26): abortError(), decode(), encode(), makeCanvas(), optimize(), ascii(), buildAttempts(), chooseAttempt() (+18 more)

### Community 59 - "screen_chicken"
Cohesion: 0.13
Nodes (30): ChickenObservation, install_mock_providers(), observe(), screen_chicken(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), good_item() (+22 more)

### Community 61 - "object_validation.py"
Cohesion: 0.09
Nodes (20): annotate(), assign_ids(), batch_prompt(), CandidateDecision, CandidateVerdict, context_crop(), crop_prompt(), _decision_from() (+12 more)

### Community 63 - "Surface"
Cohesion: 0.11
Nodes (25): ResearchAPI, PageHeader(), SectionHeading(), paddings, radii, Surface(), tones, ResearchApproval() (+17 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.08
Nodes (45): detect(), box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), cfg (+37 more)

### Community 65 - "providers.py"
Cohesion: 0.06
Nodes (19): ProviderConfig, extract_json(), build_providers(), make(), ChatCompletionsProvider, CloudflareProvider, _daily_quota(), _data_url() (+11 more)

### Community 66 - "test_assessment_completeness.py"
Cohesion: 0.11
Nodes (24): ch(), chicken(), full(), _no_network(), _scan(), seg(), test_a_complete_chicken_is_complete_and_has_no_action(), test_a_fully_complete_scan_is_reported_complete() (+16 more)

### Community 67 - "distance_features.py"
Cohesion: 0.15
Nodes (10): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), stability(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling() (+2 more)

### Community 68 - "io"
Cohesion: 0.08
Nodes (17): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected() (+9 more)

### Community 69 - "test_scan_cv.py"
Cohesion: 0.14
Nodes (25): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_blur_and_darkness_detected(), test_box_extending_past_frame_is_partial() (+17 more)

### Community 70 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.10
Nodes (26): assess_verified_chicken(), ChickenContext, _eligible_for_weight(), finalize_isolated(), IndependentAssessment, retry_missing_observations(), small_frame_allowed(), chick() (+18 more)

### Community 72 - "scan_validation_service.py"
Cohesion: 0.06
Nodes (21): mask_summary(), _count_check(), normalise_mode(), _object_check(), rejection_message(), secondary_localizer(), validate_image(), _vision_check() (+13 more)

### Community 73 - "ResultsView.jsx"
Cohesion: 0.11
Nodes (19): Segmented(), CameraDetectionOverlay(), ResultsView(), METHODS, ScanMethodSelector(), ScanModeSelector(), ScanValidationSummary(), boxToRect() (+11 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.17
Nodes (6): NeuronLedger, _utcnow(), Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "fat_oil_training.py"
Cohesion: 0.11
Nodes (18): individual_yield_pct(), oil_volume_ml(), build_allometric_artifact(), build_artifact(), fit_allometric(), fit_interp(), fit_ols(), fit_origin() (+10 more)

### Community 76 - "FastAPI"
Cohesion: 0.05
Nodes (27): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status() (+19 more)

### Community 77 - "orchestrator.py"
Cohesion: 0.08
Nodes (24): _csv(), _env(), _flag(), _int(), load_settings(), Settings, get_orchestrator(), Orchestrator (+16 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.10
Nodes (29): enrich_detections(), assess(), depth_note(), hints(), mask_data(), _quality_reason(), weight_basis(), chicken() (+21 more)

### Community 79 - "validation.py"
Cohesion: 0.09
Nodes (21): tile_grid(), _area(), _clip(), display_box(), _edges(), _framing_status(), _inter(), visibility_assessment() (+13 more)

### Community 80 - "test_framing_feedback.py"
Cohesion: 0.19
Nodes (19): guidance(), block(), _upload_text(), test_tiny_birds_are_count_only_and_not_health_eligible(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders() (+11 more)

### Community 81 - "test_enhanced_scan.py"
Cohesion: 0.15
Nodes (18): DetectionService, aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other() (+10 more)

### Community 82 - "journal_entry_route.py"
Cohesion: 0.17
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 83 - "ScanParams"
Cohesion: 0.08
Nodes (22): _allowed_ids(), calibrate(), _failure(), _get_detector(), ScanParams, _area(), overlap(), _lenient() (+14 more)

### Community 84 - "parse_response"
Cohesion: 0.20
Nodes (11): parse_response(), ParsedVerification, _trusted(), test_a_chicken_verdict_whose_own_reason_names_a_depiction_is_rejected(), test_a_self_contradicting_chicken_verdict_is_uncertain_not_verified(), test_conflicting_duplicate_answers_are_uncertain_not_last_wins(), test_malformed_answers_are_unusable(), test_real_chickens_that_merely_have_objects_nearby_are_not_penalised() (+3 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "argparse"
Cohesion: 0.05
Nodes (37): build(), main(), notebook_labels(), summary(), collect(), finalize_rows(), main(), sha256_file() (+29 more)

### Community 87 - "evaluate_gel_v2.py"
Cohesion: 0.14
Nodes (20): arr(), base_boxes(), boot_diff(), build_rows(), cluster_id(), complementarity(), diag_guard(), evaluate() (+12 more)

### Community 88 - "activity_log_route.py"
Cohesion: 0.18
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 89 - "test_recognition.py"
Cohesion: 0.09
Nodes (29): object_recognition(), recognise(), Evidence, local_verdict(), LocalVerdict, settle(), cv(), ev() (+21 more)

### Community 90 - "depth.py"
Cohesion: 0.14
Nodes (16): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+8 more)

### Community 91 - "analyze_gel_v2.py"
Cohesion: 0.22
Nodes (13): agg(), bucket(), by_group(), cluster_bootstrap(), complementarity(), disjoint_test_files(), load(), main() (+5 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.23
Nodes (11): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), _valid_box(), seg(), test_centimetres_only_with_calibration(), test_ellipsoid_formula_and_invalid_inputs() (+3 more)

### Community 95 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 96 - "health_engine.py"
Cohesion: 0.10
Nodes (14): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), summarize_screening(), _unavailable() (+6 more)

### Community 97 - "estimate_fat_oil"
Cohesion: 0.10
Nodes (21): estimate_fat_oil(), load_models(), _predict(), _read(), test_display_truncation_never_feeds_the_regression_a_rounded_up_weight(), test_the_discontinuity_at_the_range_boundary_is_reported_not_smoothed(), test_the_documented_coefficients_are_the_ones_in_the_repository(), test_the_reported_1_5_kg_and_1_4_kg_missing_fat_oil_is_the_range_gate_and_rollback_restores_it() (+13 more)

### Community 98 - "test_gel_v2_tools.py"
Cohesion: 0.21
Nodes (12): cfg(), dumps(), FakeBoxes, FakeModel, metrics(), test_better_model_without_smartphone_evidence_is_limited_domain_not_approved(), test_count_eval_counts_tp_fp_missed(), test_failed_validation_acceptance_rejects_even_when_every_test_guard_holds() (+4 more)

### Community 99 - "chicken_verifier.py"
Cohesion: 0.15
Nodes (11): failure_kind(), ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage() (+3 more)

### Community 100 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 101 - "loo_evaluate"
Cohesion: 0.14
Nodes (17): price_consistency(), assert_no_leakage(), loo_evaluate(), test_feature_names_cannot_carry_the_target_or_scale_evidence(), test_leave_one_chicken_out_never_sees_the_held_out_label(), test_repeated_frames_of_one_group_are_all_held_out_together(), _rows(), test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not() (+9 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "answer"
Cohesion: 0.17
Nodes (20): answer(), cand(), cfg(), ok_send(), send(), test_circuit_breaker_stops_repeating_a_failing_model(), send(), test_code_fences_and_extra_keys_are_tolerated_and_prose_numbers_are_never_scraped() (+12 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "test_performance.py"
Cohesion: 0.15
Nodes (5): map_bounded(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest()

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "test_fat_oil_allometric.py"
Cohesion: 0.07
Nodes (36): allometric_problems(), test_a_weight_outside_every_supported_range_is_withheld_with_a_specific_reason_never_invented(), test_every_supported_weight_gets_fat_oil_volume_and_a_valid_yield(), est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_artifacts_separate_observed_and_experimental_ranges_and_are_not_approved() (+28 more)

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "accuracy.py"
Cohesion: 0.16
Nodes (10): main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), scanner_accuracy_score(), test_percentage_error_helper_and_oil_yield_are_separate_quantities() (+2 more)

### Community 111 - "CameraCaptureModal.jsx"
Cohesion: 0.15
Nodes (18): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE (+10 more)

### Community 112 - "test_adaptive_visibility.py"
Cohesion: 0.26
Nodes (16): box(), run(), test_a_bird_in_a_corner_touches_two_borders_and_is_insufficient(), test_a_bird_just_outside_the_edge_margin_is_not_edge_contact(), test_a_bird_touching_one_edge_proceeds_to_approximate_assessment(), test_a_confident_threshold_is_unchanged_a_weak_edge_box_is_still_low_confidence(), test_a_fully_visible_chicken_is_level_full_and_geometry_eligible(), test_a_genuinely_tiny_bird_is_count_only_whatever_its_position() (+8 more)

### Community 113 - "apiRequest"
Cohesion: 0.09
Nodes (36): apiBlob(), apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+28 more)

### Community 114 - "fit_weight_model.py"
Cohesion: 0.20
Nodes (12): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+4 more)

### Community 115 - "hashlib"
Cohesion: 0.08
Nodes (26): _resolve_ssl_ca_path(), main(), secondary_read(), default_raw(), main(), fetch_api(), main(), write_atomic() (+18 more)

### Community 116 - "Farm.jsx"
Cohesion: 0.11
Nodes (16): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+8 more)

### Community 117 - "_fake_world"
Cohesion: 0.28
Nodes (6): _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 118 - "assessment_completeness.py"
Cohesion: 0.18
Nodes (12): assess_chicken(), _codes(), has_fat(), has_health(), has_oil(), has_weight(), _num(), _pct() (+4 more)

### Community 119 - "gate.py"
Cohesion: 0.18
Nodes (8): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), _crop_score(), _rescore()

### Community 120 - "prepare_gel_v2_dataset.py"
Cohesion: 0.13
Nodes (16): convert(), add_row(), contact_sheet(), copy_gel_original(), gel_crops(), group_gel(), hard_negatives(), index_gel() (+8 more)

### Community 121 - "fixture"
Cohesion: 0.11
Nodes (17): chicken(), groups(), main(), run(), reset_cache(), _deterministic_extrapolation_setting(), _fresh_circuit_breaker(), _env() (+9 more)

### Community 122 - "post"
Cohesion: 0.33
Nodes (9): jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s(), test_unexpected_errors_become_a_generic_503_without_internals() (+1 more)

### Community 123 - "test_automatic_pipeline.py"
Cohesion: 0.27
Nodes (7): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), test_marker_scale_is_recovered(), env()

### Community 124 - "test_object_validation_tools.py"
Cohesion: 0.16
Nodes (9): find_candidates(), is_candidate(), review_signals(), db(), test_history_review_lists_candidates_and_changes_nothing(), test_only_human_labelled_rows_are_finalised_never_suggestions(), test_split_is_a_function_of_the_photo_so_crops_never_straddle_dev_and_test(), test_test_split_is_roughly_the_reserved_share() (+1 more)

### Community 125 - "test_oil_estimator.py"
Cohesion: 0.08
Nodes (28): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+20 more)

### Community 127 - "test_weak_verification.py"
Cohesion: 0.19
Nodes (24): BatchPredictionResponseSchema, ChickenPredictionSchema, b(), decision(), outcome_with(), photo(), run(), score_by_x() (+16 more)

### Community 129 - "secondary_recovery.py"
Cohesion: 0.22
Nodes (6): _area(), is_duplicate(), recover(), refine_by_mask(), region_for(), targeted_detection()

### Community 130 - "health_observation.py"
Cohesion: 0.10
Nodes (18): CircuitOpen, observe_once(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom(), build_prompt() (+10 more)

### Community 131 - "benchmark_fat_oil_architectures.py"
Cohesion: 0.20
Nodes (9): architectures(), c3(), chicken6_attribution(), evaluate(), _logit_fit(), _logit_predict(), loo(), _m() (+1 more)

### Community 132 - "frameQuality.js"
Cohesion: 0.33
Nodes (7): captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 133 - "test_smartphone_benchmark.py"
Cohesion: 0.09
Nodes (25): cv_predict(), grouped_folds(), main(), metrics(), list_archive(), main(), parse_stamp(), child() (+17 more)

### Community 134 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 137 - "gel_v2/selection_rule.yaml"
Cohesion: 0.18
Nodes (10): claims_limit, data_never_used_for_selection_or_tuning, data_used_for_selection, development_targets_not_guaranteed, guards_on_pio_test, exact_count_1to6_max_drop_vs_pio_v1, f1_max_drop_vs_pio_v1, status (+2 more)

### Community 138 - "evaluate_kaggle_weight.py"
Cohesion: 0.11
Nodes (25): load_kaggle(), best_frames(), main(), aggregate(), evaluate(), _f(), fit_apply(), frame_status() (+17 more)

### Community 139 - "benchmark_distance_consistency.py"
Cohesion: 0.07
Nodes (25): approved_models(), classify(), compatible_models(), _out(), complete(), consistency(), cross_dataset(), distance_set() (+17 more)

### Community 140 - "test_email_verification_session.py"
Cohesion: 0.10
Nodes (6): EmailNotVerifiedError, EmailVerificationError, test_invalid_and_expired_links_are_rejected_with_distinct_codes(), test_session_failure_keeps_the_account_verified(), client_ip(), enforce()

### Community 141 - "evaluate_object_validation.py"
Cohesion: 0.22
Nodes (7): Counter, jpeg(), main(), make_composites(), rss_mb(), run_one(), summarise()

### Community 142 - "json"
Cohesion: 0.04
Nodes (50): _flag(), audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook() (+42 more)

### Community 143 - "perspective_evidence.py"
Cohesion: 0.27
Nodes (5): analyse(), context_enabled(), context_notes(), per_chicken(), _seg_of()

### Community 144 - "checkpoint_selection"
Cohesion: 0.22
Nodes (9): checkpoint_selection, candidates, fixed_setting, score, tie_break, conf, imgsz, match_iou (+1 more)

### Community 145 - "guards_on_gel_heldout_test"
Cohesion: 0.22
Nodes (9): guards_on_gel_heldout_test, duplicates_not_worse_than_pio_v1, empty_images_with_detection_not_worse_than_pio_v1, exact_count_1to6_min_delta_vs_pio_v1, f1_min_delta_vs_pio_v1, false_over_limit_alarm_on_1to6_max_pct_points_above_pio_v1, over_limit_detection_min, precision_max_drop_vs_pio_v1 (+1 more)

### Community 146 - "ref_node_assert"
Cohesion: 0.17
Nodes (7): cropFraction(), defaultFill(), MAX_DEFAULT_CROP, createImageCache(), setup(), acquireScrollLock(), scrollLockCount()

### Community 148 - "check_ai_providers.py"
Cohesion: 0.09
Nodes (21): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), c(), call(), classify(), error_message(), evaluate_vision() (+13 more)

### Community 149 - "test_benchmark_coverage_script.py"
Cohesion: 0.21
Nodes (6): Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out(), test_rate_limit_alone_does_not_count_as_exhausted()

### Community 150 - "predict_disease"
Cohesion: 0.21
Nodes (5): AIPredictionController, get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements()

### Community 151 - "smoke"
Cohesion: 0.25
Nodes (8): smoke, batch, close_mosaic, epochs, fraction, patience, save_period, workers

### Community 152 - "original"
Cohesion: 0.29
Nodes (7): baselines_on_val_selection, original, empty_images_with_detection, exact_count_1to6, f1, precision, recall

### Community 153 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 154 - "chicken_verifier.py"
Cohesion: 0.09
Nodes (16): SingleFlight, test_identical_concurrent_questions_are_asked_once(), test_parse_handles_fences_and_garbage(), _ask_models(), ask_objects(), ask(), _log_failure(), _shrink() (+8 more)

### Community 155 - "pio_v1"
Cohesion: 0.33
Nodes (6): pio_v1, empty_images_with_detection, exact_count_1to6, f1, precision, recall

### Community 156 - "full_training_acceptance_on_val_selection"
Cohesion: 0.33
Nodes (6): full_training_acceptance_on_val_selection, empty_images_with_detection_max, exact_count_1to6_min, f1_min, precision_min, recall_min

### Community 157 - "resources"
Cohesion: 0.33
Nodes (6): resources, browser_decoder_check, median_cpu_latency_max_ratio_vs_original, onnx_file_size_max_mb, peak_rss_max_mb_above_original, pytorch_onnx_parity_boxes_matched_fraction_min

### Community 158 - "postprocessing_freeze"
Cohesion: 0.40
Nodes (5): conf, nms_iou, postprocessing_freeze, grid, rule

### Community 159 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, note, val_exact_count_1to6_min, val_precision_min, val_recall_min

### Community 160 - "torch_reference_detector.py"
Cohesion: 0.12
Nodes (9): get_scan_params(), validate_scan_image(), _validation_capacity(), detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb() (+1 more)

### Community 161 - "e2e_scan.py"
Cohesion: 0.39
Nodes (3): account(), check(), main()

### Community 162 - "decision"
Cohesion: 0.50
Nodes (4): decision, APPROVED_FOR_FURTHER_VALIDATION, EXPERIMENTAL_LIMITED_DOMAIN_IMPROVEMENT, REJECTED

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 164 - "eval_fixed"
Cohesion: 0.50
Nodes (4): eval_fixed, conf, iou, match_iou

### Community 165 - "ai_prediction_service.py"
Cohesion: 0.05
Nodes (48): Base, run_migrations_offline(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+40 more)

### Community 166 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 168 - "test_group_assessment_readiness.py"
Cohesion: 0.09
Nodes (27): build(), log(), oil_status(), _reason(), validation_reason_code(), weight_status(), one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size() (+19 more)

### Community 169 - "budget"
Cohesion: 0.67
Nodes (3): budget, gpu_hours, stop_margin_epochs

### Community 170 - "AiScan.jsx"
Cohesion: 0.09
Nodes (28): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), EnhancedScanFlow(), PhotoSlot() (+20 more)

### Community 173 - "report_fat_oil_validation.py"
Cohesion: 0.39
Nodes (7): fitted_rows(), main(), metrics(), show(), summarise(), table(), targets()

### Community 174 - "test_object_validation.py"
Cohesion: 0.10
Nodes (53): local_screen(), validate(), box(), grid(), _install(), reply(), run(), scene() (+45 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (31): _fit_allometric(), main(), _write(), estimate_oil(), chicken(), data(), _fresh_engine(), _models() (+23 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.09
Nodes (36): ask_secondary(), combine(), validate(), resolve(), install_simulation(), checker_for(), run(), box() (+28 more)

### Community 177 - "fat_oil_engine.py"
Cohesion: 0.12
Nodes (18): artifact_problems(), consistency_problems(), enabled(), _estimate(), experimental_range(), extrapolation_enabled(), _finish(), _finite() (+10 more)

### Community 178 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.11
Nodes (31): verify_group_count(), recover(), box(), fake_detector(), grid(), _recognised(), test_a_clean_standard_result_triggers_no_recovery(), test_a_failing_or_silent_ai_check_leaves_the_local_count_alone() (+23 more)

### Community 183 - "EmailService"
Cohesion: 0.12
Nodes (8): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 185 - "ChickenObservation"
Cohesion: 0.12
Nodes (8): ImageQuality, Observation, ScaleReading, SceneContext, _capacity_value(), _interpret_analog_dial(), _number(), scene_report()

### Community 187 - "detection_schema.py"
Cohesion: 0.38
Nodes (4): BoundingBox, ChickenDetection, DetectionResponse, test_detection_schema_keeps_weak_verified_and_visibility()

### Community 190 - "test_research_collection.py"
Cohesion: 0.08
Nodes (54): ResearchSample, ResearchSampleEvent, approved_research_csv(), fetch_db(), _ai_estimate(), _apply(), approved_rows(), _basis() (+46 more)

### Community 191 - "types"
Cohesion: 0.57
Nodes (5): chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental(), test_strict_mode_does_not_affect_measured_or_regression_weights(), test_strict_mode_reports_weight_unavailable_not_an_ai_guess()

### Community 207 - "weight_model.py"
Cohesion: 0.11
Nodes (18): runtime(), last_problems(), load_model(), predict_weight(), _unavailable(), model_diagnostics(), last_problems(), load_model() (+10 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.08
Nodes (51): AccuracyNotice(), ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, ChickenTable(), CropThumb(), Toggle() (+43 more)

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `test_scan_validation_integration.py`, `json`, `test_final_integration.py`, `predict_disease`, `._effective_values`, `analyze`, `test_distance_robust.py`, `test_farm_scenes.py`, `ai_prediction_service.py`, `test_upload_limits.py`, `count_chickens`, `openrouter_vision.py`, `test_group_assessment_readiness.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `types`, `test_assessment_completeness.py`, `io`, `FastAPI`, `test_pipeline_integration.py`, `validation.py`, `test_framing_feedback.py`, `test_enhanced_scan.py`, `test_fat_oil_allometric.py`, `assessment_completeness.py`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `secondary_vision.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07293868921775898 - nodes in this community are weakly interconnected._
- **Why does `ScanParams` connect `ScanParams` to `secondary_recovery.py`, `test_smartphone_benchmark.py`, `numpy`, `test_secondary_vision.py`, `analyze`, `pytest`, `torch_reference_detector.py`, `_get_model`, `test_farm_scenes.py`, `detect`, `test_group_assessment_readiness.py`, `test_object_validation.py`, `test_verified_count.py`, `evaluate_gel_models.py`, `test_single_mode_counting.py`, `validate_detections`, `test_group_limit_and_recovery.py`, `hashlib`, `object_validation.py`, `test_scan_cv.py`, `validation.py`, `test_framing_feedback.py`, `argparse`, `test_recognition.py`, `test_adaptive_visibility.py`, `test_automatic_pipeline.py`, `test_weak_verification.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `scan_session_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `load_model()` connect `weight_model.py` to `ai_prediction_service.py`, `test_group_assessment_readiness.py`, `json`, `fit_weight_model.py`, `argparse`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.09898989898989899 - nodes in this community are weakly interconnected._
- **Should `pio_common.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03881188118811881 - nodes in this community are weakly interconnected._