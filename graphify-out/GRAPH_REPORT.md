# Graph Report - Poultry Scanner  (2026-12-16)

## Corpus Check
- 672 files · ~3,157,502 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: (none) 12, .csv 7, .onnx 3)

## Summary
- 5668 nodes · 15957 edges · 181 communities (165 shown, 16 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 661 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `05dcf0e9`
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
- .predict
- src/components/index.js
- chicken_image_route.py
- test_research_scripts.py
- src/components/index.js
- check_ai_providers.py
- FastAPI
- useAuth
- criteria
- health_engine.py
- test_dual_vision.py
- AIPredictionService
- args.yaml
- benchmark_distance_consistency.py
- project.yml
- benchmark_weight_models.py
- training_config.yaml
- typing
- object_validation.py
- v2_common.py
- gel_v2/training_config.yaml
- evaluate_kaggle_weight.py
- ScanParams
- ._effective_values
- evaluate_gel_models.py
- gemini_client.py
- openrouter_vision.py
- pio_v1_artifacts_from_git_HEAD/args.yaml
- psgcApi.js
- datetime
- test_ai_orchestrator.py
- test_scale_reading.py
- pio_v2/training_config.yaml
- research_collection.py
- photo_storage.py
- prepare-live-assets.mjs
- user_service.py
- UserService
- validate_detections
- UserController
- sys
- Button
- CameraCaptureModal.jsx
- .oxlintrc.json
- database.py
- oil_estimator.py
- screen_chicken
- vercel.json
- test_fat_oil_allometric.py
- Farm
- useLocalDetection.js
- providers.py
- test_assessment_completeness.py
- evaluate_unseen_fat_oil.py
- io
- test_scan_cv.py
- sync_research_dataset.py
- test_individual_assessment.py
- gemini_image_counter.py
- ResultsView.jsx
- NeuronLedger
- test_provider_failure_kind.py
- orchestrator.py
- database.py
- test_pipeline_integration.py
- test_enhanced_detection.py
- test_framing_feedback.py
- ChickenObservation
- journal_entry_route.py
- test_email_verification_session.py
- cv2
- guards
- FastAPI
- evaluate_gel_v2.py
- activity_log_route.py
- analyze
- depth.py
- test_geometry.py
- landmarks.py
- health_engine.py
- test_output_adapter.py
- pio_metrics.py
- chicken_verifier.py
- useLiveValidation.js
- accuracy.py
- export
- research_data.py
- smoke
- fit_weight_model.py
- pilot
- fat_oil_engine.py
- inits
- test_benchmark_coverage_script.py
- verificationMachine.js
- EnhancedScanFlow.jsx
- apiRequest
- test_measurement_status.py
- csv
- Farm.jsx
- ProviderConfig
- assessment_completeness.py
- json
- src/components/index.js
- fixture
- post
- test_performance.py
- yolo.js
- evaluate_health_screening.py
- test_automatic_pipeline.py
- health_observation.py
- frameQuality.js
- research_regression.py
- eligibility
- gel_v2/selection_rule.yaml
- analyze
- scripts
- guidance
- compare_weight_forms.py
- NotEligible
- perspective_evidence.py
- checkpoint_selection
- guards_on_gel_heldout_test
- ref_node_assert
- fat_oil_training.py
- smoke
- original
- export
- pio_v1
- full_training_acceptance_on_val_selection
- resources
- postprocessing_freeze
- pilot
- orchestrator.py
- decision
- test_farm_scenes.py
- eval_fixed
- sqlalchemy
- inits
- view_angle.py
- budget
- AiScan.jsx
- pilot
- test_fat_oil_engine.py
- test_verified_count.py
- types
- test_single_mode_counting.py
- test_group_limit_and_recovery.py
- EmailService
- test_research_collection.py
- weight_model.py
- extract_roi
- distance_features.py
- numpy
- scanPresentation.js
- test_distance_robust.py

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 120 edges
2. `ScanParams` - 94 edges
3. `analyze()` - 81 edges
4. `react` - 75 edges
5. `react-icons` - 69 edges
6. `ScanSession` - 64 edges
7. `Fake` - 63 edges
8. `Base` - 60 edges
9. `screen_chicken()` - 52 edges
10. `apiRequest()` - 51 edges

## Surprising Connections (you probably didn't know these)
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `test_invalid_and_expired_links_are_rejected_with_distinct_codes()` --uses--> `User`  [INFERRED]
  backend/tests/test_email_verification_session.py → backend/models/user.py
- `test_session_failure_keeps_the_account_verified()` --uses--> `User`  [INFERRED]
  backend/tests/test_email_verification_session.py → backend/models/user.py
- `run()` --indirect_call--> `c()`  [INFERRED]
  backend/scripts/check_ai_providers.py → backend/scripts/benchmark_fat_oil_architectures.py
- `ScanSessionService` --uses--> `ScanPhotoService`  [INFERRED]
  backend/services/scan_session_service.py → backend/services/scan_photo_service.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (181 total, 16 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.10
Nodes (21): ScanSummaryController, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history(), get_scan_summary_by_id() (+13 more)

### Community 3 - "pio_common.py"
Cohesion: 0.04
Nodes (52): audit_split(), cross_split_leakage(), main(), markdown(), pct(), read_image_info(), sequence_adjacency(), sha256() (+44 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.13
Nodes (15): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready() (+7 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (29): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+21 more)

### Community 6 - "routes.jsx"
Cohesion: 0.13
Nodes (32): LoadingScreen(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, AuthCard(), AuthField(), AuthLayout() (+24 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.12
Nodes (18): CircuitBreaker, classify(), Failure, Clock, Http, test_a_429_that_names_a_daily_cap_is_daily_quota_exhaustion(), test_a_429_with_a_per_minute_message_is_a_temporary_rate_limit_with_its_retry_delay(), test_a_model_level_circuit_does_not_block_the_other_models_but_a_provider_level_one_blocks_all() (+10 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.11
Nodes (24): AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production() (+16 more)

### Community 9 - "AuthController"
Cohesion: 0.14
Nodes (22): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+14 more)

### Community 10 - "Fake"
Cohesion: 0.18
Nodes (36): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+28 more)

### Community 11 - "test_object_validation.py"
Cohesion: 0.06
Nodes (75): assign_ids(), batch_prompt(), CandidateDecision, CandidateVerdict, crop_prompt(), _decision_from(), local_screen(), Outcome (+67 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.09
Nodes (31): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+23 more)

### Community 13 - ".predict"
Cohesion: 0.06
Nodes (57): DetectionService, mask_summary(), aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), _run() (+49 more)

### Community 14 - "src/components/index.js"
Cohesion: 0.06
Nodes (38): apiBlob(), Badge(), sizes, tones, ProtectedImage(), cache, useProtectedImage(), createScanSession() (+30 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.20
Nodes (9): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+1 more)

### Community 16 - "test_research_scripts.py"
Cohesion: 0.09
Nodes (29): assert_prompt_leak_free(), build_prompt(), recorded_ai_baseline(), run_live(), run_offline(), classify(), price_consistency(), test_benchmark_prompt_cannot_carry_the_label() (+21 more)

### Community 17 - "src/components/index.js"
Cohesion: 0.08
Nodes (30): react-dom@^19.2.7, ResearchAPI, EmptyState(), sizes, tones, PageHeader(), SectionHeading(), paddings (+22 more)

### Community 18 - "check_ai_providers.py"
Cohesion: 0.09
Nodes (20): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), call(), classify(), error_message(), evaluate_vision(), fmt() (+12 more)

### Community 19 - "FastAPI"
Cohesion: 0.11
Nodes (12): health_check(), ai_status(), scanner_accuracy(), get_chicken_crop_file(), get_scan_photo_file(), list_scan_photos(), _respond(), get() (+4 more)

### Community 20 - "useAuth"
Cohesion: 0.12
Nodes (22): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+14 more)

### Community 21 - "criteria"
Cohesion: 0.05
Nodes (39): baseline, chicken_category_exact_count_agreement_max_drop_points, non_chicken_category_images_with_added_detections_max, criteria, C10_downstream_contract, C1_missed_birds_1to6_images_relative_reduction_min, C2_exact_count_1to6_min_gain_points, C3_precision_max_drop (+31 more)

### Community 22 - "health_engine.py"
Cohesion: 0.10
Nodes (20): get_reportable_symptoms(), Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom (+12 more)

### Community 23 - "test_dual_vision.py"
Cohesion: 0.10
Nodes (24): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, secondary_read() (+16 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.07
Nodes (7): get_measurements(), AIPredictionService, depth_note(), test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_prompt_notes_include_depth_as_relative_only(), test_unavailable_classification_is_unknown_not_healthy()

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "benchmark_distance_consistency.py"
Cohesion: 0.09
Nodes (25): complete(), consistency(), cross_dataset(), fat_oil_propagation(), feats_from(), kaggle_configs(), frame_cons(), put() (+17 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "benchmark_weight_models.py"
Cohesion: 0.05
Nodes (32): get_orchestrator(), default_live_estimator(), dual_vision_report(), main(), _mean(), render_markdown(), summarise_live(), best_frames() (+24 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.04
Nodes (30): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+22 more)

### Community 31 - "object_validation.py"
Cohesion: 0.08
Nodes (23): _area(), overlap(), annotate(), context_crop(), depiction_prompt(), _depiction_recheck(), _jpeg(), merge_outcomes() (+15 more)

### Community 32 - "v2_common.py"
Cohesion: 0.05
Nodes (48): audit(), dhash(), hamming(), main(), read_labels(), hamming(), benchmark_hashes(), collect_domain_a() (+40 more)

### Community 33 - "gel_v2/training_config.yaml"
Cohesion: 0.05
Nodes (37): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+29 more)

### Community 34 - "evaluate_kaggle_weight.py"
Cohesion: 0.16
Nodes (13): _metrics(), evaluate(), frame_status(), local_rows(), main(), read(), spread(), absolute_percentage_error() (+5 more)

### Community 35 - "ScanParams"
Cohesion: 0.04
Nodes (80): _allowed_ids(), calibrate(), _failure(), _get_detector(), ScanParams, candidate_path(), _create_session(), detect() (+72 more)

### Community 36 - "._effective_values"
Cohesion: 0.25
Nodes (18): verified_scale(), chicken(), digital(), pred(), test_analog_dial_selected_as_approximate(), test_dependent_oil_uses_the_scale_weight_not_the_earlier_guess(), test_market_readiness_uses_the_scale_weight(), test_multiple_chickens_never_share_one_reading() (+10 more)

### Community 37 - "evaluate_gel_models.py"
Cohesion: 0.14
Nodes (18): bucket_of(), dhash256(), draw(), DSU, failure_categories(), load_gt(), main(), make_params() (+10 more)

### Community 38 - "gemini_client.py"
Cohesion: 0.14
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 39 - "openrouter_vision.py"
Cohesion: 0.08
Nodes (26): guarded(), test_named_disease_requires_confirmed_visible_signs(), test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), fail_gemini(), fail_router(), _apply_healthy_confidence_floor(), _cannot_assess_result() (+18 more)

### Community 40 - "pio_v1_artifacts_from_git_HEAD/args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 41 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 42 - "datetime"
Cohesion: 0.13
Nodes (16): _session_response(), _set_session_cookie(), NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id() (+8 more)

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "test_scale_reading.py"
Cohesion: 0.11
Nodes (30): SceneContext, _capacity_value(), _interpret_analog_dial(), interpret_scale_display(), _number(), scene_report(), analog(), _attach() (+22 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "research_collection.py"
Cohesion: 0.09
Nodes (22): ResearchSample, import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), review_research_sample(), review_scan_samples(), SampleReview (+14 more)

### Community 47 - "photo_storage.py"
Cohesion: 0.15
Nodes (16): main(), test_durable_storage_is_off_without_credentials(), _cloudinary(), dimensions(), _download(), durable_enabled(), exists_locally(), local_path() (+8 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "user_service.py"
Cohesion: 0.10
Nodes (13): _as_utc(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted(), test_too_long_password_rejected() (+5 more)

### Community 50 - "UserService"
Cohesion: 0.12
Nodes (10): User, _hash_token(), UserService, env(), make_user(), test_a_new_link_replaces_the_old_one(), test_simultaneous_verification_has_exactly_one_winner(), test_resend_cooldown() (+2 more)

### Community 51 - "validate_detections"
Cohesion: 0.18
Nodes (18): _area(), _clip(), flock_region(), _framing_status(), _inter(), validate_detections(), box(), grid() (+10 more)

### Community 52 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "sys"
Cohesion: 0.07
Nodes (22): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), group_bootstrap_ci(), load_slices(), main() (+14 more)

### Community 54 - "Button"
Cohesion: 0.06
Nodes (38): Button(), buttonStyles(), sizes, variants, ModalShell(), Notice(), TextField(), AppModal() (+30 more)

### Community 55 - "CameraCaptureModal.jsx"
Cohesion: 0.15
Nodes (18): CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+10 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "database.py"
Cohesion: 0.08
Nodes (16): AIPredictionController, DetectionController, get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), count_chickens(), BatchPredictionResponseSchema (+8 more)

### Community 58 - "oil_estimator.py"
Cohesion: 0.12
Nodes (21): fit(), grouped_cv(), load(), main(), last_problems(), load_model(), model_problems(), oil_yield_percent() (+13 more)

### Community 59 - "screen_chicken"
Cohesion: 0.21
Nodes (21): screen_chicken(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate(), test_hidden_regions_are_never_classified_healthy() (+13 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.08
Nodes (32): allometric_problems(), test_a_weight_outside_every_supported_range_is_withheld_with_a_specific_reason_never_invented(), test_every_supported_weight_gets_fat_oil_volume_and_a_valid_yield(), est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_artifacts_separate_observed_and_experimental_ranges_and_are_not_approved() (+24 more)

### Community 63 - "Farm"
Cohesion: 0.15
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.10
Nodes (35): box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), cfg, ev() (+27 more)

### Community 65 - "providers.py"
Cohesion: 0.06
Nodes (16): make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _daily_quota(), _data_url(), ProviderError, extract_cloudflare_text() (+8 more)

### Community 66 - "test_assessment_completeness.py"
Cohesion: 0.10
Nodes (25): ch(), chicken(), full(), _no_network(), _scan(), seg(), test_a_complete_chicken_is_complete_and_has_no_action(), test_a_fully_complete_scan_is_reported_complete() (+17 more)

### Community 67 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 68 - "io"
Cohesion: 0.08
Nodes (19): ScanStatus, mark_scale_applied(), healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe() (+11 more)

### Community 69 - "test_scan_cv.py"
Cohesion: 0.17
Nodes (21): extract_features(), box(), _client(), _jpeg(), status(), test_blur_and_darkness_detected(), test_box_extending_past_frame_is_partial(), test_cm_features_use_calibrated_scale() (+13 more)

### Community 70 - "sync_research_dataset.py"
Cohesion: 0.11
Nodes (23): approved_research_csv(), fetch_api(), fetch_db(), main(), sync_from_text(), SyncError, validate_csv(), write_atomic() (+15 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.11
Nodes (25): assess_verified_chicken(), ChickenContext, _eligible_for_weight(), finalize_isolated(), IndependentAssessment, retry_missing_observations(), chick(), _ctx() (+17 more)

### Community 72 - "gemini_image_counter.py"
Cohesion: 0.11
Nodes (11): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+3 more)

### Community 73 - "ResultsView.jsx"
Cohesion: 0.10
Nodes (24): Segmented(), AccuracyNotice(), CameraDetectionOverlay(), ResultsView(), METHODS, ScanMethodSelector(), ScanModeSelector(), PHASE_LABELS (+16 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "test_provider_failure_kind.py"
Cohesion: 0.16
Nodes (11): failure_kind(), ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage() (+3 more)

### Community 76 - "orchestrator.py"
Cohesion: 0.16
Nodes (4): Orchestrator, ScanBudget, TaskResult, test_request_budget_is_exact_under_concurrent_reservation()

### Community 77 - "database.py"
Cohesion: 0.09
Nodes (11): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _resolve_ssl_ca_path(), get_current_user_id(), optional_user_id(), BoundingBox, ChickenDetection (+3 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.10
Nodes (28): enrich_detections(), assess(), hints(), mask_data(), _quality_reason(), small_frame_allowed(), weight_basis(), chicken() (+20 more)

### Community 79 - "test_enhanced_detection.py"
Cohesion: 0.13
Nodes (16): tile_grid(), display_box(), b(), test_display_box_is_padded_clamped_and_leaves_original_untouched(), test_enhance_only_when_large_and_small_or_empty(), test_merge_removes_duplicates_but_keeps_close_neighbours(), test_padding_does_not_push_into_a_neighbour(), test_single_mode_never_tiles() (+8 more)

### Community 80 - "test_framing_feedback.py"
Cohesion: 0.31
Nodes (13): box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther(), test_far_chicken_says_closer_with_upload_wording(), test_framing_thresholds_are_configurable(), test_guidance_carries_the_specific_problem_not_a_generic_one() (+5 more)

### Community 81 - "ChickenObservation"
Cohesion: 0.20
Nodes (4): ChickenObservation, ImageQuality, Observation, ScaleReading

### Community 82 - "journal_entry_route.py"
Cohesion: 0.17
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 83 - "test_email_verification_session.py"
Cohesion: 0.11
Nodes (4): EmailNotVerifiedError, EmailVerificationError, test_invalid_and_expired_links_are_rejected_with_distinct_codes(), test_session_failure_keeps_the_account_verified()

### Community 84 - "cv2"
Cohesion: 0.08
Nodes (29): inside_fraction(), main(), iou(), main(), main(), run(), count_inside(), groups() (+21 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "FastAPI"
Cohesion: 0.10
Nodes (8): _build_alembic_config(), ensure_migrated(), lifespan(), _log_model_status(), _maybe_warm_detector(), warm(), PublicStaticFiles, unhandled_exception_handler()

### Community 87 - "evaluate_gel_v2.py"
Cohesion: 0.05
Nodes (48): arr(), base_boxes(), boot_diff(), build_rows(), cluster_id(), complementarity(), diag_guard(), evaluate() (+40 more)

### Community 88 - "activity_log_route.py"
Cohesion: 0.18
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 89 - "analyze"
Cohesion: 0.06
Nodes (35): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), _crop_score(), recognise() (+27 more)

### Community 90 - "depth.py"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.19
Nodes (13): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), _valid_box(), run(), _validate(), seg() (+5 more)

### Community 95 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 96 - "health_engine.py"
Cohesion: 0.10
Nodes (14): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), summarize_screening(), _unavailable() (+6 more)

### Community 97 - "test_output_adapter.py"
Cohesion: 0.17
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 98 - "pio_metrics.py"
Cohesion: 0.13
Nodes (16): average_precision(), counting_by_actual(), counting_metrics(), detection_metrics(), iou_matrix(), match(), over_limit_detection(), box() (+8 more)

### Community 99 - "chicken_verifier.py"
Cohesion: 0.07
Nodes (19): CircuitOpen, SingleFlight, test_verifier_parses_answers_and_ignores_garbage(), test_identical_concurrent_questions_are_asked_once(), test_parse_handles_fences_and_garbage(), _ask_models(), ask_objects(), ask() (+11 more)

### Community 100 - "useLiveValidation.js"
Cohesion: 0.21
Nodes (14): validateScanImage(), frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance() (+6 more)

### Community 101 - "accuracy.py"
Cohesion: 0.18
Nodes (9): main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), test_percentage_error_helper_and_oil_yield_are_separate_quantities(), test_evaluation_script_reports_methods_and_distance_consistency() (+1 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "research_data.py"
Cohesion: 0.18
Nodes (12): export_measurements(), measured_yield_or_none(), export_rows(), import_csv(), _num(), _owned_chickens(), parse_row(), RowError (+4 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "fit_weight_model.py"
Cohesion: 0.20
Nodes (12): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+4 more)

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "fat_oil_engine.py"
Cohesion: 0.07
Nodes (35): artifact_problems(), consistency_problems(), enabled(), _estimate(), estimate_fat_oil(), experimental_range(), extrapolation_enabled(), _finish() (+27 more)

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "test_benchmark_coverage_script.py"
Cohesion: 0.21
Nodes (6): Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out(), test_rate_limit_alone_does_not_count_as_exhausted()

### Community 111 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 112 - "EnhancedScanFlow.jsx"
Cohesion: 0.31
Nodes (12): EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame(), currentStep(), enhancedAllowed(), initialState(), retake() (+4 more)

### Community 113 - "apiRequest"
Cohesion: 0.11
Nodes (28): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+20 more)

### Community 114 - "test_measurement_status.py"
Cohesion: 0.09
Nodes (31): oil_status(), _reason(), validation_reason_code(), weight_status(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), one() (+23 more)

### Community 115 - "csv"
Cohesion: 0.05
Nodes (50): collect(), finalize_rows(), main(), sha256_file(), split_for(), suggestions_from_audits(), convert(), main() (+42 more)

### Community 116 - "Farm.jsx"
Cohesion: 0.10
Nodes (22): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+14 more)

