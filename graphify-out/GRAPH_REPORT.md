# Graph Report - Poultry Scanner  (2026-12-15)

## Corpus Check
- 555 files · ~282,025 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 20 file(s) not represented in the graph (top: (none) 7, .onnx 3, .ipynb 2)

## Summary
- 4540 nodes · 13337 edges · 143 communities (135 shown, 8 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 647 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ad8ff549`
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
- calibrate
- test_abstract_email_service.py
- AuthController
- Fake
- src/components/index.js
- frontend/package.json
- tracker.js
- ScanRow.jsx
- chicken_image_route.py
- csv
- Surface.jsx
- analyze
- activity_log_route.py
- useAuth
- evaluate_unseen_fat_oil.py
- load_knowledge
- ScanBudget
- test_weight_selection.py
- args.yaml
- numpy
- project.yml
- test_enhanced_scan.py
- training_config.yaml
- NeuronLedger
- screen_chicken
- ai_prediction_route.py
- local_verdict
- test_enhanced_detection.py
- gemini_image_counter.py
- useLiveValidation.js
- v2_common.py
- FastAPI
- gemini_disease_classifier.py
- test_measurement_status.py
- psgcApi.js
- datetime
- test_ai_orchestrator.py
- regression_metrics
- pio_v2/training_config.yaml
- Farm.jsx
- test_single_mode_counting.py
- prepare-live-assets.mjs
- user_service.py
- UserService
- test_output_adapter.py
- UserController
- hashlib
- test_scan_cv.py
- json
- .oxlintrc.json
- AIPredictionService
- test_oil_estimator.py
- _fake_world
- vercel.json
- test_fat_oil_allometric.py
- evaluate_kaggle_weight.py
- useLocalDetection.js
- providers.py
- math
- CameraCaptureModal.jsx
- test_email_verification_session.py
- fit_weight_model.py
- test_framing_feedback.py
- test_dual_vision.py
- io
- CameraDetectionOverlay.jsx
- landmarks.py
- ChickenObservation
- pytest
- pytest
- test_pipeline_integration.py
- chicken_verifier.py
- load_settings
- frameQuality.js
- journal_entry_route.py
- rate_limit.py
- scan_validation_route.py
- guards
- test_strict_weight_mode.py
- plainLanguage.js
- test_scan_integrity.py
- live.test.mjs
- RegisterUserSchema
- test_v2_notebook.py
- EditFarmModal.jsx
- cropInfo.test.mjs
- re
- UnionFind
- OpenRouterVisionError
- yolo.js
- test_automatic_pipeline.py
- build_components
- export
- post
- smoke
- DetectionController
- pilot
- reset_cache
- inits
- loco_preds
- roboflow_client.py
- apiRequest
- benchmark_distance_consistency.py
- health_observation.py
- health_engine.py
- test_farm_scenes.py
- ai_prediction_service.py
- AiScan.jsx
- test_fat_oil_engine.py
- test_verified_count.py
- test_group_limit_and_recovery.py
- EmailService
- test_research_scripts.py
- verificationMachine.js
- test_research_collection.py
- photo_predictions
- AIPredictionService
- fat_oil_engine.py
- model_registry.py
- gemini_client.py
- argparse
- test_regression_workflow.py
- extract_roi
- distance_features.py
- classify
- react
- test_scale_reading.py
- ai_prediction_service.py
- fat_oil_training.py
- scanPresentation.js
- test_distance_robust.py
- assess
- assert_independent

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 129 edges
2. `ScanParams` - 74 edges
3. `react` - 71 edges
4. `react-icons` - 67 edges
5. `analyze()` - 66 edges
6. `Fake` - 63 edges
7. `ScanSession` - 53 edges
8. `Base` - 53 edges
9. `screen_chicken()` - 52 edges
10. `apiRequest()` - 49 edges

## Surprising Connections (you probably didn't know these)
- `test_chicken_images_are_owner_scoped()` --uses--> `ChickenImage`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/chicken_image.py
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `test_invalid_and_expired_links_are_rejected_with_distinct_codes()` --uses--> `User`  [INFERRED]
  backend/tests/test_email_verification_session.py → backend/models/user.py
- `test_session_failure_keeps_the_account_verified()` --uses--> `User`  [INFERRED]
  backend/tests/test_email_verification_session.py → backend/models/user.py
- `test_v1_policy_would_have_accepted_what_v2_rejects()` --calls--> `plan_crop()`  [INFERRED]
  backend/tests/test_v2_tools.py → backend/scripts/prepare_pio_dataset.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanMethodSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/AppModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/AppModal.jsx`

## Communities (143 total, 8 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.11
Nodes (20): ScanSummaryController, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history(), get_scan_summary_by_id() (+12 more)

### Community 3 - "pio_common.py"
Cohesion: 0.05
Nodes (57): audit_split(), cross_split_leakage(), main(), markdown(), pct(), read_image_info(), sequence_adjacency(), sha256() (+49 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.13
Nodes (14): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready(), test_measured_calibrated_or_unlabelled_weights_keep_the_existing_rule() (+6 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (29): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+21 more)

### Community 6 - "routes.jsx"
Cohesion: 0.12
Nodes (34): LoadingScreen(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, AuthCard(), AuthField(), AuthLayout() (+26 more)

### Community 7 - "calibrate"
Cohesion: 0.20
Nodes (10): _allowed_ids(), calibrate(), _failure(), _get_detector(), _scene(), test_marker_gives_scale_and_structured_fields(), test_missing_marker_is_explicit_and_not_a_scale(), test_scale_follows_configured_marker_size() (+2 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.16
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 9 - "AuthController"
Cohesion: 0.15
Nodes (20): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+12 more)

### Community 10 - "Fake"
Cohesion: 0.17
Nodes (37): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+29 more)

### Community 11 - "src/components/index.js"
Cohesion: 0.14
Nodes (11): FeedbackAPI, ContactSupportContent(), FeedbackModal(), Footer(), InfoModal(), PrivacyPolicyContent(), SettingsMenu(), TermsOfServiceContent() (+3 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (40): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+32 more)

### Community 13 - "tracker.js"
Cohesion: 0.26
Nodes (12): run(), blend(), centre(), createTracker(), diag(), smallestFreeLabel(), update(), localDetectionSupported() (+4 more)

### Community 14 - "ScanRow.jsx"
Cohesion: 0.10
Nodes (25): ActionMenu(), Badge(), sizes, tones, STYLE, CONFIG, ScanStatusBadge(), deleteScanSummary() (+17 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.12
Nodes (16): ChickenImageController, health_check(), ChickenImage, ai_status(), create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id() (+8 more)

### Community 16 - "csv"
Cohesion: 0.07
Nodes (31): convert(), main(), _col(), read_first_sheet(), assign_benchmark_splits(), audit_rows(), cmd_audit(), cmd_finalize() (+23 more)

### Community 17 - "Surface.jsx"
Cohesion: 0.09
Nodes (29): ResearchAPI, buttonStyles(), sizes, variants, EmptyState(), tones, PageHeader(), SectionHeading() (+21 more)

### Community 18 - "analyze"
Cohesion: 0.03
Nodes (93): _coerce(), load_params(), ScanParams, candidate_path(), _create_session(), detect(), detect_tiled(), DetectorUnavailable (+85 more)

### Community 19 - "activity_log_route.py"
Cohesion: 0.18
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 20 - "useAuth"
Cohesion: 0.12
Nodes (22): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+14 more)

### Community 21 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 22 - "load_knowledge"
Cohesion: 0.10
Nodes (20): get_reportable_symptoms(), Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom (+12 more)

### Community 23 - "ScanBudget"
Cohesion: 0.12
Nodes (6): Settings, Orchestrator, ScanBudget, TaskResult, test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 24 - "test_weight_selection.py"
Cohesion: 0.14
Nodes (24): ai_weight_enabled(), mark_scale_applied(), verified_scale(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_oil_survives_when_health_is_unavailable(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_confirmed_scale_weight_wins_and_the_original_estimate_is_preserved(), chicken() (+16 more)

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "numpy"
Cohesion: 0.06
Nodes (40): blank_display(), crop_display(), display_region(), find_lcd_fields(), architectures(), c3(), chicken6_attribution(), evaluate() (+32 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "test_enhanced_scan.py"
Cohesion: 0.17
Nodes (7): aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), test_consistency_flags_different_looking_birds_and_always_needs_the_users_word(), test_merged_observation_reports_a_sign_seen_in_both_photos_once_and_keeps_the_best_visibility()

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 31 - "screen_chicken"
Cohesion: 0.20
Nodes (22): ChickenObservation, screen_chicken(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate() (+14 more)

### Community 32 - "ai_prediction_route.py"
Cohesion: 0.11
Nodes (14): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), count_chickens(), BatchPredictionResponseSchema (+6 more)

### Community 33 - "local_verdict"
Cohesion: 0.07
Nodes (35): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), recognise(), Evidence (+27 more)

### Community 34 - "test_enhanced_detection.py"
Cohesion: 0.12
Nodes (20): tile_grid(), _area(), _clip(), display_box(), _framing_status(), _inter(), validate_detections(), b() (+12 more)

### Community 35 - "gemini_image_counter.py"
Cohesion: 0.11
Nodes (11): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+3 more)

### Community 36 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 37 - "v2_common.py"
Cohesion: 0.07
Nodes (30): assign_groups_to_splits(), coco_to_boxes(), mask_to_bbox(), mixture_repeats(), polygon_to_bbox(), propose_clean_crops(), sha256_file(), strict_crop_plan() (+22 more)

### Community 38 - "FastAPI"
Cohesion: 0.05
Nodes (24): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), lifespan(), _log_model_status(), unhandled_exception_handler() (+16 more)

### Community 39 - "gemini_disease_classifier.py"
Cohesion: 0.13
Nodes (14): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+6 more)

