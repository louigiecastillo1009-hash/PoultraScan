# Graph Report - Poultry Scanner  (2026-12-16)

## Corpus Check
- 674 files · ~3,160,436 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: (none) 12, .csv 7, .onnx 3)

## Summary
- 5709 nodes · 16095 edges · 191 communities (172 shown, 19 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 662 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `857ae9f7`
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
- ScanPhotoPreview.jsx
- chicken_image_route.py
- test_research_scripts.py
- src/components/index.js
- check_ai_providers.py
- test_final_integration.py
- useAuth
- criteria
- health_engine.py
- test_dual_vision.py
- AIPredictionService
- args.yaml
- src/components/index.js
- project.yml
- review_history_candidates.py
- training_config.yaml
- typing
- ScanParams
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
- ResearchSample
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
- ImageQualityError
- oil_estimator.py
- screen_chicken
- vercel.json
- test_fat_oil_allometric.py
- Badge
- useLocalDetection.js
- Provider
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
- FastAPI
- test_pipeline_integration.py
- test_enhanced_detection.py
- test_framing_feedback.py
- ChickenObservation
- journal_entry_route.py
- validate
- cv2
- guards
- display_region
- evaluate_gel_v2.py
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
- accuracy.py
- export
- weight_evidence.py
- smoke
- fit_weight_model.py
- pilot
- fat_oil_engine.py
- inits
- test_group_assessment_readiness.py
- verificationMachine.js
- test_adaptive_visibility.py
- apiRequest
- test_measurement_status.py
- csv
- Farm.jsx
- ProviderConfig
- assessment_completeness.py
- json
- BottomNav.jsx
- fixture
- post
- orchestrator.py
- yolo.js
- pytest
- test_automatic_pipeline.py
- prepare_gel_v2_dataset.py
- health_observation.py
- frameQuality.js
- loo_evaluate
- research_collection.py
- gel_v2/selection_rule.yaml
- os
- assess
- retry_missing_observations
- compare_weight_forms.py
- model_registry.py
- perspective_evidence.py
- checkpoint_selection
- guards_on_gel_heldout_test
- ref_node_assert
- OpenRouterVisionError
- UnionFind
- smoke
- original
- export
- scale_reader.py
- pio_v1
- full_training_acceptance_on_val_selection
- resources
- postprocessing_freeze
- pilot
- threading
- enrich_detections
- decision
- test_farm_scenes.py
- eval_fixed
- sqlalchemy
- inits
- view_angle.py
- build_components
- budget
- AiScan.jsx
- scene
- pilot
- local_screen
- assert_independent
- test_fat_oil_engine.py
- test_verified_count.py
- dhash
- test_single_mode_counting.py
- fake
- test_final_photos_always_pass_the_object_verifier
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
1. `AIPredictionService` - 121 edges
2. `ScanParams` - 96 edges
3. `analyze()` - 81 edges
4. `react` - 75 edges
5. `react-icons` - 69 edges
6. `ScanSession` - 64 edges
7. `Fake` - 63 edges
8. `Base` - 60 edges
9. `screen_chicken()` - 52 edges
10. `DetectedChicken` - 51 edges

## Surprising Connections (you probably didn't know these)
- `test_scan_summaries_are_owner_scoped()` --uses--> `ScanSummary`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_summary.py
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `run()` --indirect_call--> `c()`  [INFERRED]
  backend/scripts/check_ai_providers.py → backend/scripts/benchmark_fat_oil_architectures.py
- `resolve()` --uses--> `ScanParams`  [INFERRED]
  backend/scan_cv/counting.py → backend/scan_cv/config.py
- `analyze()` --uses--> `ScanParams`  [INFERRED]
  backend/scan_cv/pipeline.py → backend/scan_cv/config.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (191 total, 19 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.12
Nodes (14): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+6 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.09
Nodes (24): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+16 more)

### Community 3 - "pio_common.py"
Cohesion: 0.05
Nodes (51): audit_split(), cross_split_leakage(), main(), markdown(), pct(), read_image_info(), sequence_adjacency(), sha256() (+43 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.12
Nodes (16): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_mostly_hidden_bird_reports_insufficient_evidence_never_healthy(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready() (+8 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (29): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+21 more)

### Community 6 - "routes.jsx"
Cohesion: 0.13
Nodes (33): LoadingScreen(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, AuthCard(), AuthField(), AuthLayout() (+25 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.08
Nodes (24): CircuitBreaker, classify(), Failure, Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out() (+16 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.12
Nodes (24): AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production() (+16 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (25): AuthController, _session_response(), _set_session_cookie(), forgot_password(), get_current_user(), google_login(), login(), logout() (+17 more)

### Community 10 - "Fake"
Cohesion: 0.17
Nodes (37): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+29 more)

### Community 11 - "test_object_validation.py"
Cohesion: 0.17
Nodes (26): box(), reply(), run(), test_a_confident_local_classifier_verifies_without_any_api_call(), test_a_contested_rejection_that_the_second_look_disputes_becomes_uncertain(), test_a_depicted_chicken_never_becomes_a_verified_candidate(), test_a_recovered_box_that_is_not_a_chicken_is_rejected_not_counted(), test_a_verified_chicken_keeps_its_identity_when_it_cannot_be_measured() (+18 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (41): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+33 more)

### Community 13 - ".predict"
Cohesion: 0.09
Nodes (45): MeasurementSchema, bench_pipe(), trace_one(), DetectionService, aggregate(), colour_distance(), consistency(), merge_observation() (+37 more)

### Community 14 - "ScanPhotoPreview.jsx"
Cohesion: 0.11
Nodes (17): apiBlob(), ProtectedImage(), cache, useProtectedImage(), detectionToNorm(), getScanPhotos(), ScanCard(), Fact() (+9 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.14
Nodes (11): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+3 more)

### Community 16 - "test_research_scripts.py"
Cohesion: 0.10
Nodes (26): build_prompt(), run_live(), run_offline(), classify(), price_consistency(), test_benchmark_prompt_cannot_carry_the_label(), test_price_consistency_uses_display_rounding_and_ignores_inactive_prices(), _dataset_dir() (+18 more)

### Community 17 - "src/components/index.js"
Cohesion: 0.12
Nodes (23): ResearchAPI, SectionHeading(), paddings, radii, Surface(), tones, ResearchApproval(), scaleText() (+15 more)

### Community 18 - "check_ai_providers.py"
Cohesion: 0.09
Nodes (20): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), call(), classify(), error_message(), evaluate_vision(), fmt() (+12 more)

### Community 19 - "test_final_integration.py"
Cohesion: 0.15
Nodes (20): edge_det(), test_a_bird_touching_the_edge_is_assessed_like_the_others_and_all_three_identities_are_kept(), test_a_missing_individual_response_never_borrows_another_chickens_weight(), test_different_raw_weights_share_one_regression_input_but_stay_distinct_internally(), test_legitimately_identical_raw_weights_are_not_flagged_as_truncation(), test_no_default_weight_exists_a_chicken_without_a_provider_weight_gets_none_and_keeps_its_identity(), test_regression_effect_of_truncation_is_reported_not_changed(), test_result_objects_are_independent_no_shared_mutable_state() (+12 more)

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
Cohesion: 0.13
Nodes (16): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, get_orchestrator() (+8 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.08
Nodes (9): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence() (+1 more)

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
Cohesion: 0.03
Nodes (35): FarmController, upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade() (+27 more)

### Community 31 - "ScanParams"
Cohesion: 0.05
Nodes (41): _allowed_ids(), calibrate(), _failure(), _get_detector(), _coerce(), ScanParams, _area(), overlap() (+33 more)

### Community 32 - "v2_common.py"
Cohesion: 0.04
Nodes (52): audit(), dhash(), hamming(), main(), read_labels(), estimate_requests(), load_done(), main() (+44 more)

### Community 33 - "gel_v2/training_config.yaml"
Cohesion: 0.05
Nodes (37): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+29 more)

### Community 34 - ".of"
Cohesion: 0.12
Nodes (13): annotate(), CandidateDecision, CandidateVerdict, context_crop(), crop_prompt(), _decision_from(), depiction_prompt(), _depiction_recheck() (+5 more)

### Community 35 - "ScanParams"
Cohesion: 0.03
Nodes (75): _maybe_warm_detector(), warm(), candidate_path(), _create_session(), detect(), detect_tiled(), DetectorUnavailable, enhance() (+67 more)

### Community 36 - "._effective_values"
Cohesion: 0.19
Nodes (19): mark_scale_applied(), verified_scale(), chicken(), digital(), pred(), test_analog_dial_selected_as_approximate(), test_dependent_oil_uses_the_scale_weight_not_the_earlier_guess(), test_market_readiness_uses_the_scale_weight() (+11 more)

### Community 37 - "evaluate_gel_models.py"
Cohesion: 0.14
Nodes (18): bucket_of(), dhash256(), draw(), DSU, failure_categories(), load_gt(), main(), make_params() (+10 more)

### Community 38 - "gemini_client.py"
Cohesion: 0.11
Nodes (16): test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError (+8 more)

### Community 39 - "gemini_disease_classifier.py"
Cohesion: 0.14
Nodes (13): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+5 more)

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
Cohesion: 0.13
Nodes (28): _capacity_value(), _interpret_analog_dial(), interpret_scale_display(), _number(), analog(), _attach(), Chick, raw() (+20 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "ResearchSample"
Cohesion: 0.19
Nodes (10): ResearchSample, review_research_sample(), _apply(), _basis(), for_chickens(), for_scan(), _public(), test_research_samples_of_another_farmer_cannot_be_reviewed() (+2 more)

### Community 47 - "photo_storage.py"
Cohesion: 0.10
Nodes (21): get_chicken_crop_file(), get_scan_photo_file(), list_scan_photos(), _respond(), main(), ScanPhotoService, test_durable_storage_is_off_without_credentials(), _cloudinary() (+13 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "user_service.py"
Cohesion: 0.09
Nodes (17): _as_utc(), _hash_token(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_resend_cooldown() (+9 more)

### Community 50 - "UserService"
Cohesion: 0.08
Nodes (10): User, EmailNotVerifiedError, EmailVerificationError, UserService, env(), make_user(), test_a_new_link_replaces_the_old_one(), test_invalid_and_expired_links_are_rejected_with_distinct_codes() (+2 more)

### Community 51 - "validate_detections"
Cohesion: 0.15
Nodes (19): _area(), _clip(), _edges(), flock_region(), _framing_status(), validate_detections(), visibility_assessment(), box() (+11 more)

### Community 52 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "sys"
Cohesion: 0.07
Nodes (20): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), group_bootstrap_ci(), load_slices(), main() (+12 more)

### Community 54 - "Button"
Cohesion: 0.05
Nodes (47): Button(), buttonStyles(), sizes, variants, EmptyState(), ModalShell(), sizes, Notice() (+39 more)

### Community 55 - "CameraCaptureModal.jsx"
Cohesion: 0.17
Nodes (16): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE (+8 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "ImageQualityError"
Cohesion: 0.11
Nodes (5): DetectionController, count_chickens(), mask_summary(), rejection_message(), ImageQualityError

### Community 58 - "oil_estimator.py"
Cohesion: 0.18
Nodes (10): fit(), grouped_cv(), load(), main(), load_model(), model_problems(), oil_yield_percent(), OilMeasurementError (+2 more)

### Community 59 - "screen_chicken"
Cohesion: 0.14
Nodes (28): ChickenObservation, screen_chicken(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), good_item(), obs(), status() (+20 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.09
Nodes (29): MeasurementResponseSchema, est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_beyond_experimental_range_is_unavailable_with_a_specific_reason(), test_boundary_selection_reports_raw_and_processed_range_status_separately(), test_density_and_formulas_live_in_one_module() (+21 more)

### Community 63 - "Badge"
Cohesion: 0.15
Nodes (17): Badge(), sizes, tones, capacityOf(), FarmCard(), FarmRow(), Thumb(), UseButton() (+9 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.11
Nodes (26): box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), cfg, drive() (+18 more)

### Community 65 - "Provider"
Cohesion: 0.15
Nodes (5): make(), ChatCompletionsProvider, GeminiTextProvider, Provider, ProviderResult

### Community 66 - "test_assessment_completeness.py"
Cohesion: 0.10
Nodes (26): ch(), chicken(), full(), _no_network(), _run(), _scan(), seg(), test_a_complete_chicken_is_complete_and_has_no_action() (+18 more)

### Community 67 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 68 - "io"
Cohesion: 0.08
Nodes (18): test_the_crop_of_an_edge_touching_bird_is_cut_from_the_original_pixels_without_leaving_the_image(), healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe() (+10 more)

### Community 69 - "test_scan_cv.py"
Cohesion: 0.15
Nodes (23): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_blur_and_darkness_detected(), test_box_extending_past_frame_is_partial() (+15 more)

### Community 70 - "sync_research_dataset.py"
Cohesion: 0.18
Nodes (14): approved_research_csv(), sync_from_text(), validate_csv(), dataset_version(), _safe(), to_csv(), test_csv_injection_is_neutralised(), make_csv() (+6 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.15
Nodes (16): assess_verified_chicken(), ChickenContext, finalize_isolated(), IndependentAssessment, _ctx(), Row, _screening(), test_a_cut_off_bird_gets_no_visual_weight_but_keeps_health_and_geometry_flags_separate() (+8 more)

### Community 72 - "gemini_image_counter.py"
Cohesion: 0.10
Nodes (13): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+5 more)

### Community 73 - "ResultsView.jsx"
Cohesion: 0.11
Nodes (21): Segmented(), AccuracyNotice(), CameraDetectionOverlay(), ResultsView(), METHODS, ScanMethodSelector(), ScanModeSelector(), PHASE_LABELS (+13 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.14
Nodes (7): ProviderError, NeuronLedger, _utcnow(), Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "test_provider_failure_kind.py"
Cohesion: 0.16
Nodes (11): failure_kind(), ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage() (+3 more)

### Community 76 - "orchestrator.py"
Cohesion: 0.14
Nodes (6): Orchestrator, ScanBudget, TaskResult, run(), _validate(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 77 - "FastAPI"
Cohesion: 0.04
Nodes (32): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status() (+24 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.21
Nodes (18): assess(), chicken(), _dv_orch(), seg(), test_ai_estimate_is_designated_by_its_support(), test_contour_mask_covers_the_polygon(), test_corrective_instructions_are_specific_per_failure(), test_disagreement_or_unavailable_second_model_never_withholds() (+10 more)

### Community 79 - "test_enhanced_detection.py"
Cohesion: 0.13
Nodes (16): tile_grid(), display_box(), _inter(), b(), test_display_box_is_padded_clamped_and_leaves_original_untouched(), test_enhance_only_when_large_and_small_or_empty(), test_merge_removes_duplicates_but_keeps_close_neighbours(), test_padding_does_not_push_into_a_neighbour() (+8 more)

### Community 80 - "test_framing_feedback.py"
Cohesion: 0.19
Nodes (19): guidance(), block(), _upload_text(), test_tiny_birds_are_count_only_and_not_health_eligible(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders() (+11 more)

### Community 81 - "ChickenObservation"
Cohesion: 0.17
Nodes (5): ImageQuality, Observation, ScaleReading, SceneContext, scene_report()

### Community 82 - "journal_entry_route.py"
Cohesion: 0.16
Nodes (13): JournalEntryController, JournalEntry, delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry(), CreateJournalEntrySchema (+5 more)

### Community 83 - "validate"
Cohesion: 0.15
Nodes (17): assign_ids(), batch_prompt(), validate(), grid(), _install(), _scene_reply(), test_a_box_reason_hint_alone_keeps_the_first_verdict_when_the_second_look_cannot_tell(), test_a_depiction_flag_on_a_non_animal_object_does_not_trigger_the_picture_check() (+9 more)

### Community 84 - "cv2"
Cohesion: 0.08
Nodes (27): decode_image(), measure_quality(), bench_cv(), bench_imports(), main(), pct(), rss_mb(), summary() (+19 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "display_region"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 87 - "evaluate_gel_v2.py"
Cohesion: 0.09
Nodes (28): decide(), empty_hits(), freeze(), main(), metrics_for(), pio_test(), report(), rule() (+20 more)

### Community 88 - "activity_log_route.py"
Cohesion: 0.18
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 89 - "analyze"
Cohesion: 0.15
Nodes (21): recognise(), Evidence, local_verdict(), LocalVerdict, settle(), ev(), _jpeg(), test_a_confident_box_the_classifier_disagrees_with_is_not_trusted_alone() (+13 more)

### Community 90 - "depth.py"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

### Community 91 - "parse_response"
Cohesion: 0.14
Nodes (16): parse_response(), ParsedVerification, _trusted(), test_a_chicken_verdict_whose_own_reason_names_a_depiction_is_rejected(), test_a_self_contradicting_chicken_verdict_is_uncertain_not_verified(), test_code_fences_and_extra_keys_are_tolerated_but_validated(), test_conflicting_duplicate_answers_are_uncertain_not_last_wins(), test_inconsistent_missed_flags_are_treated_as_possibly_missed() (+8 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.23
Nodes (11): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), _valid_box(), seg(), test_centimetres_only_with_calibration(), test_ellipsoid_formula_and_invalid_inputs() (+3 more)

### Community 95 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 96 - "health_engine.py"
Cohesion: 0.10
Nodes (14): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), summarize_screening(), _unavailable() (+6 more)

### Community 97 - "test_output_adapter.py"
Cohesion: 0.18
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 98 - "pio_metrics.py"
Cohesion: 0.05
Nodes (49): agg(), bucket(), by_group(), cluster_bootstrap(), complementarity(), disjoint_test_files(), load(), main() (+41 more)

### Community 99 - "chicken_verifier.py"
Cohesion: 0.09
Nodes (13): SingleFlight, test_verifier_parses_answers_and_ignores_garbage(), test_identical_concurrent_questions_are_asked_once(), _ask_models(), ask_objects(), ask(), _log_failure(), _parse() (+5 more)

### Community 100 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 101 - "accuracy.py"
Cohesion: 0.11
Nodes (17): _metrics(), recorded_ai_baseline(), main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors() (+9 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "weight_evidence.py"
Cohesion: 0.11
Nodes (9): validation_reason_code(), depth_note(), hints(), mask_data(), _quality_reason(), small_frame_allowed(), _wanted(), weight_basis() (+1 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "fit_weight_model.py"
Cohesion: 0.25
Nodes (10): design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main(), metrics() (+2 more)

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "fat_oil_engine.py"
Cohesion: 0.05
Nodes (46): allometric_problems(), artifact_problems(), consistency_problems(), enabled(), _estimate(), estimate_fat_oil(), experimental_range(), extrapolation_enabled() (+38 more)

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "test_group_assessment_readiness.py"
Cohesion: 0.15
Nodes (13): build(), log(), one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size(), test_a_complete_assessment_has_no_reason_codes(), test_a_small_share_of_a_high_resolution_frame_is_not_too_far_when_the_bird_has_enough_pixels(), test_a_weight_outside_the_research_range_is_reported_as_fat_oil_range_not_as_a_missing_weight(), test_the_pixel_waiver_only_applies_to_the_small_rule_never_to_cut_off_or_overlap() (+5 more)

### Community 111 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 112 - "test_adaptive_visibility.py"
Cohesion: 0.26
Nodes (16): box(), run(), test_a_bird_in_a_corner_touches_two_borders_and_is_insufficient(), test_a_bird_just_outside_the_edge_margin_is_not_edge_contact(), test_a_bird_touching_one_edge_proceeds_to_approximate_assessment(), test_a_confident_threshold_is_unchanged_a_weak_edge_box_is_still_low_confidence(), test_a_fully_visible_chicken_is_level_full_and_geometry_eligible(), test_a_genuinely_tiny_bird_is_count_only_whatever_its_position() (+8 more)

### Community 113 - "apiRequest"
Cohesion: 0.10
Nodes (35): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+27 more)

### Community 114 - "test_measurement_status.py"
Cohesion: 0.23
Nodes (12): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+4 more)

### Community 115 - "csv"
Cohesion: 0.05
Nodes (43): main(), measure(), photos_of(), collect(), finalize_rows(), main(), sha256_file(), split_for() (+35 more)

### Community 116 - "Farm.jsx"
Cohesion: 0.13
Nodes (11): buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm(), useFarm() (+3 more)

### Community 117 - "ProviderConfig"
Cohesion: 0.22
Nodes (7): ProviderConfig, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 118 - "assessment_completeness.py"
Cohesion: 0.20
Nodes (10): assess_chicken(), _codes(), has_fat(), has_health(), has_oil(), has_weight(), _num(), _pct() (+2 more)

### Community 119 - "json"
Cohesion: 0.03
Nodes (56): audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), main() (+48 more)

### Community 120 - "BottomNav.jsx"
Cohesion: 0.11
Nodes (17): NotificationAPI, App(), AppLayout(), readCollapsed(), BottomNav(), NotificationsMenu(), timeAgo(), ProfileMenu() (+9 more)

### Community 121 - "fixture"
Cohesion: 0.16
Nodes (11): chicken(), groups(), main(), run(), reset_cache(), _deterministic_extrapolation_setting(), _fresh_circuit_breaker(), _env() (+3 more)

### Community 122 - "post"
Cohesion: 0.18
Nodes (12): create_journal_entry(), client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure() (+4 more)

### Community 123 - "orchestrator.py"
Cohesion: 0.07
Nodes (30): _csv(), _env(), _flag(), _int(), load_settings(), Settings, extract_json(), build_providers() (+22 more)

### Community 124 - "yolo.js"
Cohesion: 0.17
Nodes (18): detect(), run(), blend(), centre(), createTracker(), diag(), smallestFreeLabel(), update() (+10 more)

### Community 125 - "pytest"
Cohesion: 0.11
Nodes (19): main(), _market_accuracy(), _mean(), classification_metrics(), test_invalid_measurement_rejected(), test_out_of_range_measurements_rejected(), test_classification_metrics_counts_inconclusive_separately(), test_error_range_scales_with_weight_error() (+11 more)

### Community 126 - "test_automatic_pipeline.py"
Cohesion: 0.27
Nodes (7): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), test_marker_scale_is_recovered(), env()

### Community 129 - "prepare_gel_v2_dataset.py"
Cohesion: 0.24
Nodes (12): add_row(), contact_sheet(), copy_gel_original(), gel_crops(), group_gel(), hard_negatives(), index_gel(), main() (+4 more)

### Community 130 - "health_observation.py"
Cohesion: 0.07
Nodes (20): map_bounded(), CircuitOpen, guarded(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom() (+12 more)

### Community 132 - "frameQuality.js"
Cohesion: 0.29
Nodes (8): ANALYSIS_WIDTH, captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 133 - "loo_evaluate"
Cohesion: 0.14
Nodes (19): discover(), label_kg(), sha256_bytes(), to_float(), loo_evaluate(), test_leave_one_chicken_out_never_sees_the_held_out_label(), _jpg(), _rows() (+11 more)

### Community 134 - "research_collection.py"
Cohesion: 0.10
Nodes (13): ResearchSampleEvent, _ai_estimate(), DecisionError, eligibility(), _features(), _group(), history(), _latest_prediction() (+5 more)

### Community 137 - "gel_v2/selection_rule.yaml"
Cohesion: 0.18
Nodes (10): claims_limit, data_never_used_for_selection_or_tuning, data_used_for_selection, development_targets_not_guaranteed, guards_on_pio_test, exact_count_1to6_max_drop_vs_pio_v1, f1_max_drop_vs_pio_v1, status (+2 more)

### Community 138 - "os"
Cohesion: 0.03
Nodes (74): _env_float(), _resolve_ssl_ca_path(), get_scan_params(), validate_scan_image(), _validation_capacity(), load_params(), contour_mask(), _flag() (+66 more)

### Community 139 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 140 - "retry_missing_observations"
Cohesion: 0.24
Nodes (9): _eligible_for_weight(), retry_missing_observations(), chick(), obs(), test_a_misaligned_or_failed_retry_invents_nothing(), test_no_paid_retry_when_the_model_gave_no_weight_for_any_bird(), test_nothing_to_retry_makes_no_request(), test_only_missing_results_are_retried_and_alignment_is_kept() (+1 more)

### Community 141 - "compare_weight_forms.py"
Cohesion: 0.32
Nodes (6): cv(), main(), metrics(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_one_request_per_photo_cached_and_failures_not_cached()

### Community 142 - "model_registry.py"
Cohesion: 0.35
Nodes (9): approve(), listing(), main(), _paths(), _read(), rollback(), test_an_unsupported_candidate_cannot_be_approved(), test_candidate_approval_archives_the_previous_model_and_rollback_restores_it() (+1 more)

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
Cohesion: 0.13
Nodes (9): cropFraction(), defaultFill(), MAX_DEFAULT_CROP, createLatestRun(), HEALTH, createImageCache(), setup(), acquireScrollLock() (+1 more)

### Community 149 - "OpenRouterVisionError"
Cohesion: 0.22
Nodes (6): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, observe_batch_openrouter(), OpenRouterVisionError

### Community 150 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 151 - "smoke"
Cohesion: 0.25
Nodes (8): smoke, batch, close_mosaic, epochs, fraction, patience, save_period, workers

### Community 152 - "original"
Cohesion: 0.29
Nodes (7): baselines_on_val_selection, original, empty_images_with_detection, exact_count_1to6, f1, precision, recall

### Community 153 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 154 - "scale_reader.py"
Cohesion: 0.27
Nodes (5): test_parse_handles_fences_and_garbage(), parse(), read_scale(), _shrink(), _text()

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
Cohesion: 0.11
Nodes (10): runtime(), iou(), main(), detect(), DetectorUnavailable, _get_model(), derived_jpeg(), memory_limit_mb() (+2 more)

### Community 161 - "enrich_detections"
Cohesion: 0.33
Nodes (7): enrich_detections(), det(), test_depth_failure_never_breaks_enrichment(), test_depth_features_use_the_shared_map_and_mask(), test_depth_model_is_released_after_each_photo_by_default(), test_enrichment_adds_geometry_but_no_depth_when_disabled(), test_unreliable_mask_gets_no_optional_evidence()

### Community 162 - "decision"
Cohesion: 0.50
Nodes (4): decision, APPROVED_FOR_FURTHER_VALIDATION, EXPERIMENTAL_LIMITED_DOMAIN_IMPROVEMENT, REJECTED

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.16
Nodes (20): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+12 more)

### Community 164 - "eval_fixed"
Cohesion: 0.50
Nodes (4): eval_fixed, conf, iou, match_iou

### Community 165 - "sqlalchemy"
Cohesion: 0.04
Nodes (63): Base, run_migrations_offline(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+55 more)

### Community 166 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 167 - "view_angle.py"
Cohesion: 0.18
Nodes (7): approved_models(), classify(), compatible_models(), _out(), test_angle_geometry_and_unknown_state(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 169 - "budget"
Cohesion: 0.67
Nodes (3): budget, gpu_hours, stop_margin_epochs

### Community 170 - "AiScan.jsx"
Cohesion: 0.09
Nodes (27): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), EnhancedScanFlow(), PhotoSlot() (+19 more)

### Community 171 - "scene"
Cohesion: 0.29
Nodes (5): db(), local_scores(), scene(), test_live_frames_are_untouched_boxes_stay_provisional(), test_validation_can_be_switched_off_for_rollback()

### Community 173 - "local_screen"
Cohesion: 0.50
Nodes (3): local_screen(), test_malformed_and_duplicate_boxes_are_dropped_but_overlapping_chickens_are_kept(), test_two_heavily_overlapping_real_chickens_are_not_merged()

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.06
Nodes (40): _fit_allometric(), main(), _write(), ai_weight_enabled(), recover_missing_fat_oil(), record_of(), estimate_oil(), test_oil_survives_when_health_is_unavailable() (+32 more)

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
Cohesion: 0.10
Nodes (9): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), FeedbackController, submit_feedback(), FeedbackSchema, app_url() (+1 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.24
Nodes (27): approved_rows(), list_samples(), review(), stats(), sync(), add_chicken(), only(), test_a_scan_with_no_usable_weight_can_still_be_reviewed_and_stays_out_of_training() (+19 more)

### Community 207 - "weight_model.py"
Cohesion: 0.11
Nodes (20): last_problems(), load_model(), model_problems(), predict_weight(), _unavailable(), last_problems(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied() (+12 more)

### Community 208 - "extract_roi"
Cohesion: 0.13
Nodes (16): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+8 more)

### Community 213 - "distance_features.py"
Cohesion: 0.16
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling(), test_relative_depth_is_never_metric() (+1 more)

### Community 227 - "numpy"
Cohesion: 0.03
Nodes (76): stability(), consistency(), cross_dataset(), kaggle_configs(), frame_cons(), load_kaggle(), loco_preds(), metrics() (+68 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (59): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb(), OilText() (+51 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.15
Nodes (9): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_approved_angle_model_and_experimental_flag_ordering(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_provenance_matches_the_authoritative_selector(), test_provenance_records_every_required_field() (+1 more)

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `os`, `.predict`, `test_final_integration.py`, `OpenRouterVisionError`, `scale_reader.py`, `test_farm_scenes.py`, `._effective_values`, `sqlalchemy`, `gemini_client.py`, `gemini_disease_classifier.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `ImageQualityError`, `test_fat_oil_allometric.py`, `test_assessment_completeness.py`, `io`, `FastAPI`, `test_pipeline_integration.py`, `test_enhanced_detection.py`, `test_framing_feedback.py`, `cv2`, `test_distance_robust.py`, `weight_evidence.py`, `test_measurement_status.py`, `assessment_completeness.py`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11092436974789915 - nodes in this community are weakly interconnected._
- **Why does `ScanParams` connect `ScanParams` to `os`, `test_object_validation.py`, `threading`, `.of`, `ScanParams`, `test_farm_scenes.py`, `evaluate_gel_models.py`, `local_screen`, `test_verified_count.py`, `test_single_mode_counting.py`, `validate_detections`, `test_group_limit_and_recovery.py`, `sys`, `test_scan_cv.py`, `test_enhanced_detection.py`, `test_framing_feedback.py`, `validate`, `cv2`, `analyze`, `test_group_assessment_readiness.py`, `test_adaptive_visibility.py`, `csv`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.12435897435897436 - nodes in this community are weakly interconnected._
- **Why does `get()` connect `FastAPI` to `threading`, `ScanSessionController`, `ScanSummaryController`, `sync_research_dataset.py`, `AuthController`, `datetime`, `os`, `chicken_image_route.py`, `photo_storage.py`, `journal_entry_route.py`, `UserController`, `health_engine.py`, `json`, `activity_log_route.py`, `AIPredictionService`, `typing`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.08926553672316384 - nodes in this community are weakly interconnected._