### Community 117 - "ProviderConfig"
Cohesion: 0.19
Nodes (8): bench_pipe(), _fake_world(), det(), fake_analyze(), fake_gemini(), make_obs(), main(), trace_one()

### Community 118 - "assessment_completeness.py"
Cohesion: 0.22
Nodes (11): assess_chicken(), _codes(), has_fat(), has_health(), has_oil(), has_weight(), _num(), _pct() (+3 more)

### Community 119 - "json"
Cohesion: 0.03
Nodes (64): _flag(), audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook() (+56 more)

### Community 120 - "src/components/index.js"
Cohesion: 0.09
Nodes (25): NotificationAPI, AppLayout(), readCollapsed(), BottomNav(), ContactSupportContent(), FeedbackModal(), Footer(), InfoModal() (+17 more)

### Community 121 - "fixture"
Cohesion: 0.14
Nodes (11): reset_cache(), _deterministic_extrapolation_setting(), _fresh_circuit_breaker(), _env(), candidate_env(), _default_env(), data(), _env() (+3 more)

### Community 122 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 123 - "test_performance.py"
Cohesion: 0.13
Nodes (14): _csv(), _env(), _flag(), _int(), load_settings(), ProviderConfig, Settings, __init__() (+6 more)

### Community 124 - "yolo.js"
Cohesion: 0.42
Nodes (6): detect(), decodeOutput(), filterFalseBoxes(), nms(), overlapShare(), rgbaToTensor()