### Community 40 - "test_measurement_status.py"
Cohesion: 0.16
Nodes (18): oil_status(), _reason(), weight_status(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), codes(), Row (+10 more)

### Community 41 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 42 - "datetime"
Cohesion: 0.16
Nodes (13): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+5 more)

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.12
Nodes (37): classify_cloudflare_error(), make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result() (+29 more)

### Community 44 - "regression_metrics"
Cohesion: 0.14
Nodes (15): _metrics(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), absolute_percentage_error(), _pairs() (+7 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "Farm.jsx"
Cohesion: 0.10
Nodes (21): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+13 more)

### Community 47 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "user_service.py"
Cohesion: 0.08
Nodes (18): _as_utc(), _hash_token(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_resend_cooldown() (+10 more)

### Community 50 - "UserService"
Cohesion: 0.14
Nodes (5): User, UserService, env(), make_user(), test_a_new_link_replaces_the_old_one()

### Community 51 - "test_output_adapter.py"
Cohesion: 0.18
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 52 - "UserController"
Cohesion: 0.23
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "hashlib"
Cohesion: 0.11
Nodes (21): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), group_bootstrap_ci(), load_slices(), main() (+13 more)

### Community 54 - "test_scan_cv.py"
Cohesion: 0.14
Nodes (25): extract_features(), box(), _client(), _det(), _jpeg(), status(), test_blur_and_darkness_detected(), test_box_extending_past_frame_is_partial() (+17 more)

