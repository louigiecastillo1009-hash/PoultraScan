# Graph Report - Poultry Scanner  (2026-12-16)

## Corpus Check
- 680 files · ~3,170,036 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: (none) 12, .csv 7, .onnx 3)

## Summary
- 5771 nodes · 16323 edges · 189 communities (165 shown, 24 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 677 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c1a5ae45`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- agents.py
- photo_storage.py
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
- ScanPhotoPreview.jsx
- chicken_image_route.py
- regression_metrics
- src/components/index.js
- check_ai_providers.py
- test_final_integration.py
- useAuth
- criteria
- health_engine.py
- benchmark_assessment_coverage.py
- AIPredictionService
- args.yaml
- src/components/index.js
- project.yml
- review_history_candidates.py
- training_config.yaml
- typing
- extract_roi
- v2_common.py
- gel_v2/training_config.yaml
- .of
- ScanParams
- ._effective_values
- evaluate_gel_models.py
- gemini_client.py
- gemini_disease_classifier.py
- pio_v1_artifacts_from_git_HEAD/args.yaml
- psgcApi.js
- datetime
- test_ai_orchestrator.py
- test_scale_reading.py
- pio_v2/training_config.yaml
- fit_weight_model.py
- verificationMachine.js
- prepare-live-assets.mjs
- typing
- UserService
- validate_detections
- UserController
- sys
- Button
- ._require_verified
- .oxlintrc.json
- test_automatic_pipeline.py
- EnhancedScanFlow.jsx
- screen_chicken
- vercel.json
- test_fat_oil_allometric.py
- QuickScanModal.jsx
- useLocalDetection.js
- providers.py
- test_assessment_completeness.py
- distance_features.py
- io
- test_scan_cv.py
- collect_hard_negatives.py
- test_individual_assessment.py
- gemini_image_counter.py
- ResultsView.jsx
- NeuronLedger
- openrouter_vision.py
- ScanBudget
- FastAPI
- test_pipeline_integration.py
- b
- test_framing_feedback.py
- assess
- journal_entry_route.py
- RegisterUserSchema
- retry_missing_observations
- guards
- display_region
- test_gel_v2_tools.py
- activity_log_route.py
- analyze
- depth.py
- parse_response
- test_geometry.py
- landmarks.py
- health_engine.py
- test_output_adapter.py
- pio_metrics.py
- chicken_verifier.py
- useLiveValidation.js
- analyze
- export
- weight_evidence.py
- smoke
- OpenRouterVisionError
- pilot
- fat_oil_engine.py
- inits
- test_group_assessment_readiness.py
- CameraCaptureModal.jsx
- test_adaptive_visibility.py
- apiRequest
- test_measurement_status.py
- prepare_gel_v2_dataset.py
- Farm.jsx
- orchestrator.py
- assessment_completeness.py
- test_distance_robust.py
- test_plain_language.py
- fixture
- post
- orchestrator.py
- yolo.js
- test_oil_estimator.py
- test_weak_verification.py
- import_csv
- health_observation.py
- frameQuality.js
- hashlib
- UnionFind
- gel_v2/selection_rule.yaml
- numpy
- cv2
- view_angle.py
- test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest
- json
- perspective_evidence.py
- checkpoint_selection
- guards_on_gel_heldout_test
- ref_node_assert
- run_chicken_detection
- test_benchmark_coverage_script.py
- pydantic
- smoke
- original
- export
- types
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
- sqlalchemy
- inits
- _scene
- query
- budget
- AiScan.jsx
- pilot
- local_screen
- db
- test_fat_oil_engine.py
- test_verified_count.py
- assert_independent
- test_single_mode_counting.py
- test_final_photos_always_pass_the_object_verifier
- test_group_limit_and_recovery.py
- EmailService
- test_research_collection.py
- weight_model.py
- fat_oil_training.py
- scanPresentation.js

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 121 edges
2. `ScanParams` - 98 edges
3. `analyze()` - 87 edges
4. `react` - 75 edges
5. `react-icons` - 69 edges
6. `ScanSession` - 64 edges
7. `Fake` - 63 edges
8. `Base` - 60 edges
9. `screen_chicken()` - 52 edges
10. `DetectedChicken` - 51 edges

## Surprising Connections (you probably didn't know these)
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `test_scan_summaries_are_owner_scoped()` --uses--> `ScanSummary`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_summary.py
- `test_every_status_has_a_label_and_codes_are_unchanged()` --uses--> `ScreeningStatus`  [INFERRED]
  backend/tests/test_plain_language.py → backend/schemas/analysis_schema.py
- `run()` --indirect_call--> `c()`  [INFERRED]
  backend/scripts/check_ai_providers.py → backend/scripts/benchmark_fat_oil_architectures.py
- `predict_disease()` --uses--> `ImageTypeSchema`  [INFERRED]
  backend/routes/ai_prediction_route.py → backend/schemas/ai_prediction_schema.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (189 total, 24 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 1 - "photo_storage.py"
Cohesion: 0.05
Nodes (35): ScanSessionController, get_chicken_crop_file(), get_scan_photo_file(), list_scan_photos(), _respond(), create_scan_session(), delete_scan_session(), get_all_scan_sessions() (+27 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.08
Nodes (27): ScanSummaryController, ScanSummary, scanner_accuracy(), create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats() (+19 more)

### Community 3 - "pio_common.py"
Cohesion: 0.04
Nodes (63): audit_split(), cross_split_leakage(), main(), markdown(), pct(), read_image_info(), sequence_adjacency(), sha256() (+55 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.14
Nodes (14): test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready(), test_measured_calibrated_or_unlabelled_weights_keep_the_existing_rule() (+6 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.09
Nodes (28): run_migrations_online(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine(), _grabcut_masks() (+20 more)

### Community 6 - "routes.jsx"
Cohesion: 0.13
Nodes (33): LoadingScreen(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, AuthCard(), AuthField(), AuthLayout() (+25 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.08
Nodes (22): failure_kind(), CircuitBreaker, CircuitOpen, classify(), _env_float(), Failure, guarded(), Clock (+14 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.16
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 9 - "AuthController"
Cohesion: 0.12
Nodes (23): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+15 more)

### Community 10 - "Fake"
Cohesion: 0.13
Nodes (39): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+31 more)

### Community 11 - "test_object_validation.py"
Cohesion: 0.13
Nodes (40): box(), grid(), _install(), reply(), run(), scene(), _scene_reply(), test_a_box_reason_hint_alone_keeps_the_first_verdict_when_the_second_look_cannot_tell() (+32 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (41): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+33 more)

### Community 13 - ".predict"
Cohesion: 0.09
Nodes (44): bench_pipe(), trace_one(), DetectionService, aggregate(), colour_distance(), consistency(), merge_observation(), _reliable() (+36 more)

### Community 14 - "ScanPhotoPreview.jsx"
Cohesion: 0.07
Nodes (24): Badge(), sizes, tones, ProtectedImage(), useProtectedImage(), CONFIG, ScanStatusBadge(), getScanPhotos() (+16 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (10): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+2 more)

### Community 16 - "regression_metrics"
Cohesion: 0.15
Nodes (13): _metrics(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), absolute_percentage_error(), _pairs() (+5 more)

### Community 17 - "src/components/index.js"
Cohesion: 0.08
Nodes (30): ResearchAPI, buttonStyles(), sizes, variants, EmptyState(), tones, PageHeader(), SectionHeading() (+22 more)

### Community 18 - "check_ai_providers.py"
Cohesion: 0.11
Nodes (17): call(), classify(), error_message(), evaluate_vision(), fmt(), _gemini_call(), _gemini_text(), main() (+9 more)

### Community 19 - "test_final_integration.py"
Cohesion: 0.15
Nodes (20): edge_det(), test_a_bird_touching_the_edge_is_assessed_like_the_others_and_all_three_identities_are_kept(), test_a_missing_individual_response_never_borrows_another_chickens_weight(), test_different_raw_weights_share_one_regression_input_but_stay_distinct_internally(), test_legitimately_identical_raw_weights_are_not_flagged_as_truncation(), test_no_default_weight_exists_a_chicken_without_a_provider_weight_gets_none_and_keeps_its_identity(), test_regression_effect_of_truncation_is_reported_not_changed(), test_result_objects_are_independent_no_shared_mutable_state() (+12 more)

### Community 20 - "useAuth"
Cohesion: 0.13
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 21 - "criteria"
Cohesion: 0.05
Nodes (39): baseline, chicken_category_exact_count_agreement_max_drop_points, non_chicken_category_images_with_added_detections_max, criteria, C10_downstream_contract, C1_missed_birds_1to6_images_relative_reduction_min, C2_exact_count_1to6_min_gain_points, C3_precision_max_drop (+31 more)

### Community 22 - "health_engine.py"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 23 - "benchmark_assessment_coverage.py"
Cohesion: 0.18
Nodes (8): estimate_requests(), load_done(), main(), plan(), provider_counters(), providers_exhausted(), run_photo(), summarise()

### Community 24 - "AIPredictionService"
Cohesion: 0.07
Nodes (10): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence() (+2 more)

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "src/components/index.js"
Cohesion: 0.14
Nodes (11): FeedbackAPI, ContactSupportContent(), FeedbackModal(), Footer(), InfoModal(), PrivacyPolicyContent(), SettingsMenu(), TermsOfServiceContent() (+3 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "review_history_candidates.py"
Cohesion: 0.12
Nodes (13): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), _crop_score(), find_candidates() (+5 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.04
Nodes (30): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+22 more)

### Community 31 - "extract_roi"
Cohesion: 0.17
Nodes (11): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+3 more)

### Community 32 - "v2_common.py"
Cohesion: 0.04
Nodes (59): main(), measure(), photos_of(), cv_predict(), grouped_folds(), main(), metrics(), convert() (+51 more)

### Community 33 - "gel_v2/training_config.yaml"
Cohesion: 0.05
Nodes (37): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+29 more)

### Community 34 - ".of"
Cohesion: 0.10
Nodes (22): annotate(), assign_ids(), batch_prompt(), CandidateDecision, context_crop(), crop_prompt(), _decision_from(), depiction_prompt() (+14 more)

### Community 35 - "ScanParams"
Cohesion: 0.03
Nodes (92): _maybe_warm_detector(), warm(), _allowed_ids(), calibrate(), _failure(), _get_detector(), ScanParams, candidate_path() (+84 more)

### Community 36 - "._effective_values"
Cohesion: 0.11
Nodes (31): ai_weight_enabled(), recover_missing_fat_oil(), record_of(), mark_scale_applied(), verified_scale(), chicken(), pred(), test_experimental_weight_provenance_propagates() (+23 more)

### Community 37 - "evaluate_gel_models.py"
Cohesion: 0.14
Nodes (18): bucket_of(), dhash256(), draw(), DSU, failure_categories(), load_gt(), main(), make_params() (+10 more)

### Community 38 - "gemini_client.py"
Cohesion: 0.13
Nodes (12): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+4 more)

### Community 39 - "gemini_disease_classifier.py"
Cohesion: 0.14
Nodes (12): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache(), _parse_framing() (+4 more)

### Community 40 - "pio_v1_artifacts_from_git_HEAD/args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 41 - "psgcApi.js"
Cohesion: 0.13
Nodes (22): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+14 more)

### Community 42 - "datetime"
Cohesion: 0.15
Nodes (15): _session_response(), _set_session_cookie(), NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id() (+7 more)

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "test_scale_reading.py"
Cohesion: 0.13
Nodes (29): _capacity_value(), _interpret_analog_dial(), interpret_scale_display(), _number(), analog(), _attach(), Chick, raw() (+21 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "fit_weight_model.py"
Cohesion: 0.17
Nodes (14): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+6 more)

### Community 47 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "typing"
Cohesion: 0.13
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 50 - "UserService"
Cohesion: 0.05
Nodes (28): User, _as_utc(), EmailNotVerifiedError, EmailVerificationError, _hash_token(), UserService, test_update_email_change_checks_new_email(), env() (+20 more)

### Community 51 - "validate_detections"
Cohesion: 0.15
Nodes (19): _area(), _clip(), _edges(), flock_region(), _framing_status(), validate_detections(), visibility_assessment(), box() (+11 more)

### Community 52 - "UserController"
Cohesion: 0.23
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "sys"
Cohesion: 0.12
Nodes (20): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), group_bootstrap_ci(), load_slices(), main() (+12 more)

### Community 54 - "Button"
Cohesion: 0.09
Nodes (28): Button(), ModalShell(), sizes, Notice(), TextField(), AppModal(), sizeMap, MiniAvatar() (+20 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "test_automatic_pipeline.py"
Cohesion: 0.20
Nodes (15): approve(), listing(), main(), _paths(), _read(), rollback(), jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan() (+7 more)

### Community 58 - "EnhancedScanFlow.jsx"
Cohesion: 0.31
Nodes (12): EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame(), currentStep(), enhancedAllowed(), initialState(), retake() (+4 more)

### Community 59 - "screen_chicken"
Cohesion: 0.16
Nodes (24): ChickenObservation, install_mock_providers(), observe(), screen_chicken(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities() (+16 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.07
Nodes (39): allometric_problems(), load_models(), _read(), test_the_documented_coefficients_are_the_ones_in_the_repository(), est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs() (+31 more)

### Community 63 - "QuickScanModal.jsx"
Cohesion: 0.14
Nodes (15): NotificationAPI, AppLayout(), readCollapsed(), BottomNav(), NotificationsMenu(), timeAgo(), QuickScanModal(), BrandMark() (+7 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.13
Nodes (24): box(), evaluate(), median(), result(), sizeBandFor(), ev(), CAPTURE_CODES, DETECT (+16 more)

### Community 65 - "providers.py"
Cohesion: 0.08
Nodes (14): make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _daily_quota(), _data_url(), ProviderError, extract_cloudflare_text() (+6 more)

### Community 66 - "test_assessment_completeness.py"
Cohesion: 0.07
Nodes (39): estimate_fat_oil(), ch(), chicken(), full(), _no_network(), _run(), _scan(), seg() (+31 more)

### Community 67 - "distance_features.py"
Cohesion: 0.19
Nodes (8): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_relative_depth_is_never_metric(), test_unusable_mask_gives_no_features()

### Community 68 - "io"
Cohesion: 0.06
Nodes (19): DetectionController, mask_summary(), healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe() (+11 more)

### Community 69 - "test_scan_cv.py"
Cohesion: 0.15
Nodes (23): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_blur_and_darkness_detected(), test_box_extending_past_frame_is_partial() (+15 more)

### Community 70 - "collect_hard_negatives.py"
Cohesion: 0.18
Nodes (10): collect(), finalize_rows(), main(), sha256_file(), split_for(), suggestions_from_audits(), test_audit_suggestions_are_read_but_kept_separate_from_labels(), test_only_human_labelled_rows_are_finalised_never_suggestions() (+2 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.15
Nodes (16): assess_verified_chicken(), ChickenContext, finalize_isolated(), IndependentAssessment, _ctx(), Row, _screening(), test_a_cut_off_bird_gets_no_visual_weight_but_keeps_health_and_geometry_flags_separate() (+8 more)

### Community 72 - "gemini_image_counter.py"
Cohesion: 0.13
Nodes (10): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), _get_image_dimensions(), _iou_and_containment() (+2 more)

### Community 73 - "ResultsView.jsx"
Cohesion: 0.10
Nodes (23): Segmented(), AccuracyNotice(), CameraDetectionOverlay(), ResultsView(), METHODS, ScanMethodSelector(), ScanModeSelector(), PHASE_LABELS (+15 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.17
Nodes (6): NeuronLedger, _utcnow(), Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "openrouter_vision.py"
Cohesion: 0.19
Nodes (8): test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), _cannot_assess_result(), classify_diseases_batch_openrouter(), _detect_mime_type(), _extract_json_array(), _image_to_data_url(), ordered_image_results()

### Community 77 - "FastAPI"
Cohesion: 0.05
Nodes (24): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _resolve_ssl_ca_path(), _build_alembic_config(), ensure_migrated(), health_check(), lifespan() (+16 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.14
Nodes (24): enrich_detections(), assess(), hints(), chicken(), det(), _dv_orch(), seg(), test_ai_estimate_is_designated_by_its_support() (+16 more)

### Community 79 - "b"
Cohesion: 0.18
Nodes (10): display_box(), _inter(), b(), test_display_box_is_padded_clamped_and_leaves_original_untouched(), test_padding_does_not_push_into_a_neighbour(), test_tile_boxes_map_to_image_coordinates_and_sliced_birds_are_dropped(), fake_post(), test_validation_exposes_original_and_display_boxes_without_changing_confidence() (+2 more)

### Community 80 - "test_framing_feedback.py"
Cohesion: 0.19
Nodes (19): guidance(), block(), _upload_text(), test_tiny_birds_are_count_only_and_not_health_eligible(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders() (+11 more)

### Community 81 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 82 - "journal_entry_route.py"
Cohesion: 0.17
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 83 - "RegisterUserSchema"
Cohesion: 0.24
Nodes (5): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked()

### Community 84 - "retry_missing_observations"
Cohesion: 0.27
Nodes (9): _eligible_for_weight(), retry_missing_observations(), chick(), obs(), test_a_misaligned_or_failed_retry_invents_nothing(), test_no_paid_retry_when_the_model_gave_no_weight_for_any_bird(), test_nothing_to_retry_makes_no_request(), test_only_missing_results_are_retried_and_alignment_is_kept() (+1 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "display_region"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 87 - "test_gel_v2_tools.py"
Cohesion: 0.21
Nodes (12): cfg(), dumps(), FakeBoxes, FakeModel, metrics(), test_better_model_without_smartphone_evidence_is_limited_domain_not_approved(), test_count_eval_counts_tp_fp_missed(), test_failed_validation_acceptance_rejects_even_when_every_test_guard_holds() (+4 more)

### Community 88 - "activity_log_route.py"
Cohesion: 0.17
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 89 - "analyze"
Cohesion: 0.10
Nodes (28): recognise(), Evidence, local_verdict(), LocalVerdict, settle(), cv(), ev(), fake() (+20 more)

### Community 90 - "depth.py"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

### Community 91 - "parse_response"
Cohesion: 0.13
Nodes (17): CandidateVerdict, parse_response(), ParsedVerification, _trusted(), test_a_chicken_verdict_whose_own_reason_names_a_depiction_is_rejected(), test_a_self_contradicting_chicken_verdict_is_uncertain_not_verified(), test_code_fences_and_extra_keys_are_tolerated_but_validated(), test_conflicting_duplicate_answers_are_uncertain_not_last_wins() (+9 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.21
Nodes (12): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), run(), _validate(), seg(), test_centimetres_only_with_calibration() (+4 more)

### Community 95 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 96 - "health_engine.py"
Cohesion: 0.09
Nodes (14): ImageQuality, Observation, ObservationStatus, ScaleReading, SceneContext, ScreeningStatus, Visibility, legacy_disease_label() (+6 more)

### Community 97 - "test_output_adapter.py"
Cohesion: 0.18
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 98 - "pio_metrics.py"
Cohesion: 0.05
Nodes (49): agg(), bucket(), by_group(), cluster_bootstrap(), complementarity(), disjoint_test_files(), load(), main() (+41 more)

### Community 99 - "chicken_verifier.py"
Cohesion: 0.06
Nodes (24): SingleFlight, ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage() (+16 more)

### Community 100 - "useLiveValidation.js"
Cohesion: 0.21
Nodes (14): validateScanImage(), frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance() (+6 more)

### Community 101 - "analyze"
Cohesion: 0.02
Nodes (87): get_scan_params(), validate_scan_image(), _validation_capacity(), _coerce(), load_params(), _area(), overlap(), enhance() (+79 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "weight_evidence.py"
Cohesion: 0.16
Nodes (7): validation_reason_code(), depth_note(), mask_data(), _quality_reason(), small_frame_allowed(), weight_basis(), test_the_farmer_sees_the_real_reason_a_chicken_has_no_weight()

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "OpenRouterVisionError"
Cohesion: 0.22
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "fat_oil_engine.py"
Cohesion: 0.08
Nodes (21): artifact_problems(), consistency_problems(), enabled(), _estimate(), experimental_range(), extrapolation_enabled(), _finish(), _finite() (+13 more)

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "test_group_assessment_readiness.py"
Cohesion: 0.15
Nodes (13): build(), log(), one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size(), test_a_complete_assessment_has_no_reason_codes(), test_a_small_share_of_a_high_resolution_frame_is_not_too_far_when_the_bird_has_enough_pixels(), test_a_weight_outside_the_research_range_is_reported_as_fat_oil_range_not_as_a_missing_weight(), test_the_pixel_waiver_only_applies_to_the_small_rule_never_to_cut_off_or_overlap() (+5 more)

### Community 111 - "CameraCaptureModal.jsx"
Cohesion: 0.13
Nodes (19): CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+11 more)

### Community 112 - "test_adaptive_visibility.py"
Cohesion: 0.26
Nodes (16): box(), run(), test_a_bird_in_a_corner_touches_two_borders_and_is_insufficient(), test_a_bird_just_outside_the_edge_margin_is_not_edge_contact(), test_a_bird_touching_one_edge_proceeds_to_approximate_assessment(), test_a_confident_threshold_is_unchanged_a_weak_edge_box_is_still_low_confidence(), test_a_fully_visible_chicken_is_level_full_and_geometry_eligible(), test_a_genuinely_tiny_bird_is_count_only_whatever_its_position() (+8 more)

### Community 113 - "apiRequest"
Cohesion: 0.09
Nodes (39): apiBlob(), apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+31 more)

### Community 114 - "test_measurement_status.py"
Cohesion: 0.11
Nodes (23): oil_status(), _reason(), weight_status(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), codes(), Row (+15 more)

### Community 115 - "prepare_gel_v2_dataset.py"
Cohesion: 0.10
Nodes (27): add_row(), contact_sheet(), copy_gel_original(), gel_crops(), group_gel(), hard_negatives(), index_gel(), main() (+19 more)

### Community 116 - "Farm.jsx"
Cohesion: 0.09
Nodes (22): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+14 more)

### Community 117 - "orchestrator.py"
Cohesion: 0.07
Nodes (24): _csv(), _env(), _flag(), _int(), load_settings(), ProviderConfig, Settings, extract_json() (+16 more)

### Community 118 - "assessment_completeness.py"
Cohesion: 0.18
Nodes (11): assess_chicken(), _codes(), has_fat(), has_health(), has_oil(), has_weight(), _num(), _pct() (+3 more)

### Community 119 - "test_distance_robust.py"
Cohesion: 0.12
Nodes (12): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_angle_geometry_and_unknown_state(), test_approved_angle_model_and_experimental_flag_ordering(), test_benchmark_loco_never_trains_on_the_held_out_chicken(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_provenance_matches_the_authoritative_selector() (+4 more)

### Community 120 - "test_plain_language.py"
Cohesion: 0.22
Nodes (5): summarize_screening(), all_texts(), test_every_status_has_a_label_and_codes_are_unchanged(), test_health_summary_uses_plain_summary_and_stays_short(), test_no_directional_labels_or_technical_terms_in_user_text()

### Community 121 - "fixture"
Cohesion: 0.15
Nodes (12): chicken(), groups(), main(), run(), reset_cache(), _deterministic_extrapolation_setting(), _fresh_circuit_breaker(), _env() (+4 more)

### Community 122 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 123 - "orchestrator.py"
Cohesion: 0.11
Nodes (23): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, run_dual_vision() (+15 more)

### Community 124 - "yolo.js"
Cohesion: 0.14
Nodes (19): detect(), boxProblems(), cfg, FRAME, GOOD, run(), AUTO_CAPTURE, blend() (+11 more)

### Community 125 - "test_oil_estimator.py"
Cohesion: 0.09
Nodes (24): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+16 more)

### Community 127 - "test_weak_verification.py"
Cohesion: 0.21
Nodes (23): ChickenDetection, b(), decision(), outcome_with(), photo(), run(), score_by_x(), test_a_provider_outage_is_reported_as_a_verification_problem_not_a_framing_one() (+15 more)

### Community 129 - "import_csv"
Cohesion: 0.28
Nodes (6): import_measurements(), import_csv(), _num(), parse_row(), RowError, test_predicted_fat_and_oil_never_enter_the_research_export()

### Community 130 - "health_observation.py"
Cohesion: 0.08
Nodes (19): get_orchestrator(), map_bounded(), ai_status(), observe_once(), test_all_vision_providers_down_yields_no_fabricated_observation(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_limit_one_runs_inline_without_threads() (+11 more)

### Community 132 - "frameQuality.js"
Cohesion: 0.33
Nodes (7): captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 133 - "hashlib"
Cohesion: 0.04
Nodes (81): assert_prompt_leak_free(), build_prompt(), default_live_estimator(), dual_vision_report(), main(), _mean(), recorded_ai_baseline(), render_markdown() (+73 more)

### Community 134 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 137 - "gel_v2/selection_rule.yaml"
Cohesion: 0.18
Nodes (10): claims_limit, data_never_used_for_selection_or_tuning, data_used_for_selection, development_targets_not_guaranteed, guards_on_pio_test, exact_count_1to6_max_drop_vs_pio_v1, f1_max_drop_vs_pio_v1, status (+2 more)

### Community 138 - "numpy"
Cohesion: 0.04
Nodes (69): stability(), contour_mask(), classify(), complete(), consistency(), cross_dataset(), distance_set(), fat_oil_propagation() (+61 more)

### Community 139 - "cv2"
Cohesion: 0.15
Nodes (15): main(), run(), count_inside(), groups(), main(), on_canvas(), main(), pick_frames() (+7 more)

### Community 140 - "view_angle.py"
Cohesion: 0.22
Nodes (5): approved_models(), compatible_models(), _out(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 142 - "json"
Cohesion: 0.03
Nodes (57): _flag(), audit(), dhash(), hamming(), main(), read_labels(), audit(), main() (+49 more)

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
Nodes (7): cropFraction(), defaultFill(), MAX_DEFAULT_CROP, createLatestRun(), HEALTH, createImageCache(), setup()

### Community 148 - "run_chicken_detection"
Cohesion: 0.29
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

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

### Community 154 - "types"
Cohesion: 0.57
Nodes (5): chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental(), test_strict_mode_does_not_affect_measured_or_regression_weights(), test_strict_mode_reports_weight_unavailable_not_an_ai_guess()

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
Cohesion: 0.16
Nodes (7): runtime(), detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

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

### Community 165 - "sqlalchemy"
Cohesion: 0.05
Nodes (54): Base, run_migrations_offline(), AIPrediction, ChickenImage, ImageType, DetectedChicken, Farm, ScanPhoto (+46 more)

### Community 166 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 167 - "_scene"
Cohesion: 0.29
Nodes (6): _scene(), test_branches_are_separate_and_original_is_untouched(), test_invalid_crops_raise_instead_of_returning_the_whole_photo(), test_pixel_vs_normalised_under_uniform_scaling(), test_roi_rejects_misaligned_mask_and_anchor_is_explicit(), test_roi_without_mask_is_plain_crop_and_says_so()

### Community 169 - "budget"
Cohesion: 0.67
Nodes (3): budget, gpu_hours, stop_margin_epochs

### Community 170 - "AiScan.jsx"
Cohesion: 0.12
Nodes (15): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+7 more)

### Community 173 - "local_screen"
Cohesion: 0.40
Nodes (4): local_screen(), _valid_box(), test_malformed_and_duplicate_boxes_are_dropped_but_overlapping_chickens_are_kept(), test_two_heavily_overlapping_real_chickens_are_not_merged()

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (26): _fit_allometric(), main(), _write(), estimate_oil(), data(), _fresh_engine(), _models(), test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity() (+18 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.08
Nodes (37): ask_secondary(), combine(), validate(), resolve(), install_simulation(), checker_for(), run(), _count_check() (+29 more)

### Community 178 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.10
Nodes (34): verify_group_count(), _long_side(), recover(), signals(), uncovered_weak(), box(), fake_detector(), grid() (+26 more)

### Community 183 - "EmailService"
Cohesion: 0.11
Nodes (9): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), FeedbackController, submit_feedback(), FeedbackSchema, app_url() (+1 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.06
Nodes (62): ResearchSample, ResearchSampleEvent, approved_research_csv(), export_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), review_research_sample() (+54 more)

### Community 207 - "weight_model.py"
Cohesion: 0.14
Nodes (15): last_problems(), load_model(), predict_weight(), _unavailable(), model_diagnostics(), last_problems(), estimate_weight(), test_model_diagnostics_report_the_missing_weight_model_without_secrets() (+7 more)

### Community 227 - "fat_oil_training.py"
Cohesion: 0.05
Nodes (50): architectures(), c(), c3(), chicken6_attribution(), evaluate(), _logit_fit(), _logit_predict(), loo() (+42 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (57): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb(), OilText() (+49 more)

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `.predict`, `json`, `test_final_integration.py`, `types`, `test_farm_scenes.py`, `._effective_values`, `sqlalchemy`, `gemini_client.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `test_automatic_pipeline.py`, `test_fat_oil_allometric.py`, `test_assessment_completeness.py`, `io`, `FastAPI`, `test_pipeline_integration.py`, `test_framing_feedback.py`, `analyze`, `OpenRouterVisionError`, `test_measurement_status.py`, `assessment_completeness.py`, `test_distance_robust.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11092436974789915 - nodes in this community are weakly interconnected._
- **Why does `ScaleReading` connect `health_engine.py` to `test_farm_scenes.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `photo_storage.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05350140056022409 - nodes in this community are weakly interconnected._
- **Why does `analyze()` connect `analyze` to `.of`, `ScanParams`, `test_scan_cv.py`, `sqlalchemy`, `numpy`, `test_object_validation.py`, `test_pipeline_integration.py`, `weight_model.py`, `test_verified_count.py`, `test_framing_feedback.py`, `test_single_mode_counting.py`, `validate_detections`, `test_group_limit_and_recovery.py`, `analyze`, `test_weak_verification.py`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.08134920634920635 - nodes in this community are weakly interconnected._
- **Should `pio_common.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03997475278771302 - nodes in this community are weakly interconnected._