### Community 125 - "evaluate_health_screening.py"
Cohesion: 0.24
Nodes (7): main(), _market_accuracy(), _mean(), classification_metrics(), test_classification_metrics_counts_inconclusive_separately(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems()

### Community 126 - "test_automatic_pipeline.py"
Cohesion: 0.31
Nodes (6): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), env()

### Community 130 - "health_observation.py"
Cohesion: 0.09
Nodes (18): map_bounded(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom() (+10 more)

### Community 132 - "frameQuality.js"
Cohesion: 0.29
Nodes (8): ANALYSIS_WIDTH, captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 133 - "research_regression.py"
Cohesion: 0.14
Nodes (19): fit_apply(), build(), assert_no_leakage(), _design(), _fit_ridge(), _inner_alpha(), loo_evaluate(), _predict() (+11 more)

### Community 134 - "eligibility"
Cohesion: 0.22
Nodes (6): _ai_estimate(), eligibility(), _features(), _screening(), test_optional_depth_calibration_landmarks_are_not_required(), test_other_eligibility_failures()

### Community 137 - "gel_v2/selection_rule.yaml"
Cohesion: 0.18
Nodes (10): claims_limit, data_never_used_for_selection_or_tuning, data_used_for_selection, development_targets_not_guaranteed, guards_on_pio_test, exact_count_1to6_max_drop_vs_pio_v1, f1_max_drop_vs_pio_v1, status (+2 more)

### Community 138 - "analyze"
Cohesion: 0.04
Nodes (50): get_scan_params(), validate_scan_image(), _validation_capacity(), _coerce(), load_params(), analyze(), drop_weak_when_confident(), group_limit() (+42 more)

### Community 139 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, lint, prebuild, predev, prepare:live, preview (+1 more)

### Community 140 - "guidance"
Cohesion: 0.29
Nodes (7): guidance(), block(), _upload_text(), test_no_chicken_is_never_reported_as_a_framing_problem(), _det(), test_no_chicken_blocks_capture(), test_single_mode_rejects_multiple_and_recommends_multi_scan()

### Community 141 - "compare_weight_forms.py"
Cohesion: 0.32
Nodes (6): cv(), main(), metrics(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_one_request_per_photo_cached_and_failures_not_cached()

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

### Community 150 - "fat_oil_training.py"
Cohesion: 0.07
Nodes (25): _fit_allometric(), main(), _write(), individual_yield_pct(), oil_mass_from_yield(), oil_volume_ml(), truncate_weight_kg(), build_allometric_artifact() (+17 more)

### Community 151 - "smoke"
Cohesion: 0.25
Nodes (8): smoke, batch, close_mosaic, epochs, fraction, patience, save_period, workers

### Community 152 - "original"
Cohesion: 0.29
Nodes (7): baselines_on_val_selection, original, empty_images_with_detection, exact_count_1to6, f1, precision, recall

### Community 153 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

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

### Community 160 - "orchestrator.py"
Cohesion: 0.06
Nodes (15): extract_json(), build_providers(), _utcnow(), _env_float(), runtime(), main(), detect(), DetectorUnavailable (+7 more)

### Community 162 - "decision"
Cohesion: 0.50
Nodes (4): decision, APPROVED_FOR_FURTHER_VALIDATION, EXPERIMENTAL_LIMITED_DOMAIN_IMPROVEMENT, REJECTED

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 164 - "eval_fixed"
Cohesion: 0.50
Nodes (4): eval_fixed, conf, iou, match_iou

### Community 165 - "sqlalchemy"
Cohesion: 0.05
Nodes (51): Base, run_migrations_offline(), AIPrediction, ChickenImage, ImageType, DetectedChicken, Farm, ScanPhoto (+43 more)

### Community 166 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 167 - "view_angle.py"
Cohesion: 0.18
Nodes (8): approved_models(), classify(), compatible_models(), _out(), distance_set(), test_angle_geometry_and_unknown_state(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 169 - "budget"
Cohesion: 0.67
Nodes (3): budget, gpu_hours, stop_margin_epochs

### Community 170 - "AiScan.jsx"
Cohesion: 0.12
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+8 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (32): ai_weight_enabled(), recover_missing_fat_oil(), parse_record(), record_of(), estimate_oil(), signals_from(), test_oil_survives_when_health_is_unavailable(), chicken() (+24 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.06
Nodes (45): ask_secondary(), combine(), validate(), resolve(), estimate_requests(), install_simulation(), load_done(), main() (+37 more)

### Community 177 - "types"
Cohesion: 0.57
Nodes (5): chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental(), test_strict_mode_does_not_affect_measured_or_regression_weights(), test_strict_mode_reports_weight_unavailable_not_an_ai_guess()

### Community 178 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.11
Nodes (31): verify_group_count(), recover(), box(), fake_detector(), grid(), _recognised(), test_a_clean_standard_result_triggers_no_recovery(), test_a_failing_or_silent_ai_check_leaves_the_local_count_alone() (+23 more)

### Community 183 - "EmailService"
Cohesion: 0.11
Nodes (9): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), FeedbackController, submit_feedback(), FeedbackSchema, app_url() (+1 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.20
Nodes (28): ResearchSampleEvent, approved_rows(), _latest_prediction(), review(), sync(), add_chicken(), db(), only() (+20 more)

### Community 207 - "weight_model.py"
Cohesion: 0.13
Nodes (16): last_problems(), load_model(), predict_weight(), _unavailable(), model_diagnostics(), estimate_weight(), test_no_top_view_candidate_is_registered_as_the_active_weight_model(), test_model_diagnostics_report_the_missing_weight_model_without_secrets() (+8 more)

### Community 208 - "extract_roi"
Cohesion: 0.11
Nodes (19): contour_mask(), _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi() (+11 more)

### Community 213 - "distance_features.py"
Cohesion: 0.16
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), stability(), test_calibrated_features_only_with_valid_calibration(), test_relative_depth_is_never_metric() (+1 more)

### Community 227 - "numpy"
Cohesion: 0.05
Nodes (56): blank_display(), crop_display(), display_region(), find_lcd_fields(), agg(), bucket(), by_group(), cluster_bootstrap() (+48 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (56): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb(), OilText() (+48 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.09
Nodes (18): assert_independent(), assess(), _result(), select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_angle_advice_only_when_the_angle_is_known(), test_approved_angle_model_and_experimental_flag_ordering() (+10 more)

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `analyze`, `.predict`, `test_farm_scenes.py`, `._effective_values`, `sqlalchemy`, `gemini_client.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `types`, `database.py`, `test_fat_oil_allometric.py`, `test_assessment_completeness.py`, `io`, `database.py`, `test_pipeline_integration.py`, `test_enhanced_detection.py`, `test_distance_robust.py`, `test_measurement_status.py`, `ProviderConfig`, `assessment_completeness.py`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11092436974789915 - nodes in this community are weakly interconnected._
- **Why does `ScanParams` connect `ScanParams` to `analyze`, `test_object_validation.py`, `object_validation.py`, `orchestrator.py`, `test_farm_scenes.py`, `evaluate_gel_models.py`, `test_verified_count.py`, `test_single_mode_counting.py`, `validate_detections`, `test_group_limit_and_recovery.py`, `sys`, `test_scan_cv.py`, `test_enhanced_detection.py`, `test_framing_feedback.py`, `cv2`, `analyze`, `test_measurement_status.py`, `csv`, `json`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `User` connect `UserService` to `test_assessment_completeness.py`, `io`, `sqlalchemy`, `gemini_client.py`, `test_abstract_email_service.py`, `analyze`, `test_object_validation.py`, `.predict`, `user_service.py`, `test_email_verification_session.py`, `test_research_collection.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.10352941176470588 - nodes in this community are weakly interconnected._