### Community 55 - "json"
Cohesion: 0.04
Nodes (55): audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), main() (+47 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "AIPredictionService"
Cohesion: 0.11
Nodes (4): AIPredictionService, public_record(), test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 58 - "test_oil_estimator.py"
Cohesion: 0.09
Nodes (27): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+19 more)

### Community 59 - "_fake_world"
Cohesion: 0.28
Nodes (6): _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.10
Nodes (28): est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_beyond_experimental_range_is_unavailable_with_a_specific_reason(), test_boundary_selection_reports_raw_and_processed_range_status_separately(), test_density_and_formulas_live_in_one_module(), test_disabled_flag_never_falls_back_to_the_linear_model_for_out_of_range_weights() (+20 more)

### Community 63 - "evaluate_kaggle_weight.py"
Cohesion: 0.17
Nodes (13): evaluate(), fit_apply(), frame_status(), local_rows(), main(), read(), spread(), build() (+5 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.18
Nodes (17): box(), evaluate(), median(), result(), sizeBandFor(), ev(), DETECT, ENABLED (+9 more)

### Community 65 - "providers.py"
Cohesion: 0.06
Nodes (18): ProviderConfig, extract_json(), build_providers(), make(), ChatCompletionsProvider, CloudflareProvider, _data_url(), ProviderError (+10 more)

### Community 66 - "math"
Cohesion: 0.19
Nodes (13): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), run(), _validate(), is_finite_number(), seg() (+5 more)

