# Graph Report - Poultry Scanner  (2026-12-15)

## Corpus Check
- 567 files · ~287,529 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 20 file(s) not represented in the graph (top: (none) 7, .onnx 3, .ipynb 2)

## Summary
- 4648 nodes · 13636 edges · 143 communities (136 shown, 7 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 643 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9b02b83c`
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
- pipeline.py
- test_abstract_email_service.py
- AuthController
- Fake
- src/components/index.js
- frontend/package.json
- live.test.mjs
- ScanDetailModal.jsx
- chicken_image_route.py
- csv
- Button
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
- test_scan_cv.py
- gemini_image_counter.py
- useLiveValidation.js
- FastAPI
- test_scan_photos.py
- gemini_disease_classifier.py
- test_measurement_status.py
- psgcApi.js
- datetime
- test_ai_orchestrator.py
- regression_metrics
- pio_v2/training_config.yaml
- Farm.jsx
- photo_storage.py
- prepare-live-assets.mjs
- user_service.py
- UserService
- test_output_adapter.py
- UserController
- hashlib
- typing
- json
- .oxlintrc.json
- AIPredictionService
- test_oil_estimator.py
- _fake_world
- vercel.json
- test_fat_oil_allometric.py
- time
- useLocalDetection.js
- providers.py
- math
- CameraCaptureModal.jsx
- BottomNav.jsx
- fit_weight_model.py
- main.py
- test_dual_vision.py
- io
- CameraDetectionOverlay.jsx
- display_region
- ChickenObservation
- pytest
- pytest
- test_pipeline_integration.py
- chicken_verifier.py
- load_settings
- frameQuality.js
- journal_entry_route.py
- rate_limit.py
- argparse
- guards
- test_strict_weight_mode.py
- ask_secondary
- counting.py
- gate.py
- scale_reader.py
- ImageQualityError
- import_csv
- cropInfo.test.mjs
- scripts
- UnionFind
- OpenRouterVisionError
- verify_group_count
- test_automatic_pipeline.py
- _scene
- export
- post
- smoke
- ordered_image_results
- pilot
- _capacity_value
- inits
- fake
- roboflow_client.py
- apiRequest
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
- cv2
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
2. `react` - 75 edges
3. `ScanParams` - 74 edges
4. `react-icons` - 69 edges
5. `analyze()` - 66 edges
6. `Fake` - 63 edges
7. `Base` - 54 edges
8. `ScanSession` - 53 edges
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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (143 total, 7 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.12
Nodes (22): ScanSummaryController, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history(), get_scan_summary_by_id() (+14 more)

### Community 3 - "pio_common.py"
Cohesion: 0.05
Nodes (45): box_iou_norm(), count_bucket(), count_distribution(), dhash(), group_key(), LabelReport, list_images(), near_duplicate_pairs() (+37 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.13
Nodes (15): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready() (+7 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (29): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+21 more)

### Community 6 - "routes.jsx"
Cohesion: 0.13
Nodes (31): LoadingScreen(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, AuthCard(), AuthField(), AuthLayout() (+23 more)

### Community 7 - "pipeline.py"
Cohesion: 0.06
Nodes (37): _resolve_ssl_ca_path(), _allowed_ids(), calibrate(), _failure(), _get_detector(), _coerce(), load_params(), drop_weak_when_confident() (+29 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.11
Nodes (24): AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production() (+16 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (24): AuthController, _session_response(), _set_session_cookie(), forgot_password(), get_current_user(), google_login(), login(), logout() (+16 more)

### Community 10 - "Fake"
Cohesion: 0.18
Nodes (36): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+28 more)

### Community 11 - "src/components/index.js"
Cohesion: 0.14
Nodes (11): FeedbackAPI, ContactSupportContent(), FeedbackModal(), Footer(), InfoModal(), PrivacyPolicyContent(), SettingsMenu(), TermsOfServiceContent() (+3 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (37): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+29 more)

### Community 13 - "live.test.mjs"
Cohesion: 0.15
Nodes (17): detect(), cfg, FRAME, GOOD, run(), blend(), centre(), createTracker() (+9 more)

### Community 14 - "ScanDetailModal.jsx"
Cohesion: 0.07
Nodes (25): createScanSession(), deleteScanSession(), getScanSessionById(), getScanSessionsByFarm(), formatDate(), formatScanType(), RecentScansTable(), useRecentScans() (+17 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.20
Nodes (9): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+1 more)

### Community 16 - "csv"
Cohesion: 0.04
Nodes (73): main(), measure(), photos_of(), convert(), list_archive(), main(), benchmark_hashes(), collect_domain_a() (+65 more)

### Community 17 - "Button"
Cohesion: 0.05
Nodes (61): Badge(), sizes, tones, Button(), buttonStyles(), sizes, variants, EmptyState() (+53 more)

### Community 18 - "analyze"
Cohesion: 0.04
Nodes (70): _maybe_warm_detector(), warm(), ScanParams, candidate_path(), _create_session(), detect(), detect_tiled(), enhance() (+62 more)

### Community 19 - "activity_log_route.py"
Cohesion: 0.18
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 20 - "useAuth"
Cohesion: 0.13
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 21 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 22 - "load_knowledge"
Cohesion: 0.10
Nodes (20): get_reportable_symptoms(), Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom (+12 more)

### Community 23 - "ScanBudget"
Cohesion: 0.11
Nodes (8): Settings, extract_json(), Orchestrator, ScanBudget, TaskResult, test_extract_json_handles_fences_and_prose(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 24 - "test_weight_selection.py"
Cohesion: 0.09
Nodes (34): ai_weight_enabled(), parse_record(), record_of(), signals_from(), mark_scale_applied(), verified_scale(), test_oil_survives_when_health_is_unavailable(), chicken() (+26 more)

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "numpy"
Cohesion: 0.04
Nodes (62): classify(), complete(), consistency(), cross_dataset(), fat_oil_propagation(), kaggle_configs(), frame_cons(), put() (+54 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "test_enhanced_scan.py"
Cohesion: 0.17
Nodes (11): aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other(), test_centimetres_use_each_photos_own_scale_never_the_other_photos() (+3 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 31 - "screen_chicken"
Cohesion: 0.16
Nodes (27): screen_chicken(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities() (+19 more)

### Community 32 - "ai_prediction_route.py"
Cohesion: 0.13
Nodes (12): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema (+4 more)

### Community 33 - "local_verdict"
Cohesion: 0.15
Nodes (21): recognise(), Evidence, local_verdict(), LocalVerdict, settle(), ev(), _jpeg(), test_a_confident_box_the_classifier_disagrees_with_is_not_trusted_alone() (+13 more)

### Community 34 - "test_scan_cv.py"
Cohesion: 0.05
Nodes (60): tile_grid(), extract_features(), guidance(), block(), _upload_text(), _area(), _clip(), display_box() (+52 more)

### Community 35 - "gemini_image_counter.py"
Cohesion: 0.12
Nodes (12): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), _get_image_dimensions(), _iou_and_containment() (+4 more)

### Community 36 - "useLiveValidation.js"
Cohesion: 0.21
Nodes (14): validateScanImage(), frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance() (+6 more)

### Community 37 - "FastAPI"
Cohesion: 0.10
Nodes (19): ChickenImage, DetectedChicken, Farm, ScanSession, export_measurements(), scanner_accuracy(), ChickenImageService, _is_inside_static() (+11 more)

### Community 38 - "test_scan_photos.py"
Cohesion: 0.07
Nodes (20): _detect_ssl_mode(), _ensure_database_exists(), get_db(), get_current_user_id(), optional_user_id(), ai_status(), BoundingBox, ChickenDetection (+12 more)

### Community 39 - "gemini_disease_classifier.py"
Cohesion: 0.14
Nodes (13): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+5 more)

### Community 40 - "test_measurement_status.py"
Cohesion: 0.21
Nodes (13): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+5 more)

### Community 41 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 42 - "datetime"
Cohesion: 0.18
Nodes (12): NotificationController, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read(), _own_notification() (+4 more)

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "regression_metrics"
Cohesion: 0.11
Nodes (17): needs(), validate_landmarks(), main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors() (+9 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "Farm.jsx"
Cohesion: 0.20
Nodes (10): buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm(), useFarm() (+2 more)

### Community 47 - "photo_storage.py"
Cohesion: 0.09
Nodes (22): get_chicken_crop_file(), get_scan_photo_file(), list_scan_photos(), _respond(), main(), ScanPhotoService, test_durable_storage_is_off_without_credentials(), _cloudinary() (+14 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "user_service.py"
Cohesion: 0.08
Nodes (16): _as_utc(), EmailNotVerifiedError, EmailVerificationError, _hash_token(), _Commitless, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_resend_cooldown() (+8 more)

### Community 50 - "UserService"
Cohesion: 0.08
Nodes (12): User, UserService, env(), make_user(), test_a_new_link_replaces_the_old_one(), test_invalid_and_expired_links_are_rejected_with_distinct_codes(), test_session_failure_keeps_the_account_verified(), test_simultaneous_verification_has_exactly_one_winner() (+4 more)

### Community 51 - "test_output_adapter.py"
Cohesion: 0.17
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 52 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "hashlib"
Cohesion: 0.09
Nodes (21): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), load_slices(), main(), file_sha256() (+13 more)

### Community 54 - "typing"
Cohesion: 0.12
Nodes (14): FarmController, downgrade(), upgrade(), create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms() (+6 more)

### Community 55 - "json"
Cohesion: 0.04
Nodes (54): detect(), enabled(), model_status(), audit(), main(), probe_image(), probe_video(), sha256() (+46 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "AIPredictionService"
Cohesion: 0.10
Nodes (5): AIPredictionService, public_record(), depth_note(), test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 58 - "test_oil_estimator.py"
Cohesion: 0.09
Nodes (26): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+18 more)

### Community 59 - "_fake_world"
Cohesion: 0.28
Nodes (6): _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.09
Nodes (30): data(), _env(), est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_beyond_experimental_range_is_unavailable_with_a_specific_reason(), test_boundary_selection_reports_raw_and_processed_range_status_separately() (+22 more)

### Community 63 - "time"
Cohesion: 0.10
Nodes (19): get_scan_params(), validate_scan_image(), _validation_capacity(), audit_split(), cross_split_leakage(), main(), markdown(), pct() (+11 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.15
Nodes (21): box(), evaluate(), median(), result(), sizeBandFor(), ev(), DETECT, ENABLED (+13 more)

### Community 65 - "providers.py"
Cohesion: 0.07
Nodes (17): ProviderConfig, build_providers(), make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _data_url(), ProviderError (+9 more)

### Community 66 - "math"
Cohesion: 0.25
Nodes (10): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), seg(), test_centimetres_only_with_calibration(), test_ellipsoid_formula_and_invalid_inputs(), test_fusion_needs_session_calibration_and_consistent_lengths() (+2 more)

### Community 67 - "CameraCaptureModal.jsx"
Cohesion: 0.12
Nodes (20): CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+12 more)

### Community 68 - "BottomNav.jsx"
Cohesion: 0.14
Nodes (14): App(), AppLayout(), readCollapsed(), BottomNav(), ProfileMenu(), QuickScanModal(), BrandMark(), Sidebar() (+6 more)

### Community 69 - "fit_weight_model.py"
Cohesion: 0.21
Nodes (11): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+3 more)

### Community 70 - "main.py"
Cohesion: 0.09
Nodes (11): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), PublicStaticFiles, unhandled_exception_handler(), runtime() (+3 more)

### Community 71 - "test_dual_vision.py"
Cohesion: 0.12
Nodes (22): compare(), enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence, run_dual_vision() (+14 more)

### Community 72 - "io"
Cohesion: 0.06
Nodes (21): DetectionController, count_chickens(), healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission() (+13 more)

### Community 73 - "CameraDetectionOverlay.jsx"
Cohesion: 0.17
Nodes (14): AccuracyNotice(), CameraDetectionOverlay(), PHASE_LABELS, ScanningView(), ScanValidationSummary(), boxToRect(), clampToContainer(), contentRect() (+6 more)

### Community 74 - "display_region"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 75 - "ChickenObservation"
Cohesion: 0.14
Nodes (6): ChickenObservation, ImageQuality, Observation, ScaleReading, SceneContext, scene_report()

### Community 76 - "pytest"
Cohesion: 0.13
Nodes (16): average_precision(), counting_by_actual(), counting_metrics(), detection_metrics(), iou_matrix(), match(), over_limit_detection(), box() (+8 more)

### Community 77 - "pytest"
Cohesion: 0.18
Nodes (15): test_invalid_measurement_rejected(), test_error_range_scales_with_weight_error(), test_fixed_assumption_is_retired_and_research_regression_is_used(), test_oil_yield_formula(), test_regression_metrics_known_values(), _rows(), test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not(), test_discovers_all_supported_extensions_and_ignores_others() (+7 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.13
Nodes (26): assess(), hints(), _quality_reason(), weight_basis(), chicken(), det(), _dv_orch(), seg() (+18 more)

### Community 79 - "chicken_verifier.py"
Cohesion: 0.19
Nodes (9): cv(), main(), metrics(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_verifier_parses_answers_and_ignores_garbage(), _parse(), _shrink() (+1 more)

### Community 80 - "load_settings"
Cohesion: 0.23
Nodes (10): _csv(), _env(), _flag(), _int(), load_settings(), test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped(), test_mistral_is_gone_from_providers_and_routes_even_if_old_env_vars_remain() (+2 more)

### Community 81 - "frameQuality.js"
Cohesion: 0.33
Nodes (7): captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 82 - "journal_entry_route.py"
Cohesion: 0.17
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 83 - "rate_limit.py"
Cohesion: 0.33
Nodes (3): client_ip(), enforce(), RateLimiter

### Community 84 - "argparse"
Cohesion: 0.07
Nodes (22): main(), run(), iou(), main(), main(), count_inside(), groups(), main() (+14 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "test_strict_weight_mode.py"
Cohesion: 0.57
Nodes (5): chicken(), pred(), test_default_keeps_ai_estimate_as_labelled_experimental(), test_strict_mode_does_not_affect_measured_or_regression_weights(), test_strict_mode_reports_weight_unavailable_not_an_ai_guess()

### Community 87 - "ask_secondary"
Cohesion: 0.12
Nodes (13): ask_secondary(), combine(), validate(), checker_for(), run(), _count_check(), _vision_check(), orch_with() (+5 more)

### Community 88 - "counting.py"
Cohesion: 0.19
Nodes (7): _area(), overlap(), corroborated(), _long_side(), signals(), uncovered_weak(), test_a_clean_standard_result_triggers_no_recovery()

### Community 89 - "gate.py"
Cohesion: 0.22
Nodes (6): _crop_score(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor()

### Community 90 - "scale_reader.py"
Cohesion: 0.21
Nodes (7): test_one_request_per_photo_cached_and_failures_not_cached(), test_parse_handles_fences_and_garbage(), _ask_models(), parse(), read_scale(), _shrink(), _text()

### Community 91 - "ImageQualityError"
Cohesion: 0.18
Nodes (3): mask_summary(), rejection_message(), ImageQualityError

### Community 92 - "import_csv"
Cohesion: 0.28
Nodes (6): import_csv(), _num(), parse_row(), RowError, test_predicted_fat_and_oil_never_enter_the_research_export(), test_row_validation_catches_unit_mistakes_and_impossible_oil()

### Community 95 - "cropInfo.test.mjs"
Cohesion: 0.53
Nodes (3): cropFraction(), defaultFill(), MAX_DEFAULT_CROP

### Community 96 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, lint, prebuild, predev, prepare:live, preview (+1 more)

### Community 97 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 98 - "OpenRouterVisionError"
Cohesion: 0.22
Nodes (6): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, observe_batch_openrouter(), OpenRouterVisionError

### Community 99 - "verify_group_count"
Cohesion: 0.33
Nodes (4): verify_group_count(), test_a_failing_or_silent_ai_check_leaves_the_local_count_alone(), test_ai_count_is_not_asked_when_recovery_left_no_doubt(), test_ai_count_is_recorded_and_disagreement_is_visible()

### Community 100 - "test_automatic_pipeline.py"
Cohesion: 0.24
Nodes (8): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), test_marker_scale_is_recovered(), env()

### Community 101 - "_scene"
Cohesion: 0.33
Nodes (5): _scene(), test_branches_are_separate_and_original_is_untouched(), test_invalid_crops_raise_instead_of_returning_the_whole_photo(), test_roi_rejects_misaligned_mask_and_anchor_is_explicit(), test_roi_without_mask_is_plain_crop_and_says_so()

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "ordered_image_results"
Cohesion: 0.33
Nodes (3): test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), ordered_image_results()

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "_capacity_value"
Cohesion: 0.50
Nodes (3): _capacity_value(), _interpret_analog_dial(), _number()

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 112 - "roboflow_client.py"
Cohesion: 0.25
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 113 - "apiRequest"
Cohesion: 0.10
Nodes (34): apiBlob(), apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+26 more)

### Community 130 - "health_observation.py"
Cohesion: 0.09
Nodes (18): map_bounded(), test_all_vision_providers_down_yields_no_fabricated_observation(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom() (+10 more)

### Community 142 - "health_engine.py"
Cohesion: 0.10
Nodes (14): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), summarize_screening(), _unavailable() (+6 more)

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 165 - "ai_prediction_service.py"
Cohesion: 0.05
Nodes (35): Base, run_migrations_offline(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+27 more)

### Community 170 - "AiScan.jsx"
Cohesion: 0.08
Nodes (36): Segmented(), SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), EnhancedScanFlow() (+28 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.08
Nodes (22): _fit_allometric(), main(), _write(), reset_cache(), estimate_oil(), data(), _fresh_engine(), _models() (+14 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.21
Nodes (24): resolve(), box(), run(), scores(), test_a_checker_that_raises_leaves_the_count_uncertain(), boom(), test_a_single_box_is_untouched_and_costs_no_classifier_call(), test_ambiguity_resolved_by_vision_passes_and_is_labelled_as_vision_verified() (+16 more)

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.16
Nodes (24): recover(), box(), fake_detector(), grid(), _recognised(), test_a_lone_weak_tile_box_without_a_standard_weak_box_is_not_added(), test_a_weak_box_inside_an_accepted_chicken_is_not_a_missed_chicken(), test_a_weak_box_is_promoted_only_when_an_independent_pass_agrees() (+16 more)

### Community 183 - "EmailService"
Cohesion: 0.11
Nodes (9): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), FeedbackController, submit_feedback(), FeedbackSchema, app_url() (+1 more)

### Community 186 - "test_research_scripts.py"
Cohesion: 0.05
Nodes (58): assert_prompt_leak_free(), build_prompt(), default_live_estimator(), run(), dual_vision_report(), main(), _mean(), _metrics() (+50 more)

### Community 187 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.06
Nodes (63): ResearchSample, ResearchSampleEvent, approved_research_csv(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), review_research_sample() (+55 more)

### Community 192 - "cv2"
Cohesion: 0.06
Nodes (39): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+31 more)

### Community 193 - "AIPredictionService"
Cohesion: 0.16
Nodes (31): DetectorUnavailable, DetectionService, test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_quick_scan_is_labelled_and_uses_features_when_the_outline_is_reliable(), test_retaking_the_top_photo_replaces_only_that_photo(), test_side_plus_top_gives_one_chicken_with_both_views_and_one_vision_request(), test_top_photo_before_the_side_photo_is_refused(), test_without_a_reliable_outline_the_ai_gets_no_invented_facts() (+23 more)

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.09
Nodes (26): allometric_problems(), artifact_problems(), consistency_problems(), enabled(), _estimate(), estimate_fat_oil(), experimental_range(), extrapolation_enabled() (+18 more)

### Community 198 - "model_registry.py"
Cohesion: 0.47
Nodes (7): approve(), listing(), main(), _paths(), _read(), rollback(), test_candidate_approval_archives_the_previous_model_and_rollback_restores_it()

### Community 201 - "gemini_client.py"
Cohesion: 0.13
Nodes (13): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_carry_no_assumed_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+5 more)

### Community 206 - "argparse"
Cohesion: 0.07
Nodes (26): get_orchestrator(), collect(), main(), outcome(), load_rows(), main(), main(), secondary_read() (+18 more)

### Community 207 - "test_regression_workflow.py"
Cohesion: 0.14
Nodes (17): last_problems(), load_model(), predict_weight(), _unavailable(), estimate_weight(), _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts(), test_evaluation_script_reports_methods_and_distance_consistency() (+9 more)

### Community 208 - "extract_roi"
Cohesion: 0.17
Nodes (11): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+3 more)

### Community 213 - "distance_features.py"
Cohesion: 0.16
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling(), test_relative_depth_is_never_metric() (+1 more)

### Community 218 - "classify"
Cohesion: 0.22
Nodes (5): approved_models(), compatible_models(), _out(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 219 - "react"
Cohesion: 0.10
Nodes (17): NotificationAPI, MiniAvatar(), NotificationsMenu(), timeAgo(), PoultryScanLoader(), useNotifications(), ProfileAPI, Avatar() (+9 more)

### Community 221 - "test_scale_reading.py"
Cohesion: 0.17
Nodes (24): interpret_scale_display(), analog(), _attach(), Chick, raw(), test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used() (+16 more)

### Community 222 - "ai_prediction_service.py"
Cohesion: 0.04
Nodes (16): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), _add() (+8 more)

### Community 227 - "fat_oil_training.py"
Cohesion: 0.08
Nodes (20): individual_yield_pct(), oil_mass_from_yield(), oil_volume_ml(), truncate_weight_kg(), build_allometric_artifact(), build_artifact(), fit_allometric(), fit_interp() (+12 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (57): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb(), OilText() (+49 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.12
Nodes (13): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_angle_geometry_and_unknown_state(), test_approved_angle_model_and_experimental_flag_ordering(), test_benchmark_loco_never_trains_on_the_held_out_chicken(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_observer_outage_is_reported_unavailable_never_as_an_estimate() (+5 more)

### Community 231 - "assess"
Cohesion: 0.18
Nodes (8): assess(), _result(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor(), test_weight_problems_do_not_block_health_screening()

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `agents.py`, `decide_market_readiness`, `pipeline.py`, `test_weight_selection.py`, `test_enhanced_scan.py`, `ai_prediction_route.py`, `test_scan_cv.py`, `test_farm_scenes.py`, `ai_prediction_service.py`, `test_scan_photos.py`, `FastAPI`, `gemini_disease_classifier.py`, `test_measurement_status.py`, `datetime`, `test_fat_oil_engine.py`, `test_oil_estimator.py`, `test_fat_oil_allometric.py`, `AIPredictionService`, `io`, `gemini_client.py`, `test_pipeline_integration.py`, `test_strict_weight_mode.py`, `scale_reader.py`, `test_scale_reading.py`, `OpenRouterVisionError`, `test_automatic_pipeline.py`, `test_distance_robust.py`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 76 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 76 INFERRED edges - model-reasoned connections that need verification._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11092436974789915 - nodes in this community are weakly interconnected._
- **Why does `ScanSession` connect `FastAPI` to `ScanSessionController`, `AIPredictionService`, `ScanSummaryController`, `test_automatic_pipeline.py`, `ai_prediction_service.py`, `test_scan_photos.py`, `pipeline.py`, `io`, `gemini_client.py`, `test_regression_workflow.py`, `journal_entry_route.py`, `AIPredictionService`, `_fake_world`, `test_enhanced_scan.py`, `test_research_collection.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `analyze()` connect `cv2` to `local_verdict`, `test_scan_cv.py`, `verify_group_count`, `test_automatic_pipeline.py`, `test_segmentation.py`, `ai_prediction_service.py`, `pipeline.py`, `test_regression_workflow.py`, `test_verified_count.py`, `analyze`, `argparse`, `test_group_limit_and_recovery.py`, `ImageQualityError`, `time`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.12403100775193798 - nodes in this community are weakly interconnected._