# Graph Report - Poultry Scanner  (2026-12-16)

## Corpus Check
- 687 files · ~3,178,847 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: (none) 12, .csv 7, .onnx 3)

## Summary
- 5930 nodes · 16797 edges · 200 communities (177 shown, 23 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 683 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f01b1b96`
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
- cv2
- frontend/package.json
- .predict
- ScanPhotoPreview.jsx
- chicken_image_route.py
- user_service.py
- src/components/index.js
- test_research_scripts.py
- test_final_integration.py
- useAuth
- criteria
- agents.py
- test_secondary_vision.py
- AIPredictionService
- args.yaml
- FarmList.jsx
- project.yml
- pipeline.py
- training_config.yaml
- typing
- extract_roi
- v2_common.py
- gel_v2/training_config.yaml
- get_orchestrator
- ScanParams
- FastAPI
- farm_route.py
- gemini_client.py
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
- sys
- photo_storage.py
- .oxlintrc.json
- model_registry.py
- regression_metrics
- screen_chicken
- vercel.json
- test_enhanced_scan.py
- BottomNav.jsx
- useLocalDetection.js
- providers.py
- test_assessment_completeness.py
- distance_features.py
- io
- test_scan_cv.py
- evaluate_unseen_fat_oil.py
- test_individual_assessment.py
- gemini_image_counter.py
- ResultsView.jsx
- NeuronLedger
- pytest
- ai_prediction_route.py
- ScanBudget
- test_pipeline_integration.py
- test_enhanced_detection.py
- test_framing_feedback.py
- assess
- journal_entry_route.py
- fit_weight_model.py
- fat_oil_training.py
- guards
- numpy
- evaluate_gel_v2.py
- activity_log_route.py
- test_recognition.py
- depth.py
- analyze_gel_v2.py
- test_geometry.py
- landmarks.py
- health_engine.py
- test_output_adapter.py
- research_collection.py
- chicken_verifier.py
- useLiveValidation.js
- json
- export
- weight_evidence.py
- smoke
- test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest
- pilot
- fat_oil_engine.py
- inits
- assessment_trace.py
- CameraCaptureModal.jsx
- test_adaptive_visibility.py
- apiRequest
- test_measurement_status.py
- loo_evaluate
- Farm.jsx
- test_dual_vision.py
- assessment_completeness.py
- test_distance_robust.py
- calibrate
- fixture
- post
- test_automatic_pipeline.py
- yolo.js
- pytest
- test_weak_verification.py
- review_scan
- health_observation.py
- frameQuality.js
- test_smartphone_benchmark.py
- UnionFind
- gel_v2/selection_rule.yaml
- analyze
- view_angle.py
- scale_reader.py
- EnhancedScanFlow.jsx
- re
- perspective_evidence.py
- checkpoint_selection
- guards_on_gel_heldout_test
- ref_node_assert
- check_ai_providers.py
- test_benchmark_coverage_script.py
- pydantic
- smoke
- original
- export
- chicken_verifier.py
- pio_v1
- full_training_acceptance_on_val_selection
- resources
- postprocessing_freeze
- pilot
- threading
- e2e_scan.py
- decision
- test_farm_scenes.py
- eval_fixed
- ai_prediction_service.py
- inits
- benchmark_fat_oil_architectures.py
- test_group_assessment_readiness.py
- budget
- AiScan.jsx
- pilot
- ResearchSample
- test_object_validation.py
- test_fat_oil_engine.py
- test_verified_count.py
- fat_oil_science.py
- test_single_mode_counting.py
- report_fat_oil_validation.py
- test_group_limit_and_recovery.py
- trace_group_assessment.py
- EmailService
- ChickenObservation
- benchmark_assessment_coverage.py
- assert_prompt_leak_free
- build_components
- find_candidates
- test_research_collection.py
- ask_secondary
- ProviderConfig
- main
- test_scan_integrity.py
- dhash
- price_consistency
- weight_model.py
- scanPresentation.js

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 121 edges
2. `ScanParams` - 109 edges
3. `analyze()` - 94 edges
4. `react` - 74 edges
5. `react-icons` - 68 edges
6. `ScanSession` - 64 edges
7. `Fake` - 63 edges
8. `Base` - 60 edges
9. `load_params()` - 55 edges
10. `screen_chicken()` - 52 edges

## Surprising Connections (you probably didn't know these)
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `test_scan_summaries_are_owner_scoped()` --uses--> `ScanSummary`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_summary.py
- `test_single_mode_never_tiles()` --calls--> `analyze()`  [EXTRACTED]
  backend/tests/test_enhanced_detection.py → backend/scan_cv/pipeline.py
- `test_vision_answer_is_never_requested_for_an_unusable_photo()` --calls--> `analyze()`  [EXTRACTED]
  backend/tests/test_recognition.py → backend/scan_cv/pipeline.py
- `test_pipeline_runs_end_to_end_on_blank_image_without_inventing_chickens()` --calls--> `analyze()`  [EXTRACTED]
  backend/tests/test_scan_cv.py → backend/scan_cv/pipeline.py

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

## Communities (200 total, 23 thin omitted)

### Community 0 - "secondary_vision.py"
Cohesion: 0.07
Nodes (22): build_prompt(), DailyBudget, default_format(), encode_scene(), _env(), _flag(), _json_object(), load_config() (+14 more)

### Community 1 - "scan_session_service.py"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.10
Nodes (23): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+15 more)

### Community 3 - "pio_common.py"
Cohesion: 0.05
Nodes (51): audit_split(), cross_split_leakage(), main(), markdown(), pct(), read_image_info(), sequence_adjacency(), sha256() (+43 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.13
Nodes (15): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready() (+7 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (30): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+22 more)

### Community 6 - "routes.jsx"
Cohesion: 0.11
Nodes (40): ContactSupportContent(), FeedbackModal(), Footer(), InfoModal(), LoadingScreen(), PrivacyPolicyContent(), TermsOfServiceContent(), HomeRedirect() (+32 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.12
Nodes (18): CircuitBreaker, classify(), Failure, Clock, Http, test_a_429_that_names_a_daily_cap_is_daily_quota_exhaustion(), test_a_429_with_a_per_minute_message_is_a_temporary_rate_limit_with_its_retry_delay(), test_a_model_level_circuit_does_not_block_the_other_models_but_a_provider_level_one_blocks_all() (+10 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.10
Nodes (25): RegisterUserSchema, AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get() (+17 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (25): AuthController, _session_response(), _set_session_cookie(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login(), login() (+17 more)

### Community 10 - "Fake"
Cohesion: 0.17
Nodes (36): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+28 more)

### Community 11 - "cv2"
Cohesion: 0.09
Nodes (23): inside_fraction(), main(), audit(), dhash(), hamming(), read_labels(), iou(), main() (+15 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.05
Nodes (46): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+38 more)

### Community 13 - ".predict"
Cohesion: 0.10
Nodes (36): bench_pipe(), DetectionService, mask_summary(), rejection_message(), test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_quick_scan_is_labelled_and_uses_features_when_the_outline_is_reliable(), test_retaking_the_top_photo_replaces_only_that_photo(), test_side_plus_top_gives_one_chicken_with_both_views_and_one_vision_request() (+28 more)

### Community 14 - "ScanPhotoPreview.jsx"
Cohesion: 0.06
Nodes (34): Badge(), sizes, tones, detectionToNorm(), createScanSession(), deleteScanSession(), getScanSessionById(), getScanSessionsByFarm() (+26 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.14
Nodes (11): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+3 more)

### Community 16 - "user_service.py"
Cohesion: 0.09
Nodes (14): _as_utc(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted(), test_too_long_password_rejected() (+6 more)

### Community 17 - "src/components/index.js"
Cohesion: 0.06
Nodes (42): Button(), buttonStyles(), sizes, variants, EmptyState(), ModalShell(), sizes, Notice() (+34 more)

### Community 18 - "test_research_scripts.py"
Cohesion: 0.09
Nodes (36): main(), _mean(), recorded_ai_baseline(), render_markdown(), run_live(), run_offline(), summarise_live(), classify() (+28 more)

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
Cohesion: 0.08
Nodes (51): accepted_outcome(), answer(), box(), cand(), cfg(), localizer_returning(), ok_send(), send() (+43 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.06
Nodes (39): ai_weight_enabled(), AIPredictionService, recover_missing_fat_oil(), public_record(), record_of(), verified_scale(), chicken(), pred() (+31 more)

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "FarmList.jsx"
Cohesion: 0.10
Nodes (26): ResearchAPI, PageHeader(), SectionHeading(), paddings, radii, Surface(), tones, ResearchApproval() (+18 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "pipeline.py"
Cohesion: 0.03
Nodes (67): _coerce(), load_params(), _area(), overlap(), _flag(), annotate(), context_crop(), _crop_score() (+59 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.04
Nodes (30): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+22 more)

### Community 31 - "extract_roi"
Cohesion: 0.13
Nodes (16): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+8 more)

### Community 32 - "v2_common.py"
Cohesion: 0.05
Nodes (52): main(), measure(), photos_of(), load_slices(), benchmark_hashes(), collect_domain_a(), collect_external(), main() (+44 more)

### Community 33 - "gel_v2/training_config.yaml"
Cohesion: 0.05
Nodes (37): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+29 more)

### Community 34 - "get_orchestrator"
Cohesion: 0.11
Nodes (17): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, get_orchestrator() (+9 more)

### Community 35 - "ScanParams"
Cohesion: 0.03
Nodes (88): ScanParams, candidate_path(), _create_session(), detect(), detect_tiled(), DetectorUnavailable, enhance(), filter_false_positives() (+80 more)

### Community 36 - "FastAPI"
Cohesion: 0.05
Nodes (29): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status() (+21 more)

### Community 37 - "farm_route.py"
Cohesion: 0.15
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 38 - "gemini_client.py"
Cohesion: 0.11
Nodes (15): test_partial_or_malformed_batch_is_rejected(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights() (+7 more)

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
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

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

### Community 53 - "sys"
Cohesion: 0.12
Nodes (21): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), group_bootstrap_ci(), main(), summarise_slice() (+13 more)

### Community 54 - "photo_storage.py"
Cohesion: 0.15
Nodes (16): main(), test_durable_storage_is_off_without_credentials(), _cloudinary(), dimensions(), _download(), durable_enabled(), exists_locally(), local_path() (+8 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "model_registry.py"
Cohesion: 0.35
Nodes (9): approve(), listing(), main(), _paths(), _read(), rollback(), test_an_unsupported_candidate_cannot_be_approved(), test_candidate_approval_archives_the_previous_model_and_rollback_restores_it() (+1 more)

### Community 58 - "regression_metrics"
Cohesion: 0.14
Nodes (15): _metrics(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), absolute_percentage_error(), _pairs() (+7 more)

### Community 59 - "screen_chicken"
Cohesion: 0.13
Nodes (30): ChickenObservation, install_mock_providers(), observe(), screen_chicken(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), good_item() (+22 more)

### Community 61 - "test_enhanced_scan.py"
Cohesion: 0.17
Nodes (11): aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other(), test_centimetres_use_each_photos_own_scale_never_the_other_photos() (+3 more)

### Community 63 - "BottomNav.jsx"
Cohesion: 0.17
Nodes (13): NotificationAPI, AppLayout(), readCollapsed(), BottomNav(), NotificationsMenu(), timeAgo(), ProfileMenu(), BrandMark() (+5 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.10
Nodes (35): box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), cfg, ev() (+27 more)

### Community 65 - "providers.py"
Cohesion: 0.07
Nodes (18): build_providers(), make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _daily_quota(), _data_url(), ProviderError (+10 more)

### Community 66 - "test_assessment_completeness.py"
Cohesion: 0.10
Nodes (26): ch(), chicken(), full(), _no_network(), _run(), _scan(), seg(), test_a_complete_chicken_is_complete_and_has_no_action() (+18 more)

### Community 67 - "distance_features.py"
Cohesion: 0.15
Nodes (10): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), stability(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling() (+2 more)

### Community 68 - "io"
Cohesion: 0.10
Nodes (8): DetectionController, save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), should_tile(), split_into_tiles(), derived_jpeg()

### Community 69 - "test_scan_cv.py"
Cohesion: 0.15
Nodes (23): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_blur_and_darkness_detected(), test_box_extending_past_frame_is_partial() (+15 more)

### Community 70 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.10
Nodes (26): legacy_disease_label(), assess_verified_chicken(), ChickenContext, _eligible_for_weight(), finalize_isolated(), IndependentAssessment, retry_missing_observations(), chick() (+18 more)

### Community 72 - "gemini_image_counter.py"
Cohesion: 0.09
Nodes (15): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _ask_models(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError (+7 more)

### Community 73 - "ResultsView.jsx"
Cohesion: 0.11
Nodes (19): Segmented(), CameraDetectionOverlay(), ResultsView(), METHODS, ScanMethodSelector(), ScanModeSelector(), ScanValidationSummary(), boxToRect() (+11 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.17
Nodes (6): NeuronLedger, _utcnow(), Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "pytest"
Cohesion: 0.12
Nodes (18): average_precision(), counting_by_actual(), counting_metrics(), detection_metrics(), iou_matrix(), match(), over_limit_detection(), test_invalid_measurement_rejected() (+10 more)

### Community 76 - "ai_prediction_route.py"
Cohesion: 0.12
Nodes (13): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), count_chickens(), BatchPredictionResponseSchema (+5 more)

### Community 77 - "ScanBudget"
Cohesion: 0.11
Nodes (9): extract_json(), Orchestrator, ScanBudget, TaskResult, default_live_estimator(), run(), _validate(), test_extract_json_handles_fences_and_prose() (+1 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.16
Nodes (24): enrich_detections(), assess(), chicken(), det(), _dv_orch(), seg(), test_ai_estimate_is_designated_by_its_support(), test_contour_mask_covers_the_polygon() (+16 more)

### Community 79 - "test_enhanced_detection.py"
Cohesion: 0.17
Nodes (11): display_box(), _inter(), b(), test_display_box_is_padded_clamped_and_leaves_original_untouched(), test_padding_does_not_push_into_a_neighbour(), test_tile_boxes_map_to_image_coordinates_and_sliced_birds_are_dropped(), fake_post(), test_tiny_birds_are_count_only_and_not_health_eligible() (+3 more)

### Community 80 - "test_framing_feedback.py"
Cohesion: 0.20
Nodes (18): guidance(), block(), _upload_text(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther() (+10 more)

### Community 81 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 82 - "journal_entry_route.py"
Cohesion: 0.17
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 83 - "fit_weight_model.py"
Cohesion: 0.20
Nodes (12): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+4 more)

### Community 84 - "fat_oil_training.py"
Cohesion: 0.12
Nodes (16): oil_volume_ml(), build_allometric_artifact(), build_artifact(), fit_allometric(), fit_interp(), fit_ols(), fit_origin(), fit_ridge() (+8 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "numpy"
Cohesion: 0.08
Nodes (30): blank_display(), crop_display(), display_region(), find_lcd_fields(), main(), metrics(), cv_predict(), grouped_folds() (+22 more)

### Community 87 - "evaluate_gel_v2.py"
Cohesion: 0.05
Nodes (48): arr(), base_boxes(), boot_diff(), build_rows(), cluster_id(), complementarity(), diag_guard(), evaluate() (+40 more)

### Community 88 - "activity_log_route.py"
Cohesion: 0.18
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 89 - "test_recognition.py"
Cohesion: 0.07
Nodes (31): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), recognise(), Evidence (+23 more)

### Community 90 - "depth.py"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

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
Cohesion: 0.11
Nodes (13): ObservationStatus, ScreeningStatus, Visibility, _region_findings(), _report(), summarize_screening(), _unavailable(), determine_status() (+5 more)

### Community 97 - "test_output_adapter.py"
Cohesion: 0.17
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 98 - "research_collection.py"
Cohesion: 0.14
Nodes (9): _ai_estimate(), _apply(), eligibility(), _features(), _latest_prediction(), NotEligible, _safe(), _screening() (+1 more)

### Community 99 - "chicken_verifier.py"
Cohesion: 0.20
Nodes (10): ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage(), test_the_diagnostic_export_drops_raw_response_bodies() (+2 more)

### Community 100 - "useLiveValidation.js"
Cohesion: 0.21
Nodes (14): validateScanImage(), frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance() (+6 more)

### Community 101 - "json"
Cohesion: 0.03
Nodes (65): main(), main(), main(), run(), dual_vision_report(), main(), notebook_labels(), summary() (+57 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "weight_evidence.py"
Cohesion: 0.11
Nodes (8): validation_reason_code(), depth_note(), hints(), mask_data(), _quality_reason(), small_frame_allowed(), _wanted(), weight_basis()

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "fat_oil_engine.py"
Cohesion: 0.04
Nodes (72): fat_oil_propagation(), allometric_problems(), artifact_problems(), consistency_problems(), _estimate(), estimate_fat_oil(), experimental_range(), extrapolation_enabled() (+64 more)

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 111 - "CameraCaptureModal.jsx"
Cohesion: 0.15
Nodes (18): CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+10 more)

### Community 112 - "test_adaptive_visibility.py"
Cohesion: 0.26
Nodes (16): box(), run(), test_a_bird_in_a_corner_touches_two_borders_and_is_insufficient(), test_a_bird_just_outside_the_edge_margin_is_not_edge_contact(), test_a_bird_touching_one_edge_proceeds_to_approximate_assessment(), test_a_confident_threshold_is_unchanged_a_weak_edge_box_is_still_low_confidence(), test_a_fully_visible_chicken_is_level_full_and_geometry_eligible(), test_a_genuinely_tiny_bird_is_count_only_whatever_its_position() (+8 more)

### Community 113 - "apiRequest"
Cohesion: 0.08
Nodes (32): apiBlob(), apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+24 more)

### Community 114 - "test_measurement_status.py"
Cohesion: 0.25
Nodes (11): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+3 more)

### Community 115 - "loo_evaluate"
Cohesion: 0.21
Nodes (13): assert_no_leakage(), loo_evaluate(), test_feature_names_cannot_carry_the_target_or_scale_evidence(), _rows(), test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not(), test_grouped_validation_keeps_one_chickens_photos_together(), test_held_out_prediction_never_depends_on_its_own_label(), test_label_unit_conversion() (+5 more)

### Community 116 - "Farm.jsx"
Cohesion: 0.12
Nodes (22): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+14 more)

### Community 117 - "test_dual_vision.py"
Cohesion: 0.16
Nodes (19): _csv(), _env(), _flag(), _int(), load_settings(), Settings, test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped() (+11 more)

### Community 118 - "assessment_completeness.py"
Cohesion: 0.20
Nodes (10): assess_chicken(), _codes(), has_fat(), has_health(), has_oil(), has_weight(), _num(), _pct() (+2 more)

### Community 119 - "test_distance_robust.py"
Cohesion: 0.11
Nodes (11): assert_independent(), mark_scale_applied(), select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_approved_angle_model_and_experimental_flag_ordering(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_independent_inputs_reject_ground_truth_like_keys() (+3 more)

### Community 120 - "calibrate"
Cohesion: 0.22
Nodes (9): _allowed_ids(), calibrate(), _failure(), _get_detector(), _scene(), test_marker_gives_scale_and_structured_fields(), test_missing_marker_is_explicit_and_not_a_scale(), test_scale_follows_configured_marker_size() (+1 more)

### Community 121 - "fixture"
Cohesion: 0.14
Nodes (12): reset_cache(), _deterministic_extrapolation_setting(), _fresh_circuit_breaker(), _env(), clean(), _default_env(), data(), _env() (+4 more)

### Community 122 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 123 - "test_automatic_pipeline.py"
Cohesion: 0.27
Nodes (7): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), test_marker_scale_is_recovered(), env()

### Community 124 - "yolo.js"
Cohesion: 0.42
Nodes (6): detect(), decodeOutput(), filterFalseBoxes(), nms(), overlapShare(), rgbaToTensor()

### Community 125 - "pytest"
Cohesion: 0.12
Nodes (20): fit(), grouped_cv(), load(), main(), last_problems(), load_model(), model_problems(), oil_yield_percent() (+12 more)

### Community 127 - "test_weak_verification.py"
Cohesion: 0.21
Nodes (23): ChickenDetection, b(), decision(), outcome_with(), photo(), run(), score_by_x(), test_a_provider_outage_is_reported_as_a_verification_problem_not_a_framing_one() (+15 more)

### Community 129 - "review_scan"
Cohesion: 0.18
Nodes (6): review_research_sample(), review_scan_samples(), SampleReview, DecisionError, review_scan(), test_reviewing_a_whole_scan_keeps_each_chicken_independent()

### Community 130 - "health_observation.py"
Cohesion: 0.08
Nodes (20): map_bounded(), observe_once(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom() (+12 more)

### Community 132 - "frameQuality.js"
Cohesion: 0.29
Nodes (8): ANALYSIS_WIDTH, captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 133 - "test_smartphone_benchmark.py"
Cohesion: 0.24
Nodes (13): bench(), manifest(), photo(), run(), test_audit_counts_only_verified_images_and_flags_leakage(), test_init_groups_duplicates_sessions_and_skips_unauthorized(), test_labels_equal_proposal_is_numeric_and_order_free(), test_only_named_human_reviews_create_ground_truth() (+5 more)

### Community 134 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 137 - "gel_v2/selection_rule.yaml"
Cohesion: 0.18
Nodes (10): claims_limit, data_never_used_for_selection_or_tuning, data_used_for_selection, development_targets_not_guaranteed, guards_on_pio_test, exact_count_1to6_max_drop_vs_pio_v1, f1_max_drop_vs_pio_v1, status (+2 more)

### Community 138 - "analyze"
Cohesion: 0.05
Nodes (53): contour_mask(), analyze(), group_limit(), object_recognition(), whole_photo_detection(), complete(), consistency(), cross_dataset() (+45 more)

### Community 139 - "view_angle.py"
Cohesion: 0.18
Nodes (7): approved_models(), classify(), compatible_models(), _out(), test_angle_geometry_and_unknown_state(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 140 - "scale_reader.py"
Cohesion: 0.12
Nodes (14): cv(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_one_request_per_photo_cached_and_failures_not_cached(), test_parse_handles_fences_and_garbage(), _shrink(), verify_chicken(), client_ip() (+6 more)

### Community 141 - "EnhancedScanFlow.jsx"
Cohesion: 0.31
Nodes (12): EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame(), currentStep(), enhancedAllowed(), initialState(), retake() (+4 more)

### Community 142 - "re"
Cohesion: 0.05
Nodes (47): audit(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), build(), vision_answer_ok() (+39 more)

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
Nodes (20): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), c(), call(), classify(), error_message(), evaluate_vision() (+12 more)

### Community 149 - "test_benchmark_coverage_script.py"
Cohesion: 0.21
Nodes (6): Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out(), test_rate_limit_alone_does_not_count_as_exhausted()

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
Cohesion: 0.08
Nodes (10): failure_kind(), CircuitOpen, _env_float(), guarded(), SingleFlight, test_identical_concurrent_questions_are_asked_once(), ask_objects(), ask() (+2 more)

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

### Community 160 - "threading"
Cohesion: 0.06
Nodes (26): get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), chicken(), groups(), main(), run() (+18 more)

### Community 161 - "e2e_scan.py"
Cohesion: 0.46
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
Cohesion: 0.04
Nodes (60): Base, run_migrations_offline(), AIPrediction, ChickenImage, ImageType, DetectedChicken, Farm, ScanPhoto (+52 more)

### Community 166 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 167 - "benchmark_fat_oil_architectures.py"
Cohesion: 0.20
Nodes (9): architectures(), c3(), chicken6_attribution(), evaluate(), _logit_fit(), _logit_predict(), loo(), _m() (+1 more)

### Community 168 - "test_group_assessment_readiness.py"
Cohesion: 0.19
Nodes (12): one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size(), test_a_complete_assessment_has_no_reason_codes(), test_a_small_share_of_a_high_resolution_frame_is_not_too_far_when_the_bird_has_enough_pixels(), test_a_weight_outside_the_research_range_is_reported_as_fat_oil_range_not_as_a_missing_weight(), test_the_farmer_sees_the_real_reason_a_chicken_has_no_weight(), test_the_pixel_waiver_only_applies_to_the_small_rule_never_to_cut_off_or_overlap(), test_the_trace_carries_no_image_or_credential_fields() (+4 more)

### Community 169 - "budget"
Cohesion: 0.67
Nodes (3): budget, gpu_hours, stop_margin_epochs

### Community 170 - "AiScan.jsx"
Cohesion: 0.12
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+8 more)

### Community 173 - "ResearchSample"
Cohesion: 0.21
Nodes (9): ResearchSample, _basis(), for_chickens(), for_scan(), _public(), test_research_samples_of_another_farmer_cannot_be_reviewed(), test_for_chickens_is_owner_scoped_and_capped(), test_for_scan_is_scoped_to_the_scan_and_the_owner() (+1 more)

### Community 174 - "test_object_validation.py"
Cohesion: 0.05
Nodes (78): assign_ids(), batch_prompt(), CandidateDecision, CandidateVerdict, crop_prompt(), _decision_from(), depiction_prompt(), _depiction_recheck() (+70 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (24): _fit_allometric(), main(), _write(), estimate_oil(), data(), _fresh_engine(), _models(), test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity() (+16 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.21
Nodes (24): resolve(), box(), run(), scores(), test_a_checker_that_raises_leaves_the_count_uncertain(), boom(), test_a_single_box_is_untouched_and_costs_no_classifier_call(), test_ambiguity_resolved_by_vision_passes_and_is_labelled_as_vision_verified() (+16 more)

### Community 177 - "fat_oil_science.py"
Cohesion: 0.20
Nodes (4): individual_yield_pct(), oil_mass_from_yield(), truncate_weight_kg(), yield_pct()

### Community 178 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 180 - "report_fat_oil_validation.py"
Cohesion: 0.33
Nodes (7): fitted_rows(), main(), metrics(), show(), summarise(), table(), targets()

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.11
Nodes (31): verify_group_count(), recover(), box(), fake_detector(), grid(), _recognised(), test_a_clean_standard_result_triggers_no_recovery(), test_a_failing_or_silent_ai_check_leaves_the_local_count_alone() (+23 more)

### Community 182 - "trace_group_assessment.py"
Cohesion: 0.38
Nodes (3): _resolve_ssl_ca_path(), main(), trace_one()

### Community 183 - "EmailService"
Cohesion: 0.13
Nodes (7): _is_production(), _send_verification_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 185 - "ChickenObservation"
Cohesion: 0.12
Nodes (8): ImageQuality, Observation, ScaleReading, SceneContext, _capacity_value(), _interpret_analog_dial(), _number(), scene_report()

### Community 186 - "benchmark_assessment_coverage.py"
Cohesion: 0.14
Nodes (9): estimate_requests(), install_simulation(), load_done(), main(), plan(), provider_counters(), providers_exhausted(), run_photo() (+1 more)

### Community 187 - "assert_prompt_leak_free"
Cohesion: 0.38
Nodes (5): assert_prompt_leak_free(), build_prompt(), test_benchmark_prompt_cannot_carry_the_label(), test_numeric_coincidence_between_a_feature_and_the_label_is_not_a_leak(), test_prompts_cannot_contain_the_label_or_the_scale()

### Community 189 - "find_candidates"
Cohesion: 0.40
Nodes (3): find_candidates(), is_candidate(), review_signals()

### Community 190 - "test_research_collection.py"
Cohesion: 0.15
Nodes (33): ResearchSampleEvent, approved_research_csv(), approved_rows(), dataset_version(), _group(), history(), list_samples(), review() (+25 more)

### Community 191 - "ask_secondary"
Cohesion: 0.13
Nodes (12): ask_secondary(), combine(), validate(), checker_for(), run(), _count_check(), orch_with(), test_combine_requires_agreement_and_never_guesses() (+4 more)

### Community 192 - "ProviderConfig"
Cohesion: 0.22
Nodes (7): ProviderConfig, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 193 - "main"
Cohesion: 0.24
Nodes (7): main(), _market_accuracy(), _mean(), classification_metrics(), test_classification_metrics_counts_inconclusive_separately(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems()

### Community 194 - "test_scan_integrity.py"
Cohesion: 0.13
Nodes (13): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_source_storage_preserves_detection_coordinates() (+5 more)

### Community 207 - "weight_model.py"
Cohesion: 0.12
Nodes (17): last_problems(), load_model(), predict_weight(), _unavailable(), enabled(), model_diagnostics(), estimate_weight(), test_no_top_view_candidate_is_registered_as_the_active_weight_model() (+9 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (55): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, ChickenTable(), CropThumb(), Toggle(), EstimateNote() (+47 more)

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `.predict`, `test_final_integration.py`, `pipeline.py`, `ScanParams`, `FastAPI`, `ai_prediction_service.py`, `gemini_client.py`, `gemini_disease_classifier.py`, `test_farm_scenes.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `trace_group_assessment.py`, `test_enhanced_scan.py`, `test_assessment_completeness.py`, `test_scan_integrity.py`, `ai_prediction_route.py`, `test_pipeline_integration.py`, `test_enhanced_detection.py`, `weight_evidence.py`, `fat_oil_engine.py`, `test_measurement_status.py`, `assessment_completeness.py`, `test_distance_robust.py`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `secondary_vision.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06956521739130435 - nodes in this community are weakly interconnected._
- **Why does `ScanParams` connect `ScanParams` to `analyze`, `cv2`, `test_secondary_vision.py`, `pipeline.py`, `v2_common.py`, `threading`, `test_farm_scenes.py`, `test_group_assessment_readiness.py`, `test_object_validation.py`, `test_verified_count.py`, `evaluate_gel_models.py`, `test_single_mode_counting.py`, `validate_detections`, `test_group_limit_and_recovery.py`, `sys`, `test_scan_cv.py`, `test_framing_feedback.py`, `test_recognition.py`, `json`, `test_adaptive_visibility.py`, `calibrate`, `test_automatic_pipeline.py`, `test_weak_verification.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `scan_session_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `ScanSession` connect `ai_prediction_service.py` to `ProviderConfig`, `scan_session_service.py`, `research_collection.py`, `test_assessment_completeness.py`, `test_scan_integrity.py`, `ScanSummaryController`, `gemini_client.py`, `.predict`, `test_object_validation.py`, `chicken_image_route.py`, `journal_entry_route.py`, `test_final_integration.py`, `trace_group_assessment.py`, `benchmark_assessment_coverage.py`, `test_automatic_pipeline.py`, `pipeline.py`, `test_enhanced_scan.py`, `test_research_collection.py`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.09586466165413533 - nodes in this community are weakly interconnected._
- **Should `pio_common.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04596491228070176 - nodes in this community are weakly interconnected._