### Community 67 - "CameraCaptureModal.jsx"
Cohesion: 0.17
Nodes (12): startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames(), fullscreenElement() (+4 more)

### Community 68 - "test_email_verification_session.py"
Cohesion: 0.10
Nodes (5): EmailNotVerifiedError, EmailVerificationError, test_invalid_and_expired_links_are_rejected_with_distinct_codes(), test_session_failure_keeps_the_account_verified(), test_simultaneous_verification_has_exactly_one_winner()

### Community 69 - "fit_weight_model.py"
Cohesion: 0.23
Nodes (11): design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main(), metrics() (+3 more)

### Community 70 - "test_framing_feedback.py"
Cohesion: 0.20
Nodes (18): guidance(), block(), _upload_text(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther() (+10 more)

### Community 71 - "test_dual_vision.py"
Cohesion: 0.11
Nodes (22): compare(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, run_dual_vision(), budget() (+14 more)

### Community 72 - "io"
Cohesion: 0.12
Nodes (7): save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), save_compressed_image(), should_tile(), split_into_tiles()

### Community 73 - "CameraDetectionOverlay.jsx"
Cohesion: 0.24
Nodes (11): CameraDetectionOverlay(), ScanValidationSummary(), boxToRect(), clampToContainer(), contentRect(), normaliseBox(), SCAN_MODES, STATUS (+3 more)

### Community 74 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 75 - "ChickenObservation"
Cohesion: 0.12
Nodes (8): ImageQuality, Observation, ScaleReading, SceneContext, _capacity_value(), _interpret_analog_dial(), _number(), scene_report()

### Community 76 - "pytest"
Cohesion: 0.12
Nodes (18): average_precision(), counting_by_actual(), counting_metrics(), detection_metrics(), iou_matrix(), match(), over_limit_detection(), test_invalid_measurement_rejected() (+10 more)

### Community 77 - "pytest"
Cohesion: 0.21
Nodes (13): assert_no_leakage(), loo_evaluate(), test_feature_names_cannot_carry_the_target_or_scale_evidence(), _rows(), test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not(), test_grouped_validation_keeps_one_chickens_photos_together(), test_held_out_prediction_never_depends_on_its_own_label(), test_label_unit_conversion() (+5 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.10
Nodes (27): enrich_detections(), assess(), depth_note(), hints(), mask_data(), _quality_reason(), _wanted(), weight_basis() (+19 more)

### Community 79 - "chicken_verifier.py"
Cohesion: 0.31
Nodes (5): _ask_models(), _shrink(), verify_chicken(), _detect_mime_type(), _image_to_data_url()

### Community 80 - "load_settings"
Cohesion: 0.22
Nodes (12): _csv(), _env(), _flag(), _int(), load_settings(), test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped(), test_mistral_is_gone_from_providers_and_routes_even_if_old_env_vars_remain() (+4 more)

### Community 81 - "frameQuality.js"
Cohesion: 0.33
Nodes (7): captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 82 - "journal_entry_route.py"
Cohesion: 0.16
Nodes (14): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+6 more)

### Community 83 - "rate_limit.py"
Cohesion: 0.33
Nodes (3): client_ip(), enforce(), RateLimiter

### Community 84 - "scan_validation_route.py"
Cohesion: 0.09
Nodes (14): get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), iou(), main(), detect(), DetectorUnavailable (+6 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "test_strict_weight_mode.py"
Cohesion: 0.57
Nodes (5): chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental(), test_strict_mode_does_not_affect_measured_or_regression_weights(), test_strict_mode_reports_weight_unavailable_not_an_ai_guess()

### Community 87 - "plainLanguage.js"
Cohesion: 0.14
Nodes (14): Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE, BY_STATUS, HEALTH, healthText() (+6 more)

### Community 88 - "test_scan_integrity.py"
Cohesion: 0.21
Nodes (8): healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), observe(), test_source_storage_preserves_detection_coordinates(), crop_chicken_image(), decode_photo()

### Community 89 - "live.test.mjs"
Cohesion: 0.19
Nodes (8): createAutoCapture(), PHASES, step(), smooth(), cfg, drive(), FRAME, GOOD

