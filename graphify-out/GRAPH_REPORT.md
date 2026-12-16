# Graph Report - Poultry Scanner  (2026-12-16)

## Corpus Check
- 699 files · ~3,190,002 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: (none) 12, .csv 7, .onnx 3)

## Summary
- 6057 nodes · 17159 edges · 206 communities (178 shown, 28 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 692 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5aca1a31`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- secondary_vision.py
- ai_prediction_service.py
- ScanSummaryController
- pio_common.py
- decide_market_readiness
- test_segmentation.py
- routes.jsx
- test_resilience.py
- test_abstract_email_service.py
- AuthController
- Fake
- display_region
- frontend/package.json
- .predict
- ScanPhotoPreview.jsx
- chicken_image_route.py
- AIPredictionService
- Farm.jsx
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
- extract_roi
- v2_common.py
- gel_v2/training_config.yaml
- dual_vision.py
- ScanParams
- research_data.py
- canonical_rows
- io
- gemini_disease_classifier.py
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
- typing
- imagePrep.js
- openrouter_vision.py
- vercel.json
- local_server.py
- test_authorization.py
- ScanBudget
- orchestrator.py
- test_assessment_completeness.py
- depth_block
- save_compressed_image
- test_scan_cv.py
- weight_evidence.py
- test_individual_assessment.py
- gemini_image_counter.py
- ResultsView.jsx
- NeuronLedger
- fat_oil_training.py
- test_gel_v2_tools.py
- evaluate_gel_v2.py
- test_pipeline_integration.py
- validation.py
- test_framing_feedback.py
- live.test.mjs
- journal_entry_route.py
- cv2
- parse_response
- guards
- hashlib
- EnhancedScanFlow.jsx
- test_distance_robust.py
- test_recognition.py
- Surface
- activity_log_route.py
- test_geometry.py
- landmarks.py
- health_engine.py
- evaluate_recovery.py
- pio_metrics.py
- chicken_verifier.py
- useLiveValidation.js
- screen_chicken
- export
- RegisterUserSchema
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
- retry_missing_observations
- BottomNav.jsx
- _fake_world
- assessment_completeness.py
- gate.py
- prepare_gel_v2_dataset.py
- fixture
- post
- test_automatic_pipeline.py
- find_candidates
- test_oil_estimator.py
- test_weak_verification.py
- test_v2_notebook.py
- health_observation.py
- csv
- frameQuality.js
- assess
- UnionFind
- gel_v2/selection_rule.yaml
- research_regression.py
- benchmark_distance_consistency.py
- scene_context.py
- RecentScansTable.jsx
- json
- perspective_evidence.py
- checkpoint_selection
- guards_on_gel_heldout_test
- ref_node_assert
- check_ai_providers.py
- test_benchmark_coverage_script.py
- validate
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
- UploadSizeLimit
- decision
- test_farm_scenes.py
- eval_fixed
- test_scan_photos.py
- inits
- ai_prediction_route.py
- test_measurement_status.py
- budget
- AiScan.jsx
- run_chicken_detection
- pilot
- test_upload_limits.py
- test_object_validation.py
- test_fat_oil_engine.py
- test_verified_count.py
- guidance
- test_single_mode_counting.py
- db
- test_group_limit_and_recovery.py
- architectures
- EmailService
- ChickenObservation
- view_angle.py
- PublicStaticFiles
- build_components
- test_research_collection.py
- object_validation.py
- re
- local_screen
- roi.py
- SingleFlight
- user_service.py
- test_final_photos_always_pass_the_object_verifier
- dhash
- weight_model.py
- scanPresentation.js

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 123 edges
2. `ScanParams` - 109 edges
3. `analyze()` - 98 edges
4. `react` - 74 edges
5. `react-icons` - 68 edges
6. `ScanSession` - 64 edges
7. `Fake` - 63 edges
8. `Base` - 60 edges
9. `load_params()` - 60 edges
10. `DetectedChicken` - 52 edges

## Surprising Connections (you probably didn't know these)
- `test_chicken_images_are_owner_scoped()` --uses--> `ChickenImage`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/chicken_image.py
- `test_a_farmer_cannot_change_or_delete_another_farmers_session()` --uses--> `ScanSession`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_session.py
- `test_a_farmer_cannot_start_a_scan_on_another_farm()` --uses--> `ScanSession`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_session.py
- `test_a_retried_start_scan_request_returns_the_same_session()` --uses--> `ScanSession`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_session.py
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (206 total, 28 thin omitted)

### Community 0 - "secondary_vision.py"
Cohesion: 0.08
Nodes (20): build_prompt(), DailyBudget, default_format(), encode_scene(), _env(), _flag(), _json_object(), load_config() (+12 more)

### Community 1 - "ai_prediction_service.py"
Cohesion: 0.09
Nodes (20): Farm, ScanSession, ScanStatus, ScanType, ScanSummary, Counter, apply_changes(), fingerprint() (+12 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.10
Nodes (21): ScanSummaryController, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history(), get_scan_summary_by_id() (+13 more)

### Community 3 - "pio_common.py"
Cohesion: 0.05
Nodes (49): audit_split(), cross_split_leakage(), main(), markdown(), pct(), read_image_info(), sequence_adjacency(), sha256() (+41 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.12
Nodes (20): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_estimate_under_target_is_not_yet_ready_and_says_estimate(), test_an_ai_visual_estimate_at_or_over_target_with_no_health_concern_is_likely_ready_never_plain_ready() (+12 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (30): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+22 more)

### Community 6 - "routes.jsx"
Cohesion: 0.10
Nodes (42): ContactSupportContent(), FeedbackModal(), Footer(), InfoModal(), LoadingScreen(), PrivacyPolicyContent(), TermsOfServiceContent(), HomeRedirect() (+34 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.12
Nodes (17): CircuitBreaker, classify(), _env_float(), Failure, Clock, Http, test_a_429_that_names_a_daily_cap_is_daily_quota_exhaustion(), test_a_429_with_a_per_minute_message_is_a_temporary_rate_limit_with_its_retry_delay() (+9 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.16
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (25): AuthController, _session_response(), _set_session_cookie(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login(), login() (+17 more)

### Community 10 - "Fake"
Cohesion: 0.17
Nodes (37): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+29 more)

### Community 11 - "display_region"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.05
Nodes (46): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+38 more)

### Community 13 - ".predict"
Cohesion: 0.09
Nodes (45): bench_pipe(), trace_one(), DetectionService, mask_summary(), aggregate(), colour_distance(), consistency(), merge_observation() (+37 more)

### Community 14 - "ScanPhotoPreview.jsx"
Cohesion: 0.08
Nodes (22): Badge(), sizes, tones, CONFIG, ScanStatusBadge(), getScanPhotos(), ScanCard(), Fact() (+14 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.12
Nodes (13): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+5 more)

### Community 16 - "AIPredictionService"
Cohesion: 0.10
Nodes (4): AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_multi_angle_persistence_history_and_duplicate_submission()

### Community 17 - "Farm.jsx"
Cohesion: 0.19
Nodes (11): buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm(), useFarm() (+3 more)

### Community 18 - "test_research_scripts.py"
Cohesion: 0.05
Nodes (54): get_orchestrator(), ai_status(), approved_research_csv(), assert_prompt_leak_free(), build_prompt(), default_live_estimator(), run(), dual_vision_report() (+46 more)

### Community 19 - "test_final_integration.py"
Cohesion: 0.15
Nodes (20): edge_det(), test_a_bird_touching_the_edge_is_assessed_like_the_others_and_all_three_identities_are_kept(), test_a_missing_individual_response_never_borrows_another_chickens_weight(), test_different_raw_weights_share_one_regression_input_but_stay_distinct_internally(), test_legitimately_identical_raw_weights_are_not_flagged_as_truncation(), test_no_default_weight_exists_a_chicken_without_a_provider_weight_gets_none_and_keeps_its_identity(), test_regression_effect_of_truncation_is_reported_not_changed(), test_result_objects_are_independent_no_shared_mutable_state() (+12 more)

### Community 20 - "useAuth"
Cohesion: 0.11
Nodes (24): SettingsMenu(), useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero() (+16 more)

### Community 21 - "criteria"
Cohesion: 0.05
Nodes (39): baseline, chicken_category_exact_count_agreement_max_drop_points, non_chicken_category_images_with_added_detections_max, criteria, C10_downstream_contract, C1_missed_birds_1to6_images_relative_reduction_min, C2_exact_count_1to6_min_gain_points, C3_precision_max_drop (+31 more)

### Community 22 - "agents.py"
Cohesion: 0.10
Nodes (20): get_reportable_symptoms(), Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom (+12 more)

### Community 23 - "test_secondary_vision.py"
Cohesion: 0.07
Nodes (57): accepted_outcome(), answer(), box(), cand(), cfg(), localizer_returning(), ok_send(), send() (+49 more)

### Community 24 - "._effective_values"
Cohesion: 0.13
Nodes (27): ai_weight_enabled(), mark_scale_applied(), verified_scale(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_confirmed_scale_weight_wins_and_the_original_estimate_is_preserved(), chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental() (+19 more)

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "src/components/index.js"
Cohesion: 0.07
Nodes (43): Button(), EmptyState(), ModalShell(), sizes, Notice(), PageHeader(), TextField(), AppModal() (+35 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "analyze"
Cohesion: 0.03
Nodes (70): get_scan_params(), validate_scan_image(), _validation_capacity(), _coerce(), load_params(), _area(), overlap(), analyze() (+62 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.04
Nodes (30): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+22 more)

### Community 31 - "extract_roi"
Cohesion: 0.15
Nodes (16): branches(), extract_roi(), from_stored(), mask_bbox(), original_to_roi(), roi_to_original(), _scene(), test_branches_are_separate_and_original_is_untouched() (+8 more)

### Community 32 - "v2_common.py"
Cohesion: 0.06
Nodes (42): audit(), dhash(), hamming(), main(), read_labels(), benchmark_hashes(), collect_domain_a(), collect_external() (+34 more)

### Community 33 - "gel_v2/training_config.yaml"
Cohesion: 0.05
Nodes (37): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+29 more)

### Community 34 - "dual_vision.py"
Cohesion: 0.15
Nodes (13): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, ev() (+5 more)

### Community 35 - "ScanParams"
Cohesion: 0.03
Nodes (99): _maybe_warm_detector(), warm(), _allowed_ids(), calibrate(), _failure(), _get_detector(), ScanParams, candidate_path() (+91 more)

### Community 36 - "research_data.py"
Cohesion: 0.07
Nodes (27): health_check(), export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), scan_research_samples(), scanner_accuracy() (+19 more)

### Community 37 - "canonical_rows"
Cohesion: 0.17
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 38 - "io"
Cohesion: 0.11
Nodes (13): healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), test_source_storage_preserves_detection_coordinates() (+5 more)

### Community 39 - "gemini_disease_classifier.py"
Cohesion: 0.10
Nodes (18): test_named_disease_requires_confirmed_visible_signs(), test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini() (+10 more)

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
Cohesion: 0.11
Nodes (39): classify_cloudflare_error(), extract_cloudflare_text(), make_orch(), cf(), cf_error(), envelope(), _provider(), run() (+31 more)

### Community 44 - "test_scale_reading.py"
Cohesion: 0.15
Nodes (25): interpret_scale_display(), analog(), _attach(), Chick, raw(), test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used() (+17 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 47 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "evaluate_gel_models.py"
Cohesion: 0.14
Nodes (18): bucket_of(), dhash256(), draw(), DSU, failure_categories(), load_gt(), main(), make_params() (+10 more)

### Community 50 - "UserService"
Cohesion: 0.07
Nodes (15): _send_welcome_email_task(), User, EmailNotVerifiedError, EmailVerificationError, _hash_token(), UserService, env(), make_user() (+7 more)

### Community 51 - "validate_detections"
Cohesion: 0.15
Nodes (19): _area(), _clip(), _edges(), flock_region(), _framing_status(), validate_detections(), visibility_assessment(), box() (+11 more)

### Community 52 - "UserController"
Cohesion: 0.23
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "hashlib"
Cohesion: 0.12
Nodes (20): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), group_bootstrap_ci(), load_slices(), main() (+12 more)

### Community 54 - "photo_storage.py"
Cohesion: 0.14
Nodes (17): main(), test_durable_storage_is_off_without_credentials(), _cloudinary(), derived_jpeg(), dimensions(), _download(), durable_enabled(), exists_locally() (+9 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "typing"
Cohesion: 0.15
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 58 - "imagePrep.js"
Cohesion: 0.12
Nodes (28): validateScanImage(), abortError(), decode(), encode(), makeCanvas(), optimize(), ascii(), buildAttempts() (+20 more)

### Community 59 - "openrouter_vision.py"
Cohesion: 0.11
Nodes (17): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+9 more)

### Community 61 - "local_server.py"
Cohesion: 0.10
Nodes (17): cv_predict(), grouped_folds(), main(), metrics(), list_archive(), main(), parse_stamp(), block_non_loopback() (+9 more)

### Community 63 - "test_authorization.py"
Cohesion: 0.05
Nodes (31): ScanSessionController, _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), lifespan(), _log_model_status() (+23 more)

### Community 64 - "ScanBudget"
Cohesion: 0.16
Nodes (4): Orchestrator, ScanBudget, TaskResult, test_request_budget_is_exact_under_concurrent_reservation()

### Community 65 - "orchestrator.py"
Cohesion: 0.05
Nodes (35): _csv(), _env(), _flag(), _int(), load_settings(), ProviderConfig, Settings, extract_json() (+27 more)

### Community 66 - "test_assessment_completeness.py"
Cohesion: 0.10
Nodes (26): ch(), chicken(), full(), _no_network(), _run(), _scan(), seg(), test_a_complete_chicken_is_complete_and_has_no_action() (+18 more)

### Community 68 - "save_compressed_image"
Cohesion: 0.24
Nodes (3): save_farm_image(), compress_image(), save_compressed_image()

### Community 69 - "test_scan_cv.py"
Cohesion: 0.15
Nodes (23): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_blur_and_darkness_detected(), test_box_extending_past_frame_is_partial() (+15 more)

### Community 70 - "weight_evidence.py"
Cohesion: 0.12
Nodes (12): depth_note(), hints(), mask_data(), _quality_reason(), run_dual_vision(), _wanted(), weight_basis(), _dv_orch() (+4 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.14
Nodes (17): assess_verified_chicken(), ChickenContext, finalize_isolated(), IndependentAssessment, small_frame_allowed(), _ctx(), Row, _screening() (+9 more)

### Community 72 - "gemini_image_counter.py"
Cohesion: 0.09
Nodes (13): test_persistence_guard_refuses_anything_not_verified(), test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError (+5 more)

### Community 73 - "ResultsView.jsx"
Cohesion: 0.12
Nodes (19): Segmented(), CameraDetectionOverlay(), ResultsView(), METHODS, ScanMethodSelector(), ScanModeSelector(), ScanValidationSummary(), boxToRect() (+11 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.17
Nodes (6): NeuronLedger, _utcnow(), Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "fat_oil_training.py"
Cohesion: 0.06
Nodes (43): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), fitted_rows() (+35 more)

### Community 76 - "test_gel_v2_tools.py"
Cohesion: 0.21
Nodes (12): cfg(), dumps(), FakeBoxes, FakeModel, metrics(), test_better_model_without_smartphone_evidence_is_limited_domain_not_approved(), test_count_eval_counts_tp_fp_missed(), test_failed_validation_acceptance_rejects_even_when_every_test_guard_holds() (+4 more)

### Community 77 - "evaluate_gel_v2.py"
Cohesion: 0.25
Nodes (12): decide(), empty_hits(), freeze(), main(), metrics_for(), pio_test(), report(), rule() (+4 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.18
Nodes (20): enrich_detections(), assess(), chicken(), det(), seg(), test_ai_estimate_is_designated_by_its_support(), test_contour_mask_covers_the_polygon(), test_corrective_instructions_are_specific_per_failure() (+12 more)

### Community 79 - "validation.py"
Cohesion: 0.17
Nodes (11): display_box(), _inter(), b(), test_display_box_is_padded_clamped_and_leaves_original_untouched(), test_padding_does_not_push_into_a_neighbour(), test_tile_boxes_map_to_image_coordinates_and_sliced_birds_are_dropped(), fake_post(), test_tiny_birds_are_count_only_and_not_health_eligible() (+3 more)

### Community 80 - "test_framing_feedback.py"
Cohesion: 0.31
Nodes (13): box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther(), test_far_chicken_says_closer_with_upload_wording(), test_framing_thresholds_are_configurable(), test_guidance_carries_the_specific_problem_not_a_generic_one() (+5 more)

### Community 81 - "live.test.mjs"
Cohesion: 0.08
Nodes (42): detect(), box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), cfg (+34 more)

### Community 82 - "journal_entry_route.py"
Cohesion: 0.16
Nodes (14): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+6 more)

### Community 83 - "cv2"
Cohesion: 0.05
Nodes (42): calibrated(), extract(), _largest_contour(), pixel_and_normalised(), inside_fraction(), main(), bench_cv(), bench_imports() (+34 more)

### Community 84 - "parse_response"
Cohesion: 0.14
Nodes (16): parse_response(), ParsedVerification, _trusted(), test_a_chicken_verdict_whose_own_reason_names_a_depiction_is_rejected(), test_a_self_contradicting_chicken_verdict_is_uncertain_not_verified(), test_code_fences_and_extra_keys_are_tolerated_but_validated(), test_conflicting_duplicate_answers_are_uncertain_not_last_wins(), test_inconsistent_missed_flags_are_treated_as_possibly_missed() (+8 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "hashlib"
Cohesion: 0.05
Nodes (40): _resolve_ssl_ca_path(), estimate_requests(), load_done(), main(), plan(), provider_counters(), providers_exhausted(), run_photo() (+32 more)

### Community 87 - "EnhancedScanFlow.jsx"
Cohesion: 0.31
Nodes (12): EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame(), currentStep(), enhancedAllowed(), initialState(), retake() (+4 more)

### Community 88 - "test_distance_robust.py"
Cohesion: 0.15
Nodes (9): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_approved_angle_model_and_experimental_flag_ordering(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_provenance_matches_the_authoritative_selector(), test_provenance_records_every_required_field(), test_unusable_mask_gives_no_features() (+1 more)

### Community 89 - "test_recognition.py"
Cohesion: 0.13
Nodes (22): recognise(), Evidence, local_verdict(), LocalVerdict, settle(), ev(), fake(), _jpeg() (+14 more)

### Community 90 - "Surface"
Cohesion: 0.09
Nodes (27): ResearchAPI, buttonStyles(), sizes, variants, tones, SectionHeading(), paddings, radii (+19 more)

### Community 91 - "activity_log_route.py"
Cohesion: 0.16
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.25
Nodes (10): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), seg(), test_centimetres_only_with_calibration(), test_ellipsoid_formula_and_invalid_inputs(), test_fusion_needs_session_calibration_and_consistent_lengths() (+2 more)

### Community 95 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 96 - "health_engine.py"
Cohesion: 0.11
Nodes (13): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), _unavailable(), determine_status() (+5 more)

### Community 97 - "evaluate_recovery.py"
Cohesion: 0.14
Nodes (12): corroborated(), _long_side(), signals(), uncovered_weak(), infer(), main(), norm(), pools() (+4 more)

### Community 98 - "pio_metrics.py"
Cohesion: 0.05
Nodes (49): agg(), bucket(), by_group(), cluster_bootstrap(), complementarity(), disjoint_test_files(), load(), main() (+41 more)

### Community 99 - "chicken_verifier.py"
Cohesion: 0.16
Nodes (11): failure_kind(), ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage() (+3 more)

### Community 100 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 101 - "screen_chicken"
Cohesion: 0.17
Nodes (23): screen_chicken(), summarize_screening(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities() (+15 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "RegisterUserSchema"
Cohesion: 0.21
Nodes (6): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email()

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
Cohesion: 0.04
Nodes (72): allometric_problems(), artifact_problems(), consistency_problems(), enabled(), _estimate(), estimate_fat_oil(), experimental_range(), extrapolation_enabled() (+64 more)

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "accuracy.py"
Cohesion: 0.14
Nodes (13): main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), absolute_percentage_error(), _pairs() (+5 more)

### Community 111 - "CameraCaptureModal.jsx"
Cohesion: 0.12
Nodes (20): CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+12 more)

### Community 112 - "test_adaptive_visibility.py"
Cohesion: 0.26
Nodes (16): box(), run(), test_a_bird_in_a_corner_touches_two_borders_and_is_insufficient(), test_a_bird_just_outside_the_edge_margin_is_not_edge_contact(), test_a_bird_touching_one_edge_proceeds_to_approximate_assessment(), test_a_confident_threshold_is_unchanged_a_weak_edge_box_is_still_low_confidence(), test_a_fully_visible_chicken_is_level_full_and_geometry_eligible(), test_a_genuinely_tiny_bird_is_count_only_whatever_its_position() (+8 more)

### Community 113 - "apiRequest"
Cohesion: 0.08
Nodes (37): apiBlob(), apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+29 more)

### Community 114 - "fit_weight_model.py"
Cohesion: 0.19
Nodes (12): _valid_box(), model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report() (+4 more)

### Community 115 - "retry_missing_observations"
Cohesion: 0.24
Nodes (9): _eligible_for_weight(), retry_missing_observations(), chick(), obs(), test_a_misaligned_or_failed_retry_invents_nothing(), test_no_paid_retry_when_the_model_gave_no_weight_for_any_bird(), test_nothing_to_retry_makes_no_request(), test_only_missing_results_are_retried_and_alignment_is_kept() (+1 more)

### Community 116 - "BottomNav.jsx"
Cohesion: 0.11
Nodes (17): NotificationAPI, App(), AppLayout(), readCollapsed(), BottomNav(), NotificationsMenu(), timeAgo(), ProfileMenu() (+9 more)

### Community 117 - "_fake_world"
Cohesion: 0.28
Nodes (6): _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 118 - "assessment_completeness.py"
Cohesion: 0.15
Nodes (12): assess_chicken(), _codes(), has_fat(), has_health(), has_oil(), has_weight(), _num(), _pct() (+4 more)

### Community 119 - "gate.py"
Cohesion: 0.18
Nodes (8): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), _crop_score(), _rescore()

### Community 120 - "prepare_gel_v2_dataset.py"
Cohesion: 0.24
Nodes (12): add_row(), contact_sheet(), copy_gel_original(), gel_crops(), group_gel(), hard_negatives(), index_gel(), main() (+4 more)

### Community 121 - "fixture"
Cohesion: 0.15
Nodes (11): reset_cache(), _deterministic_extrapolation_setting(), _fresh_circuit_breaker(), _env(), _default_env(), data(), _env(), _fresh_breaker() (+3 more)

### Community 122 - "post"
Cohesion: 0.33
Nodes (9): jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s(), test_unexpected_errors_become_a_generic_503_without_internals() (+1 more)

### Community 123 - "test_automatic_pipeline.py"
Cohesion: 0.27
Nodes (7): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), env()

### Community 124 - "find_candidates"
Cohesion: 0.16
Nodes (8): find_candidates(), is_candidate(), review_signals(), db(), test_only_human_labelled_rows_are_finalised_never_suggestions(), test_split_is_a_function_of_the_photo_so_crops_never_straddle_dev_and_test(), test_test_split_is_roughly_the_reserved_share(), test_the_failure_signature_needs_unclear_health_and_no_weight()

### Community 125 - "test_oil_estimator.py"
Cohesion: 0.08
Nodes (29): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+21 more)

### Community 127 - "test_weak_verification.py"
Cohesion: 0.16
Nodes (25): BoundingBox, ChickenDetection, DetectionResponse, b(), decision(), outcome_with(), photo(), run() (+17 more)

### Community 129 - "test_v2_notebook.py"
Cohesion: 0.24
Nodes (4): test_config_yaml_matches_notebook_config(), test_every_code_cell_parses(), test_notebook_never_reads_the_test_split_and_never_starts_unprompted(), test_selection_rule_is_present_and_frozen()

### Community 130 - "health_observation.py"
Cohesion: 0.11
Nodes (16): CircuitOpen, guarded(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom(), build_prompt(), _facts_block() (+8 more)

### Community 131 - "csv"
Cohesion: 0.08
Nodes (29): convert(), main(), main(), assign_benchmark_splits(), audit_rows(), cmd_audit(), cmd_finalize(), cmd_init() (+21 more)

### Community 132 - "frameQuality.js"
Cohesion: 0.33
Nodes (7): captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 133 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 134 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 137 - "gel_v2/selection_rule.yaml"
Cohesion: 0.18
Nodes (10): claims_limit, data_never_used_for_selection_or_tuning, data_used_for_selection, development_targets_not_guaranteed, guards_on_pio_test, exact_count_1to6_max_drop_vs_pio_v1, f1_max_drop_vs_pio_v1, status (+2 more)

### Community 138 - "research_regression.py"
Cohesion: 0.11
Nodes (22): loco_preds(), fit_apply(), price_consistency(), assert_no_leakage(), _design(), _fit_ridge(), _inner_alpha(), loo_evaluate() (+14 more)

### Community 139 - "benchmark_distance_consistency.py"
Cohesion: 0.04
Nodes (70): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+62 more)

### Community 140 - "scene_context.py"
Cohesion: 0.25
Nodes (5): SceneContext, _capacity_value(), _interpret_analog_dial(), _number(), scene_report()

### Community 141 - "RecentScansTable.jsx"
Cohesion: 0.18
Nodes (11): AccuracyNotice(), PHASE_LABELS, ScanningView(), createScanSession(), deleteScanSession(), getScanSessionById(), getScanSessionsByFarm(), formatDate() (+3 more)

### Community 142 - "json"
Cohesion: 0.03
Nodes (54): _flag(), audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook() (+46 more)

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
Cohesion: 0.19
Nodes (6): cropFraction(), defaultFill(), MAX_DEFAULT_CROP, createLatestRun(), createImageCache(), setup()

### Community 148 - "check_ai_providers.py"
Cohesion: 0.13
Nodes (17): call(), classify(), error_message(), evaluate_vision(), fmt(), _gemini_call(), _gemini_text(), main() (+9 more)

### Community 149 - "test_benchmark_coverage_script.py"
Cohesion: 0.21
Nodes (6): Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out(), test_rate_limit_alone_does_not_count_as_exhausted()

### Community 150 - "validate"
Cohesion: 0.28
Nodes (7): assign_ids(), validate(), _scene_reply(), test_a_real_chicken_next_to_a_poster_survives_the_physical_presence_check(), test_a_scene_the_model_calls_a_picture_rechecks_even_locally_accepted_candidates(), test_an_unavailable_provider_in_a_picture_scene_never_keeps_a_candidate_verified(), test_locally_verified_chickens_survive_a_provider_outage()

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
Cohesion: 0.07
Nodes (24): cv(), main(), metrics(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_verifier_parses_answers_and_ignores_garbage(), test_the_object_validation_chain_stops_hitting_an_exhausted_gemini_model(), generate_content() (+16 more)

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
Cohesion: 0.16
Nodes (7): runtime(), detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 161 - "UploadSizeLimit"
Cohesion: 0.24
Nodes (3): _TooLarge, UploadSizeLimit, counting_receive()

### Community 162 - "decision"
Cohesion: 0.50
Nodes (4): decision, APPROVED_FOR_FURTHER_VALIDATION, EXPERIMENTAL_LIMITED_DOMAIN_IMPROVEMENT, REJECTED

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 164 - "eval_fixed"
Cohesion: 0.50
Nodes (4): eval_fixed, conf, iou, match_iou

### Community 165 - "test_scan_photos.py"
Cohesion: 0.08
Nodes (14): ImageType, ScanPhoto, photo_file_url(), env(), history(), jpeg(), test_a_photo_missing_from_disk_is_restored_from_the_durable_copy(), test_a_scan_without_a_readable_photo_has_no_thumbnail_instead_of_a_broken_one() (+6 more)

### Community 166 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 167 - "ai_prediction_route.py"
Cohesion: 0.09
Nodes (16): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), count_chickens(), BatchPredictionResponseSchema (+8 more)

### Community 168 - "test_measurement_status.py"
Cohesion: 0.11
Nodes (25): oil_status(), _reason(), validation_reason_code(), weight_status(), one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size(), test_a_complete_assessment_has_no_reason_codes(), test_a_small_share_of_a_high_resolution_frame_is_not_too_far_when_the_bird_has_enough_pixels() (+17 more)

### Community 169 - "budget"
Cohesion: 0.67
Nodes (3): budget, gpu_hours, stop_margin_epochs

### Community 170 - "AiScan.jsx"
Cohesion: 0.12
Nodes (15): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+7 more)

### Community 171 - "run_chicken_detection"
Cohesion: 0.29
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 173 - "test_upload_limits.py"
Cohesion: 0.08
Nodes (18): DetectionController, make_app(), png_header_claiming(), test_a_large_jpeg_is_decoded_at_reduced_scale_and_comes_out_bounded(), test_a_request_within_the_limit_passes_and_other_paths_are_not_limited(), test_a_streamed_body_without_content_length_is_cut_off_at_the_limit(), test_a_tiny_file_claiming_enormous_dimensions_is_refused_before_decoding(), test_admission_check_does_not_re_encode() (+10 more)

### Community 174 - "test_object_validation.py"
Cohesion: 0.13
Nodes (38): box(), grid(), _install(), reply(), run(), scene(), test_a_box_reason_hint_alone_keeps_the_first_verdict_when_the_second_look_cannot_tell(), test_a_confident_local_classifier_verifies_without_any_api_call() (+30 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (34): _fit_allometric(), main(), _write(), estimate_oil(), test_legacy_wrapper_returns_the_same_result(), chicken(), data(), _fresh_engine() (+26 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.09
Nodes (37): ask_secondary(), combine(), validate(), resolve(), install_simulation(), checker_for(), run(), _count_check() (+29 more)

### Community 177 - "guidance"
Cohesion: 0.40
Nodes (5): guidance(), block(), _upload_text(), test_no_chicken_is_never_reported_as_a_framing_problem(), test_no_chicken_blocks_capture()

### Community 178 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.12
Nodes (30): recover(), box(), fake_detector(), grid(), _recognised(), test_a_clean_standard_result_triggers_no_recovery(), test_a_failing_or_silent_ai_check_leaves_the_local_count_alone(), test_a_live_frame_too_crowded_to_verify_is_still_refused() (+22 more)

### Community 183 - "EmailService"
Cohesion: 0.10
Nodes (10): _is_production(), _send_verification_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, account(), check(), main() (+2 more)

### Community 185 - "ChickenObservation"
Cohesion: 0.13
Nodes (11): ChickenObservation, ImageQuality, Observation, ScaleReading, install_mock_providers(), observe(), good_item(), test_one_invalid_item_only_affects_that_chicken() (+3 more)

### Community 186 - "view_angle.py"
Cohesion: 0.18
Nodes (7): approved_models(), classify(), compatible_models(), _out(), test_angle_geometry_and_unknown_state(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 190 - "test_research_collection.py"
Cohesion: 0.07
Nodes (57): Base, run_migrations_offline(), AIPrediction, DetectedChicken, ResearchSample, ResearchSampleEvent, UserRole, review_research_sample() (+49 more)

### Community 191 - "object_validation.py"
Cohesion: 0.09
Nodes (21): annotate(), batch_prompt(), CandidateDecision, CandidateVerdict, context_crop(), crop_prompt(), _decision_from(), depiction_prompt() (+13 more)

### Community 194 - "re"
Cohesion: 0.13
Nodes (10): group_key(), parse_stem(), _col(), read_first_sheet(), voc_xml_to_xyxy(), get_disease_recommendation(), _hygiene_only(), _load_cache() (+2 more)

### Community 195 - "local_screen"
Cohesion: 0.50
Nodes (3): local_screen(), test_malformed_and_duplicate_boxes_are_dropped_but_overlapping_chickens_are_kept(), test_two_heavily_overlapping_real_chickens_are_not_merged()

### Community 196 - "roi.py"
Cohesion: 0.22
Nodes (4): assert_independent(), _box_xyxy(), InvalidROI, test_independent_inputs_reject_ground_truth_like_keys()

### Community 198 - "user_service.py"
Cohesion: 0.09
Nodes (14): _as_utc(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted(), test_too_long_password_rejected() (+6 more)

### Community 207 - "weight_model.py"
Cohesion: 0.13
Nodes (18): last_problems(), load_model(), predict_weight(), _unavailable(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied(), _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts() (+10 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (61): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, ChickenTable(), CropThumb(), Toggle(), EstimateNote() (+53 more)

## Knowledge Gaps
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `ai_prediction_service.py`, `.predict`, `test_final_integration.py`, `._effective_values`, `ScanParams`, `test_farm_scenes.py`, `io`, `ai_prediction_route.py`, `gemini_disease_classifier.py`, `test_measurement_status.py`, `test_scale_reading.py`, `test_upload_limits.py`, `test_fat_oil_engine.py`, `openrouter_vision.py`, `test_research_collection.py`, `test_authorization.py`, `test_assessment_completeness.py`, `save_compressed_image`, `test_pipeline_integration.py`, `validation.py`, `cv2`, `test_distance_robust.py`, `test_fat_oil_allometric.py`, `assessment_completeness.py`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `secondary_vision.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07665505226480836 - nodes in this community are weakly interconnected._
- **Why does `get()` connect `research_data.py` to `torch_reference_detector.py`, `ScanSummaryController`, `ai_prediction_route.py`, `AuthController`, `datetime`, `json`, `chicken_image_route.py`, `test_research_scripts.py`, `journal_entry_route.py`, `UserController`, `agents.py`, `typing`, `activity_log_route.py`, `analyze`, `test_authorization.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `ai_prediction_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08636363636363636 - nodes in this community are weakly interconnected._
- **Why does `analyze()` connect `analyze` to `test_segmentation.py`, `benchmark_distance_consistency.py`, `validate`, `test_secondary_vision.py`, `ScanParams`, `test_scan_photos.py`, `test_object_validation.py`, `test_verified_count.py`, `guidance`, `test_single_mode_counting.py`, `validate_detections`, `test_group_limit_and_recovery.py`, `object_validation.py`, `test_scan_cv.py`, `test_pipeline_integration.py`, `weight_model.py`, `cv2`, `test_recognition.py`, `test_automatic_pipeline.py`, `test_weak_verification.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.10105580693815988 - nodes in this community are weakly interconnected._
- **Should `pio_common.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04949698189134809 - nodes in this community are weakly interconnected._