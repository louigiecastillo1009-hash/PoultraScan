# Graph Report - Poultry Scanner  (2026-12-16)

## Corpus Check
- 671 files · ~3,154,894 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: (none) 12, .csv 7, .onnx 3)

## Summary
- 5637 nodes · 15918 edges · 192 communities (172 shown, 20 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 661 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9bcb018b`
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
- UnionFind
- src/components/index.js
- gate.py
- get
- useAuth
- criteria
- health_engine.py
- test_dual_vision.py
- AIPredictionService
- args.yaml
- time
- project.yml
- csv
- training_config.yaml
- typing
- object_validation.py
- v2_common.py
- gel_v2/training_config.yaml
- user_service.py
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
- test_smartphone_benchmark.py
- photo_storage.py
- prepare-live-assets.mjs
- ._attach_scan_method
- UserService
- validate_detections
- UserController
- sys
- src/components/index.js
- CameraCaptureModal.jsx
- .oxlintrc.json
- ai_prediction_route.py
- oil_estimator.py
- screen_chicken
- vercel.json
- test_fat_oil_allometric.py
- count_chickens
- useLocalDetection.js
- providers.py
- test_assessment_completeness.py
- evaluate_unseen_fat_oil.py
- io
- test_scan_cv.py
- argparse
- test_individual_assessment.py
- gemini_image_counter.py
- CameraDetectionOverlay.jsx
- NeuronLedger
- test_provider_failure_kind.py
- orchestrator.py
- test_gel_v2_tools.py
- test_pipeline_integration.py
- benchmark_assessment_coverage.py
- test_framing_feedback.py
- ChickenObservation
- journal_entry_route.py
- BottomNav.jsx
- cv2
- guards
- scan_validation_service.py
- analyze_recovery.py
- test_authorization.py
- analyze
- depth.py
- test_geometry.py
- landmarks.py
- health_engine.py
- test_output_adapter.py
- pio_metrics.py
- chicken_verifier.py
- useLiveValidation.js
- parse_response
- export
- fit_weight_model.py
- smoke
- accuracy.py
- pilot
- estimate_fat_oil
- inits
- test_benchmark_coverage_script.py
- verificationMachine.js
- check_ai_providers.py
- apiRequest
- test_measurement_status.py
- prepare_gel_v2_dataset.py
- Farm.jsx
- ProviderConfig
- assessment_completeness.py
- json
- test_automatic_pipeline.py
- benchmark_completeness.py
- post
- orchestrator.py
- yolo.js
- local_screen
- test_final_integration.py
- health_observation.py
- frameQuality.js
- pytest
- weight_evidence.py
- gel_v2/selection_rule.yaml
- test_group_assessment_readiness.py
- analyze_gel_v2.py
- retry_missing_observations
- EnhancedScanFlow.jsx
- enrich_detections
- perspective_evidence.py
- checkpoint_selection
- guards_on_gel_heldout_test
- ref_node_assert
- analyze
- assess
- fat_oil_science.py
- smoke
- original
- export
- recovery.py
- pio_v1
- full_training_acceptance_on_val_selection
- resources
- postprocessing_freeze
- pilot
- torch_reference_detector.py
- build_components
- decision
- test_farm_scenes.py
- eval_fixed
- sqlalchemy
- inits
- view_angle.py
- _scene
- budget
- AiScan.jsx
- detection_schema.py
- pilot
- find_candidates
- assert_independent
- test_fat_oil_engine.py
- test_verified_count.py
- test_a_depiction_flag_on_a_non_animal_object_does_not_trigger_the_picture_check
- test_single_mode_counting.py
- test_group_limit_and_recovery.py
- EmailService
- verify_group_count
- fake
- test_research_collection.py
- fat_oil_engine.py
- weight_model.py
- extract_roi
- distance_features.py
- react
- numpy
- scanPresentation.js
- test_distance_robust.py

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 120 edges
2. `ScanParams` - 93 edges
3. `analyze()` - 79 edges
4. `react` - 75 edges
5. `react-icons` - 69 edges
6. `ScanSession` - 64 edges
7. `Fake` - 63 edges
8. `Base` - 60 edges
9. `screen_chicken()` - 52 edges
10. `apiRequest()` - 51 edges

## Surprising Connections (you probably didn't know these)
- `test_chicken_images_are_owner_scoped()` --uses--> `ChickenImage`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/chicken_image.py
- `test_a_farmer_cannot_change_or_delete_another_farmers_session()` --uses--> `ScanSession`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_session.py
- `test_a_farmer_cannot_start_a_scan_on_another_farm()` --uses--> `ScanSession`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_session.py
- `test_a_retried_start_scan_request_returns_the_same_session()` --uses--> `ScanSession`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_session.py
- `test_scan_summaries_are_owner_scoped()` --uses--> `ScanSummary`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_summary.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (192 total, 20 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.09
Nodes (24): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+16 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.12
Nodes (14): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+6 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.10
Nodes (22): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+14 more)

### Community 3 - "pio_common.py"
Cohesion: 0.04
Nodes (57): audit(), dhash(), hamming(), main(), read_labels(), audit_split(), cross_split_leakage(), main() (+49 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.12
Nodes (15): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready() (+7 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (30): run_migrations_online(), attach_segmentation(), whole_photo_detection(), available(), available_sam(), _clean(), colour_signature(), enabled() (+22 more)

### Community 6 - "routes.jsx"
Cohesion: 0.13
Nodes (35): LoadingScreen(), useAuth(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, AuthCard(), AuthField() (+27 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.09
Nodes (21): CircuitBreaker, CircuitOpen, classify(), _env_float(), Failure, guarded(), Clock, Http (+13 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.11
Nodes (24): AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production() (+16 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (25): AuthController, _session_response(), _set_session_cookie(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login(), login() (+17 more)

### Community 10 - "Fake"
Cohesion: 0.17
Nodes (37): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+29 more)

### Community 11 - "test_object_validation.py"
Cohesion: 0.12
Nodes (35): box(), grid(), _install(), reply(), run(), _scene_reply(), test_a_box_reason_hint_alone_keeps_the_first_verdict_when_the_second_look_cannot_tell(), test_a_confident_local_classifier_verifies_without_any_api_call() (+27 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (40): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+32 more)

### Community 13 - ".predict"
Cohesion: 0.13
Nodes (28): bench_pipe(), mask_summary(), _run(), test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo() (+20 more)

### Community 14 - "src/components/index.js"
Cohesion: 0.07
Nodes (30): apiBlob(), ProtectedImage(), cache, useProtectedImage(), deleteScanSession(), getScanSessionsByFarm(), formatDate(), formatScanType() (+22 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.13
Nodes (11): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+3 more)

### Community 16 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 17 - "src/components/index.js"
Cohesion: 0.09
Nodes (30): Badge(), sizes, tones, EmptyState(), PageHeader(), SectionHeading(), paddings, radii (+22 more)

### Community 18 - "gate.py"
Cohesion: 0.24
Nodes (6): available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), _rescore()

### Community 19 - "get"
Cohesion: 0.08
Nodes (19): health_check(), get_activity_logs_by_user(), get_all_activity_logs(), ai_status(), export_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens() (+11 more)

### Community 20 - "useAuth"
Cohesion: 0.13
Nodes (20): CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual(), HowItWorks() (+12 more)

### Community 21 - "criteria"
Cohesion: 0.05
Nodes (39): baseline, chicken_category_exact_count_agreement_max_drop_points, non_chicken_category_images_with_added_detections_max, criteria, C10_downstream_contract, C1_missed_birds_1to6_images_relative_reduction_min, C2_exact_count_1to6_min_gain_points, C3_precision_max_drop (+31 more)

### Community 22 - "health_engine.py"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 23 - "test_dual_vision.py"
Cohesion: 0.11
Nodes (23): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, secondary_read() (+15 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.13
Nodes (4): AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_multi_angle_persistence_history_and_duplicate_submission()

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "time"
Cohesion: 0.06
Nodes (45): contour_mask(), classify(), complete(), consistency(), cross_dataset(), distance_set(), feats_from(), kaggle_configs() (+37 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "csv"
Cohesion: 0.03
Nodes (79): assert_prompt_leak_free(), build_prompt(), dual_vision_report(), main(), _mean(), recorded_ai_baseline(), render_markdown(), run_live() (+71 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.03
Nodes (34): FarmController, upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade() (+26 more)

### Community 31 - "object_validation.py"
Cohesion: 0.08
Nodes (28): annotate(), assign_ids(), batch_prompt(), CandidateDecision, CandidateVerdict, context_crop(), crop_prompt(), _crop_score() (+20 more)

### Community 32 - "v2_common.py"
Cohesion: 0.05
Nodes (49): benchmark_hashes(), collect_domain_a(), collect_external(), main(), parse_mix(), read_external_boxes(), save_image(), verify() (+41 more)

### Community 33 - "gel_v2/training_config.yaml"
Cohesion: 0.05
Nodes (37): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+29 more)

### Community 34 - "user_service.py"
Cohesion: 0.09
Nodes (18): _as_utc(), _hash_token(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_resend_cooldown() (+10 more)

### Community 35 - "ScanParams"
Cohesion: 0.04
Nodes (76): _maybe_warm_detector(), warm(), candidate_path(), _create_session(), detect(), detect_tiled(), DetectorUnavailable, _get_model() (+68 more)

### Community 36 - "._effective_values"
Cohesion: 0.13
Nodes (28): ai_weight_enabled(), parse_record(), mark_scale_applied(), verified_scale(), test_oil_survives_when_health_is_unavailable(), test_confirmed_scale_weight_wins_and_the_original_estimate_is_preserved(), chicken(), pred() (+20 more)

### Community 37 - "evaluate_gel_models.py"
Cohesion: 0.14
Nodes (18): bucket_of(), dhash256(), draw(), DSU, failure_categories(), load_gt(), main(), make_params() (+10 more)

### Community 38 - "gemini_client.py"
Cohesion: 0.13
Nodes (12): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+4 more)

### Community 39 - "openrouter_vision.py"
Cohesion: 0.09
Nodes (22): test_named_disease_requires_confirmed_visible_signs(), test_partial_or_malformed_batch_is_rejected(), test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini() (+14 more)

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
Cohesion: 0.14
Nodes (27): _capacity_value(), _interpret_analog_dial(), interpret_scale_display(), _number(), analog(), _attach(), Chick, raw() (+19 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "test_smartphone_benchmark.py"
Cohesion: 0.11
Nodes (15): cv_predict(), grouped_folds(), main(), metrics(), list_archive(), main(), parse_stamp(), child() (+7 more)

### Community 47 - "photo_storage.py"
Cohesion: 0.14
Nodes (17): main(), test_durable_storage_is_off_without_credentials(), _cloudinary(), derived_jpeg(), dimensions(), _download(), durable_enabled(), exists_locally() (+9 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "._attach_scan_method"
Cohesion: 0.12
Nodes (19): DetectionService, aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other() (+11 more)

### Community 50 - "UserService"
Cohesion: 0.08
Nodes (11): _send_welcome_email_task(), User, EmailNotVerifiedError, EmailVerificationError, UserService, env(), make_user(), test_a_new_link_replaces_the_old_one() (+3 more)

### Community 51 - "validate_detections"
Cohesion: 0.11
Nodes (20): tile_grid(), _area(), _clip(), display_box(), _framing_status(), _inter(), validate_detections(), b() (+12 more)

### Community 52 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "sys"
Cohesion: 0.12
Nodes (20): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), group_bootstrap_ci(), load_slices(), main() (+12 more)

### Community 54 - "src/components/index.js"
Cohesion: 0.07
Nodes (24): FeedbackAPI, Button(), buttonStyles(), sizes, variants, ModalShell(), sizes, AppModal() (+16 more)

### Community 55 - "CameraCaptureModal.jsx"
Cohesion: 0.15
Nodes (18): CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+10 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "ai_prediction_route.py"
Cohesion: 0.13
Nodes (12): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema (+4 more)

### Community 58 - "oil_estimator.py"
Cohesion: 0.08
Nodes (29): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+21 more)

### Community 59 - "screen_chicken"
Cohesion: 0.14
Nodes (28): ChickenObservation, screen_chicken(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), good_item(), obs(), status() (+20 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.08
Nodes (32): allometric_problems(), test_a_weight_outside_every_supported_range_is_withheld_with_a_specific_reason_never_invented(), test_every_supported_weight_gets_fat_oil_volume_and_a_valid_yield(), est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_artifacts_separate_observed_and_experimental_ranges_and_are_not_approved() (+24 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.10
Nodes (35): box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), cfg, ev() (+27 more)

### Community 65 - "providers.py"
Cohesion: 0.07
Nodes (15): make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _daily_quota(), _data_url(), ProviderError, extract_cloudflare_text() (+7 more)

### Community 66 - "test_assessment_completeness.py"
Cohesion: 0.10
Nodes (26): ch(), chicken(), full(), _no_network(), _scan(), seg(), test_a_complete_chicken_is_complete_and_has_no_action(), test_a_fully_complete_scan_is_reported_complete() (+18 more)

### Community 67 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 68 - "io"
Cohesion: 0.07
Nodes (18): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_source_storage_preserves_detection_coordinates() (+10 more)

### Community 69 - "test_scan_cv.py"
Cohesion: 0.16
Nodes (22): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_box_extending_past_frame_is_partial(), test_cm_features_use_calibrated_scale() (+14 more)

### Community 70 - "argparse"
Cohesion: 0.04
Nodes (57): _allowed_ids(), calibrate(), _failure(), _get_detector(), _coerce(), load_params(), ScanParams, enhance() (+49 more)

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.14
Nodes (17): assess_verified_chicken(), ChickenContext, finalize_isolated(), IndependentAssessment, small_frame_allowed(), _ctx(), Row, _screening() (+9 more)

### Community 72 - "gemini_image_counter.py"
Cohesion: 0.10
Nodes (13): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+5 more)

### Community 73 - "CameraDetectionOverlay.jsx"
Cohesion: 0.15
Nodes (21): ResearchAPI, CameraDetectionOverlay(), ResearchApproval(), scaleText(), statusOf(), ResultsView(), ScanValidationSummary(), boxToRect() (+13 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "test_provider_failure_kind.py"
Cohesion: 0.16
Nodes (11): failure_kind(), ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content(), test_failure_kind_maps_sdk_errors_to_the_orchestrator_taxonomy(), test_the_diagnostic_distinguishes_auth_quota_rate_limit_model_licence_input_and_outage() (+3 more)

### Community 77 - "test_gel_v2_tools.py"
Cohesion: 0.21
Nodes (12): cfg(), dumps(), FakeBoxes, FakeModel, metrics(), test_better_model_without_smartphone_evidence_is_limited_domain_not_approved(), test_count_eval_counts_tp_fp_missed(), test_failed_validation_acceptance_rejects_even_when_every_test_guard_holds() (+4 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.16
Nodes (19): assess(), hints(), chicken(), _dv_orch(), seg(), test_ai_estimate_is_designated_by_its_support(), test_contour_mask_covers_the_polygon(), test_corrective_instructions_are_specific_per_failure() (+11 more)

### Community 79 - "benchmark_assessment_coverage.py"
Cohesion: 0.08
Nodes (13): _resolve_ssl_ca_path(), estimate_requests(), load_done(), main(), plan(), provider_counters(), providers_exhausted(), run_photo() (+5 more)

### Community 80 - "test_framing_feedback.py"
Cohesion: 0.19
Nodes (19): guidance(), block(), _upload_text(), test_tiny_birds_are_count_only_and_not_health_eligible(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders() (+11 more)

### Community 81 - "ChickenObservation"
Cohesion: 0.17
Nodes (5): ImageQuality, Observation, ScaleReading, SceneContext, scene_report()

### Community 82 - "journal_entry_route.py"
Cohesion: 0.16
Nodes (14): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+6 more)

### Community 83 - "BottomNav.jsx"
Cohesion: 0.13
Nodes (15): App(), AppLayout(), readCollapsed(), BottomNav(), ProfileMenu(), QuickScanModal(), BrandMark(), Sidebar() (+7 more)

### Community 84 - "cv2"
Cohesion: 0.07
Nodes (33): blank_display(), crop_display(), display_region(), find_lcd_fields(), main(), Counter, jpeg(), main() (+25 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "scan_validation_service.py"
Cohesion: 0.14
Nodes (8): get_reportable_symptoms(), get_scan_params(), validate_scan_image(), _validation_capacity(), normalise_mode(), rejection_message(), validate_image(), test_final_photos_always_pass_the_object_verifier()

### Community 87 - "analyze_recovery.py"
Cohesion: 0.14
Nodes (20): arr(), base_boxes(), boot_diff(), build_rows(), cluster_id(), complementarity(), diag_guard(), evaluate() (+12 more)

### Community 88 - "test_authorization.py"
Cohesion: 0.05
Nodes (29): ActivityLogController, _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), lifespan(), _log_model_status() (+21 more)

### Community 89 - "analyze"
Cohesion: 0.20
Nodes (14): recognise(), Evidence, local_verdict(), LocalVerdict, settle(), ev(), test_a_confident_box_the_classifier_disagrees_with_is_not_trusted_alone(), test_an_ai_outage_never_makes_recognition_worse_than_the_detector_alone() (+6 more)

### Community 90 - "depth.py"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.23
Nodes (11): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), _validate(), seg(), test_centimetres_only_with_calibration(), test_ellipsoid_formula_and_invalid_inputs() (+3 more)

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
Nodes (22): SingleFlight, cv(), main(), metrics(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_identical_concurrent_questions_are_asked_once(), test_one_request_per_photo_cached_and_failures_not_cached() (+14 more)

### Community 100 - "useLiveValidation.js"
Cohesion: 0.21
Nodes (14): validateScanImage(), frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance() (+6 more)

### Community 101 - "parse_response"
Cohesion: 0.16
Nodes (18): parse_response(), db(), local_scores(), scene(), test_a_chicken_verdict_whose_own_reason_names_a_depiction_is_rejected(), test_a_self_contradicting_chicken_verdict_is_uncertain_not_verified(), test_code_fences_and_extra_keys_are_tolerated_but_validated(), test_conflicting_duplicate_answers_are_uncertain_not_last_wins() (+10 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "fit_weight_model.py"
Cohesion: 0.21
Nodes (11): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+3 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "accuracy.py"
Cohesion: 0.13
Nodes (15): _metrics(), main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), absolute_percentage_error() (+7 more)

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "estimate_fat_oil"
Cohesion: 0.10
Nodes (19): fat_oil_propagation(), estimate_fat_oil(), load_models(), _read(), test_the_documented_coefficients_are_the_ones_in_the_repository(), test_the_reported_1_5_kg_and_1_4_kg_missing_fat_oil_is_the_range_gate_and_rollback_restores_it(), test_out_of_range_weight_is_not_extrapolated_into_fat_and_oil(), test_every_weight_in_the_experimental_range_gets_fat_and_oil() (+11 more)

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "test_benchmark_coverage_script.py"
Cohesion: 0.21
Nodes (6): Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out(), test_rate_limit_alone_does_not_count_as_exhausted()

### Community 111 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 112 - "check_ai_providers.py"
Cohesion: 0.09
Nodes (20): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), call(), classify(), error_message(), evaluate_vision(), fmt() (+12 more)

### Community 113 - "apiRequest"
Cohesion: 0.14
Nodes (28): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+20 more)

### Community 114 - "test_measurement_status.py"
Cohesion: 0.15
Nodes (16): model_diagnostics(), oil_status(), _reason(), validation_reason_code(), weight_status(), test_the_farmer_sees_the_real_reason_a_chicken_has_no_weight(), codes(), Row (+8 more)

### Community 115 - "prepare_gel_v2_dataset.py"
Cohesion: 0.08
Nodes (29): convert(), add_row(), contact_sheet(), copy_gel_original(), gel_crops(), group_gel(), hard_negatives(), index_gel() (+21 more)

### Community 116 - "Farm.jsx"
Cohesion: 0.10
Nodes (24): buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), DeleteFarmModal(), EditFarmModal() (+16 more)

### Community 117 - "ProviderConfig"
Cohesion: 0.22
Nodes (7): ProviderConfig, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 118 - "assessment_completeness.py"
Cohesion: 0.16
Nodes (13): assess_chicken(), _codes(), has_fat(), has_health(), has_oil(), has_weight(), _num(), _pct() (+5 more)

### Community 119 - "json"
Cohesion: 0.04
Nodes (47): _flag(), audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook() (+39 more)

### Community 120 - "test_automatic_pipeline.py"
Cohesion: 0.24
Nodes (8): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), test_marker_scale_is_recovered(), env()

### Community 121 - "benchmark_completeness.py"
Cohesion: 0.31
Nodes (7): chicken(), groups(), main(), run(), reset_cache(), _env(), _env()

### Community 122 - "post"
Cohesion: 0.23
Nodes (11): import_measurements(), client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure() (+3 more)

### Community 123 - "orchestrator.py"
Cohesion: 0.11
Nodes (17): _csv(), _env(), _flag(), _int(), load_settings(), Settings, extract_json(), build_providers() (+9 more)

### Community 124 - "yolo.js"
Cohesion: 0.42
Nodes (6): detect(), decodeOutput(), filterFalseBoxes(), nms(), overlapShare(), rgbaToTensor()

### Community 125 - "local_screen"
Cohesion: 0.40
Nodes (4): local_screen(), _valid_box(), test_malformed_and_duplicate_boxes_are_dropped_but_overlapping_chickens_are_kept(), test_two_heavily_overlapping_real_chickens_are_not_merged()

### Community 126 - "test_final_integration.py"
Cohesion: 0.19
Nodes (12): _block_network(), _fake(), _make_db(), _scan(), test_an_unsupported_weight_is_not_recovered_or_invented(), test_depth_context_reaches_the_weight_request_only_with_the_experimental_flag(), test_each_chicken_gets_its_own_depth_position_and_no_distance_is_claimed(), test_recovery_runs_automatically_in_a_normal_scan_and_repairs_an_omitted_calculation() (+4 more)

### Community 130 - "health_observation.py"
Cohesion: 0.09
Nodes (18): map_bounded(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom() (+10 more)

### Community 132 - "frameQuality.js"
Cohesion: 0.29
Nodes (8): ANALYSIS_WIDTH, captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 133 - "pytest"
Cohesion: 0.21
Nodes (12): price_consistency(), test_invalid_measurement_rejected(), _rows(), test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not(), test_grouped_validation_keeps_one_chickens_photos_together(), test_held_out_prediction_never_depends_on_its_own_label(), test_label_unit_conversion(), test_leakage_guard_rejects_target_like_features() (+4 more)

### Community 134 - "weight_evidence.py"
Cohesion: 0.22
Nodes (4): depth_note(), mask_data(), _quality_reason(), weight_basis()

### Community 137 - "gel_v2/selection_rule.yaml"
Cohesion: 0.18
Nodes (10): claims_limit, data_never_used_for_selection_or_tuning, data_used_for_selection, development_targets_not_guaranteed, guards_on_pio_test, exact_count_1to6_max_drop_vs_pio_v1, f1_max_drop_vs_pio_v1, status (+2 more)

### Community 138 - "test_group_assessment_readiness.py"
Cohesion: 0.15
Nodes (13): build(), log(), one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size(), test_a_complete_assessment_has_no_reason_codes(), test_a_small_share_of_a_high_resolution_frame_is_not_too_far_when_the_bird_has_enough_pixels(), test_a_weight_outside_the_research_range_is_reported_as_fat_oil_range_not_as_a_missing_weight(), test_the_pixel_waiver_only_applies_to_the_small_rule_never_to_cut_off_or_overlap() (+5 more)

### Community 139 - "analyze_gel_v2.py"
Cohesion: 0.22
Nodes (13): agg(), bucket(), by_group(), cluster_bootstrap(), complementarity(), disjoint_test_files(), load(), main() (+5 more)

### Community 140 - "retry_missing_observations"
Cohesion: 0.24
Nodes (9): _eligible_for_weight(), retry_missing_observations(), chick(), obs(), test_a_misaligned_or_failed_retry_invents_nothing(), test_no_paid_retry_when_the_model_gave_no_weight_for_any_bird(), test_nothing_to_retry_makes_no_request(), test_only_missing_results_are_retried_and_alignment_is_kept() (+1 more)

### Community 141 - "EnhancedScanFlow.jsx"
Cohesion: 0.31
Nodes (12): EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame(), currentStep(), enhancedAllowed(), initialState(), retake() (+4 more)

### Community 142 - "enrich_detections"
Cohesion: 0.33
Nodes (7): enrich_detections(), det(), test_depth_failure_never_breaks_enrichment(), test_depth_features_use_the_shared_map_and_mask(), test_depth_model_is_released_after_each_photo_by_default(), test_enrichment_adds_geometry_but_no_depth_when_disabled(), test_unreliable_mask_gets_no_optional_evidence()

### Community 143 - "perspective_evidence.py"
Cohesion: 0.17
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

### Community 148 - "analyze"
Cohesion: 0.21
Nodes (11): analyze(), object_recognition(), _jpeg(), test_agreement_does_not_call_the_vision_model(), test_ai_confirms_a_chicken_the_detector_cannot_box_as_a_whole_photo_region(), test_ai_saying_no_removes_confident_boxes_and_rejects(), test_framing_distinguishes_small_from_large_without_inventing_a_distance(), test_live_frames_never_run_recognition_or_ask_the_vision_model() (+3 more)

### Community 149 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 151 - "smoke"
Cohesion: 0.25
Nodes (8): smoke, batch, close_mosaic, epochs, fraction, patience, save_period, workers

### Community 152 - "original"
Cohesion: 0.29
Nodes (7): baselines_on_val_selection, original, empty_images_with_detection, exact_count_1to6, f1, precision, recall

### Community 153 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 154 - "recovery.py"
Cohesion: 0.24
Nodes (6): _area(), overlap(), corroborated(), _long_side(), signals(), uncovered_weak()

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

### Community 161 - "build_components"
Cohesion: 0.27
Nodes (3): dhash(), build_components(), UnionFind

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
Nodes (58): Base, run_migrations_offline(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+50 more)

### Community 166 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 167 - "view_angle.py"
Cohesion: 0.22
Nodes (5): approved_models(), compatible_models(), _out(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 168 - "_scene"
Cohesion: 0.29
Nodes (6): _scene(), test_branches_are_separate_and_original_is_untouched(), test_invalid_crops_raise_instead_of_returning_the_whole_photo(), test_pixel_vs_normalised_under_uniform_scaling(), test_roi_rejects_misaligned_mask_and_anchor_is_explicit(), test_roi_without_mask_is_plain_crop_and_says_so()

### Community 169 - "budget"
Cohesion: 0.67
Nodes (3): budget, gpu_hours, stop_margin_epochs

### Community 170 - "AiScan.jsx"
Cohesion: 0.13
Nodes (22): Segmented(), SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), NoActiveFarmNotice() (+14 more)

### Community 171 - "detection_schema.py"
Cohesion: 0.47
Nodes (3): BoundingBox, ChickenDetection, DetectionResponse

### Community 173 - "find_candidates"
Cohesion: 0.40
Nodes (3): find_candidates(), is_candidate(), review_signals()

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (31): _fit_allometric(), main(), _write(), estimate_oil(), chicken(), data(), _fresh_engine(), _models() (+23 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.08
Nodes (39): ask_secondary(), combine(), validate(), _crop_score(), resolve(), install_simulation(), checker_for(), run() (+31 more)

### Community 178 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.14
Nodes (27): recover(), box(), fake_detector(), grid(), _recognised(), test_a_clean_standard_result_triggers_no_recovery(), test_a_live_frame_too_crowded_to_verify_is_still_refused(), test_a_live_frame_with_a_few_extra_candidates_is_not_blocked_before_verification() (+19 more)

### Community 183 - "EmailService"
Cohesion: 0.12
Nodes (7): _is_production(), _send_verification_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 184 - "verify_group_count"
Cohesion: 0.33
Nodes (4): verify_group_count(), test_a_failing_or_silent_ai_check_leaves_the_local_count_alone(), test_ai_count_is_not_asked_when_recovery_left_no_doubt(), test_ai_count_is_recorded_and_disagreement_is_visible()

### Community 190 - "test_research_collection.py"
Cohesion: 0.07
Nodes (56): ResearchSample, ResearchSampleEvent, approved_research_csv(), review_research_sample(), fetch_db(), _ai_estimate(), _apply(), approved_rows() (+48 more)

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.12
Nodes (18): artifact_problems(), consistency_problems(), enabled(), _estimate(), experimental_range(), extrapolation_enabled(), _finish(), _finite() (+10 more)

### Community 207 - "weight_model.py"
Cohesion: 0.14
Nodes (17): last_problems(), load_model(), predict_weight(), _unavailable(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied(), _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts() (+9 more)

### Community 208 - "extract_roi"
Cohesion: 0.17
Nodes (11): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+3 more)

### Community 213 - "distance_features.py"
Cohesion: 0.16
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), stability(), test_calibrated_features_only_with_valid_calibration(), test_relative_depth_is_never_metric() (+1 more)

### Community 219 - "react"
Cohesion: 0.08
Nodes (26): NotificationAPI, Notice(), tones, TextField(), MiniAvatar(), NotificationsMenu(), timeAgo(), PoultryScanLoader() (+18 more)

### Community 227 - "numpy"
Cohesion: 0.04
Nodes (74): architectures(), c(), c3(), chicken6_attribution(), evaluate(), _logit_fit(), _logit_predict(), loo() (+66 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (56): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb(), OilText() (+48 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.12
Nodes (11): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_angle_geometry_and_unknown_state(), test_approved_angle_model_and_experimental_flag_ordering(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_provenance_matches_the_authoritative_selector() (+3 more)

## Knowledge Gaps
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `decide_market_readiness`, `.predict`, `perspective_evidence.py`, `test_farm_scenes.py`, `._effective_values`, `sqlalchemy`, `gemini_client.py`, `openrouter_vision.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `._attach_scan_method`, `validate_detections`, `ai_prediction_route.py`, `test_fat_oil_allometric.py`, `count_chickens`, `test_assessment_completeness.py`, `io`, `argparse`, `test_pipeline_integration.py`, `benchmark_assessment_coverage.py`, `test_framing_feedback.py`, `test_authorization.py`, `test_distance_robust.py`, `test_measurement_status.py`, `assessment_completeness.py`, `test_automatic_pipeline.py`, `test_final_integration.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08562367864693446 - nodes in this community are weakly interconnected._
- **Why does `Base` connect `sqlalchemy` to `ScanSummaryController`, `.predict`, `AIPredictionService`, `gemini_client.py`, `datetime`, `._attach_scan_method`, `UserService`, `test_research_collection.py`, `test_assessment_completeness.py`, `io`, `argparse`, `test_individual_assessment.py`, `benchmark_assessment_coverage.py`, `weight_model.py`, `journal_entry_route.py`, `test_authorization.py`, `parse_response`, `ProviderConfig`, `test_final_integration.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.1207897793263647 - nodes in this community are weakly interconnected._
- **Why does `ScanParams` connect `argparse` to `test_group_assessment_readiness.py`, `analyze`, `recovery.py`, `object_validation.py`, `v2_common.py`, `torch_reference_detector.py`, `ScanParams`, `test_farm_scenes.py`, `evaluate_gel_models.py`, `test_smartphone_benchmark.py`, `test_verified_count.py`, `test_single_mode_counting.py`, `validate_detections`, `test_group_limit_and_recovery.py`, `sys`, `verify_group_count`, `test_scan_cv.py`, `test_framing_feedback.py`, `analyze`, `parse_response`, `test_automatic_pipeline.py`, `local_screen`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.10168350168350168 - nodes in this community are weakly interconnected._