### Community 90 - "RegisterUserSchema"
Cohesion: 0.22
Nodes (6): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email()

### Community 91 - "test_v2_notebook.py"
Cohesion: 0.24
Nodes (4): test_config_yaml_matches_notebook_config(), test_every_code_cell_parses(), test_notebook_never_reads_the_test_split_and_never_starts_unprompted(), test_selection_rule_is_present_and_frozen()

### Community 92 - "EditFarmModal.jsx"
Cohesion: 0.10
Nodes (16): react-dom@^19.2.7, sizes, TextField(), DeleteFarmModal(), EditFarmModal(), FarmInfoCard(), emptyPlaceholder(), FarmLocationSelect() (+8 more)

### Community 95 - "cropInfo.test.mjs"
Cohesion: 0.43
Nodes (3): cropFraction(), defaultFill(), MAX_DEFAULT_CROP

### Community 96 - "re"
Cohesion: 0.11
Nodes (11): notebook_labels(), main(), download(), search(), group_key(), parse_stem(), get_disease_recommendation(), _hygiene_only() (+3 more)

### Community 97 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 98 - "OpenRouterVisionError"
Cohesion: 0.28
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 99 - "yolo.js"
Cohesion: 0.42
Nodes (6): detect(), decodeOutput(), filterFalseBoxes(), nms(), overlapShare(), rgbaToTensor()

### Community 100 - "test_automatic_pipeline.py"
Cohesion: 0.43
Nodes (6): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image()

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "reset_cache"
Cohesion: 0.50
Nodes (3): reset_cache(), data(), _env()

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 112 - "roboflow_client.py"
Cohesion: 0.24
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 113 - "apiRequest"
Cohesion: 0.11
Nodes (30): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+22 more)

### Community 121 - "benchmark_distance_consistency.py"
Cohesion: 0.08
Nodes (30): stability(), contour_mask(), classify(), complete(), consistency(), cross_dataset(), distance_set(), fat_oil_propagation() (+22 more)

### Community 130 - "health_observation.py"
Cohesion: 0.08
Nodes (20): map_bounded(), observe_once(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom() (+12 more)

### Community 142 - "health_engine.py"
Cohesion: 0.10
Nodes (14): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), summarize_screening(), _unavailable() (+6 more)

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 165 - "ai_prediction_service.py"
Cohesion: 0.05
Nodes (49): Base, run_migrations_offline(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+41 more)

### Community 170 - "AiScan.jsx"
Cohesion: 0.07
Nodes (48): Button(), ModalShell(), Notice(), Segmented(), AppModal(), sizeMap, QuickScanModal(), SEVERITY_STYLES (+40 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.06
Nodes (34): _fit_allometric(), main(), _write(), record_of(), estimate_oil(), chicken(), data(), _fresh_engine() (+26 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.10
Nodes (38): ask_secondary(), combine(), validate(), enabled(), resolve(), checker_for(), run(), _count_check() (+30 more)

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.10
Nodes (34): _area(), overlap(), verify_group_count(), _long_side(), recover(), signals(), uncovered_weak(), box() (+26 more)

### Community 183 - "EmailService"
Cohesion: 0.09
Nodes (12): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _session_response(), _set_session_cookie(), _welcome_email_task_for(), FeedbackController, submit_feedback() (+4 more)

### Community 186 - "test_research_scripts.py"
Cohesion: 0.06
Nodes (48): _resolve_ssl_ca_path(), assert_prompt_leak_free(), build_prompt(), recorded_ai_baseline(), run_live(), run_offline(), classify(), fetch_api() (+40 more)

### Community 187 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.08
Nodes (54): ResearchSample, ResearchSampleEvent, approved_research_csv(), review_research_sample(), _ai_estimate(), _apply(), approved_rows(), _basis() (+46 more)

### Community 192 - "photo_predictions"
Cohesion: 0.09
Nodes (24): _maybe_warm_detector(), warm(), depth_features(), depth_map(), enabled(), estimate(), input_size(), release() (+16 more)

### Community 193 - "AIPredictionService"
Cohesion: 0.12
Nodes (37): ScanPhoto, bench_pipe(), DetectionService, mask_summary(), rejection_message(), test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other() (+29 more)

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.09
Nodes (27): allometric_problems(), artifact_problems(), consistency_problems(), enabled(), _estimate(), estimate_fat_oil(), experimental_range(), extrapolation_enabled() (+19 more)

### Community 198 - "model_registry.py"
Cohesion: 0.23
Nodes (11): main(), measure(), photos_of(), approve(), listing(), main(), _paths(), _read() (+3 more)

### Community 201 - "gemini_client.py"
Cohesion: 0.10
Nodes (17): test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError (+9 more)

### Community 206 - "argparse"
Cohesion: 0.06
Nodes (32): get_orchestrator(), default_live_estimator(), dual_vision_report(), main(), _mean(), render_markdown(), summarise_live(), collect() (+24 more)

### Community 207 - "test_regression_workflow.py"
Cohesion: 0.14
Nodes (15): last_problems(), load_model(), model_problems(), predict_weight(), _unavailable(), model_diagnostics(), estimate_weight(), test_model_diagnostics_report_the_missing_weight_model_without_secrets() (+7 more)

### Community 208 - "extract_roi"
Cohesion: 0.13
Nodes (16): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+8 more)

### Community 213 - "distance_features.py"
Cohesion: 0.17
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling(), test_relative_depth_is_never_metric() (+1 more)

### Community 218 - "classify"
Cohesion: 0.22
Nodes (5): approved_models(), compatible_models(), _out(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 219 - "react"
Cohesion: 0.08
Nodes (27): NotificationAPI, AppLayout(), readCollapsed(), BottomNav(), MiniAvatar(), NotificationsMenu(), timeAgo(), ProfileMenu() (+19 more)

### Community 221 - "test_scale_reading.py"
Cohesion: 0.11
Nodes (30): interpret_scale_display(), analog(), _attach(), Chick, raw(), test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used() (+22 more)

### Community 222 - "ai_prediction_service.py"
Cohesion: 0.03
Nodes (35): FarmController, upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade() (+27 more)

### Community 227 - "fat_oil_training.py"
Cohesion: 0.08
Nodes (19): individual_yield_pct(), oil_mass_from_yield(), oil_volume_ml(), truncate_weight_kg(), build_allometric_artifact(), build_artifact(), fit_allometric(), fit_interp() (+11 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.10
Nodes (44): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), OilText(), Toggle() (+36 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.14
Nodes (10): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_angle_geometry_and_unknown_state(), test_approved_angle_model_and_experimental_flag_ordering(), test_out_of_range_weight_is_not_extrapolated_into_fat_and_oil(), test_provenance_matches_the_authoritative_selector(), test_provenance_records_every_required_field() (+2 more)

### Community 231 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

## Knowledge Gaps
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `agents.py`, `chicken_image_route.py`, `analyze`, `test_weight_selection.py`, `test_enhanced_scan.py`, `ai_prediction_route.py`, `test_enhanced_detection.py`, `test_farm_scenes.py`, `ai_prediction_service.py`, `FastAPI`, `gemini_disease_classifier.py`, `test_measurement_status.py`, `datetime`, `test_fat_oil_engine.py`, `test_oil_estimator.py`, `test_fat_oil_allometric.py`, `AIPredictionService`, `gemini_client.py`, `test_pipeline_integration.py`, `test_strict_weight_mode.py`, `test_scan_integrity.py`, `test_scale_reading.py`, `OpenRouterVisionError`, `test_automatic_pipeline.py`, `test_distance_robust.py`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 76 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 76 INFERRED edges - model-reasoned connections that need verification._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11092436974789915 - nodes in this community are weakly interconnected._
- **Why does `screen_chicken()` connect `screen_chicken` to `agents.py`, `AIPredictionService`, `test_farm_scenes.py`, `ai_prediction_service.py`, `test_measurement_status.py`, `Fake`, `ChickenObservation`, `health_engine.py`, `load_knowledge`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13090418353576247 - nodes in this community are weakly interconnected._
- **Why does `User` connect `UserService` to `AIPredictionService`, `test_email_verification_session.py`, `ai_prediction_service.py`, `test_abstract_email_service.py`, `gemini_client.py`, `test_regression_workflow.py`, `user_service.py`, `analyze`, `test_scan_integrity.py`, `RegisterUserSchema`, `test_research_collection.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.10726950354609929 - nodes in this community are weakly interconnected._