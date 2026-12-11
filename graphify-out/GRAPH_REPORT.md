# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 412 files · ~158,597 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 6, .onnx 2, .css 2)

## Summary
- 2834 nodes · 8014 edges · 129 communities (94 shown, 35 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 362 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `94060441`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- test_segmentation.py
- CameraDetectionOverlay.jsx
- test_email_verification_session.py
- sqlalchemy
- AuthController
- frontend/package.json
- react
- Register.jsx
- test_abstract_email_service.py
- FarmController
- chicken_image_route.py
- src/components/index.js
- verificationMachine.js
- Profile.jsx
- project.yml
- Surface.jsx
- user_service.py
- load_knowledge
- AIPredictionService
- gemini_disease_classifier.py
- gemini_image_counter.py
- health_observation.py
- avatarIcons.jsx
- test_enhanced_detection.py
- UserController
- agents.py
- psgcApi.js
- AiScan.jsx
- openrouter_vision.py
- apiRequest
- env.py
- test_health_engine.py
- activity_log_route.py
- test_scan_cv.py
- .oxlintrc.json
- test_ai_orchestrator.py
- ResultsView.jsx
- orchestrator.py
- vercel.json
- detector.py
- UserService
- datetime
- test_farm_scenes.py
- FarmList.jsx
- auth_controller.py
- test_scan_validation_integration.py
- pytest
- detection_service.py
- scene_context.py
- torch_reference_detector.py
- research_data.py
- Provider
- providers.py
- Dashboard.jsx
- numpy
- health_engine.py
- os
- RegisterUserSchema
- test_scale_reading.py
- test_scan_integrity.py
- weight_model.py
- ref_node_assert
- useLiveValidation.js
- main.py
- math
- NeuronLedger
- ScanDetailModal.jsx
- CameraCaptureModal.jsx
- ai_prediction_route.py
- test_scan_integrity.py
- test_enhanced_scan.py
- test_framing_feedback.py
- test_measurement_status.py
- auth_middleware.py
- csv
- analyze
- scan_validation_route.py
- sqlalchemy_orm
- evaluate_health_screening.py
- test_single_mode_counting.py
- FastAPI
- os
- test_validate_endpoint.py
- map_bounded
- EnhancedScanFlow.jsx
- roboflow_client.py
- test_plain_language.py
- ScanValidationSummary.jsx
- chicken_verifier.py
- ModalShell.jsx
- query

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 79 edges
2. `AIPredictionService` - 75 edges
3. `react` - 71 edges
4. `Fake` - 53 edges
5. `screen_chicken()` - 52 edges
6. `apiRequest()` - 50 edges
7. `UserService` - 40 edges
8. `analyze()` - 39 edges
9. `DetectionService` - 37 edges
10. `react-router-dom` - 36 edges

## Surprising Connections (you probably didn't know these)
- `test_registry_lists_candidates_under_their_own_kind()` --calls--> `listing()`  [INFERRED]
  backend/tests/test_regression_workflow.py → backend/scripts/model_registry.py
- `test_parse_handles_fences_and_garbage()` --calls--> `parse()`  [EXTRACTED]
  backend/tests/test_scale_reading.py → backend/utils/scale_reader.py
- `_attach()` --indirect_call--> `b()`  [INFERRED]
  backend/tests/test_scale_reading.py → backend/tests/test_enhanced_detection.py
- `FarmService` --uses--> `Farm`  [INFERRED]
  backend/services/farm_service.py → backend/models/farm.py
- `test_summary_does_not_count_low_confidence_findings_as_disease()` --uses--> `ScanSummaryService`  [INFERRED]
  backend/tests/test_market_and_corrections.py → backend/services/scan_summary_service.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenCard.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`

## Communities (129 total, 35 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.10
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.12
Nodes (16): ScanSessionController, ScanSession, ScanStatus, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm() (+8 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.09
Nodes (21): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+13 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.13
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.07
Nodes (32): available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), attach_segmentation(), available(), available_sam() (+24 more)

### Community 6 - "CameraDetectionOverlay.jsx"
Cohesion: 0.39
Nodes (8): CameraDetectionOverlay(), ResultsView(), boxToRect(), clampToContainer(), clampToRect(), contentRect(), detectionToNorm(), normaliseBox()

### Community 7 - "test_email_verification_session.py"
Cohesion: 0.09
Nodes (4): EmailNotVerifiedError, EmailVerificationError, env(), test_simultaneous_verification_has_exactly_one_winner()

### Community 8 - "sqlalchemy"
Cohesion: 0.04
Nodes (15): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade() (+7 more)

### Community 9 - "AuthController"
Cohesion: 0.13
Nodes (20): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+12 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.06
Nodes (40): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+32 more)

### Community 11 - "react"
Cohesion: 0.14
Nodes (11): SettingsMenu(), SEVERITY_STYLES, ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE (+3 more)

### Community 12 - "Register.jsx"
Cohesion: 0.08
Nodes (31): LoadingScreen(), HomeRedirect(), ProtectedRoute(), checkServerHealth(), forgotPassword(), resendVerification(), resetPassword(), verifyResetCode() (+23 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.14
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 14 - "FarmController"
Cohesion: 0.10
Nodes (15): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), BoundingBox (+7 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (11): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+3 more)

### Community 16 - "src/components/index.js"
Cohesion: 0.07
Nodes (23): FeedbackAPI, AppLayout(), ModalShell(), tones, AppModal(), sizeMap, variantConfig, BottomNav() (+15 more)

### Community 17 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 18 - "Profile.jsx"
Cohesion: 0.10
Nodes (17): NotificationAPI, Button(), buttonStyles(), sizes, variants, NotificationsMenu(), timeAgo(), ProfileMenu() (+9 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 21 - "user_service.py"
Cohesion: 0.11
Nodes (14): _as_utc(), _hash_token(), _Commitless, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_resend_cooldown(), test_strong_password_accepted(), test_token_is_stored_hashed_and_differs_from_the_link_token() (+6 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.10
Nodes (7): AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), healthy_observation(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_quota_retry_replaces_previous_rows()

### Community 25 - "gemini_disease_classifier.py"
Cohesion: 0.13
Nodes (13): _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache(), _parse_framing() (+5 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.10
Nodes (13): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+5 more)

### Community 28 - "health_observation.py"
Cohesion: 0.12
Nodes (20): ChickenObservation, good_item(), test_one_invalid_item_only_affects_that_chicken(), test_parse_discards_fields_the_model_must_not_supply(), test_parse_rejects_bad_json_wrong_count_and_bad_ids(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one() (+12 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.14
Nodes (10): MiniAvatar(), PoultryScanLoader(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar() (+2 more)

### Community 30 - "test_enhanced_detection.py"
Cohesion: 0.12
Nodes (19): tile_grid(), _area(), _clip(), display_box(), _framing_status(), _inter(), validate_detections(), b() (+11 more)

### Community 31 - "UserController"
Cohesion: 0.19
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 32 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.13
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+8 more)

### Community 35 - "openrouter_vision.py"
Cohesion: 0.13
Nodes (14): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+6 more)

### Community 36 - "apiRequest"
Cohesion: 0.14
Nodes (27): apiRequest(), BASE_URL, downloadResearchCsv(), failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+19 more)

### Community 38 - "env.py"
Cohesion: 0.11
Nodes (24): Base, run_migrations_offline(), run_migrations_online(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade() (+16 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.28
Nodes (16): screen_chicken(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate(), test_hidden_regions_are_never_classified_healthy(), test_invalid_or_missing_model_output_is_rescan_never_healthy() (+8 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.16
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.11
Nodes (28): calibrate(), _get_detector(), extract_features(), jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), box() (+20 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "ResultsView.jsx"
Cohesion: 0.06
Nodes (10): AccuracyNotice(), METHODS, PHASE_LABELS, ScanningView(), VIEWS, getScanSessionsByFarm(), formatDate(), formatScanType() (+2 more)

### Community 46 - "orchestrator.py"
Cohesion: 0.08
Nodes (20): _csv(), _env(), _flag(), _int(), load_settings(), Settings, extract_json(), Orchestrator (+12 more)

### Community 49 - "detector.py"
Cohesion: 0.10
Nodes (25): ScanParams, detect(), detect_tiled(), DetectorUnavailable, enhance(), filter_false_positives(), _lenient(), letterbox() (+17 more)

### Community 50 - "UserService"
Cohesion: 0.14
Nodes (7): User, UserService, make_user(), test_a_new_link_replaces_the_old_one(), test_change_password_flow(), hash_password(), verify_password()

### Community 51 - "datetime"
Cohesion: 0.16
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.12
Nodes (27): interpret_scale_reading(), raw_obs(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed() (+19 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.11
Nodes (16): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+8 more)

### Community 55 - "auth_controller.py"
Cohesion: 0.11
Nodes (8): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _session_response(), _set_session_cookie(), _welcome_email_task_for(), app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.16
Nodes (26): DetectionService, test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_quick_scan_is_labelled_and_uses_features_when_the_outline_is_reliable(), test_without_a_reliable_outline_the_ai_gets_no_invented_facts(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), env() (+18 more)

### Community 57 - "pytest"
Cohesion: 0.10
Nodes (25): fit(), grouped_cv(), load(), main(), estimate_oil(), last_problems(), load_model(), model_problems() (+17 more)

### Community 58 - "detection_service.py"
Cohesion: 0.18
Nodes (6): mask_summary(), normalise_mode(), prepare_image(), rejection_message(), validate_image(), _vision_check()

### Community 59 - "scene_context.py"
Cohesion: 0.14
Nodes (6): ScaleReading, SceneContext, _capacity_value(), _interpret_analog_dial(), _number(), scene_report()

### Community 60 - "torch_reference_detector.py"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 61 - "research_data.py"
Cohesion: 0.17
Nodes (12): export_measurements(), scanner_accuracy(), measured_yield_or_none(), export_rows(), import_csv(), _num(), _owned_chickens(), parse_row() (+4 more)

### Community 63 - "Provider"
Cohesion: 0.12
Nodes (8): ProviderConfig, Provider, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 65 - "providers.py"
Cohesion: 0.09
Nodes (13): make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _data_url(), ProviderError, extract_cloudflare_text(), GeminiTextProvider (+5 more)

### Community 66 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 69 - "numpy"
Cohesion: 0.14
Nodes (19): model_problems(), cv_predict(), grouped_folds(), main(), metrics(), design(), distance_consistency(), fit() (+11 more)

### Community 70 - "health_engine.py"
Cohesion: 0.13
Nodes (11): ImageQuality, Observation, ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report() (+3 more)

### Community 71 - "os"
Cohesion: 0.15
Nodes (13): main(), measure(), photos_of(), list_archive(), main(), approve(), listing(), main() (+5 more)

### Community 72 - "RegisterUserSchema"
Cohesion: 0.21
Nodes (6): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email()

### Community 73 - "test_scale_reading.py"
Cohesion: 0.14
Nodes (26): interpret_scale_display(), analog(), _attach(), Chick, raw(), test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used() (+18 more)

### Community 75 - "test_scan_integrity.py"
Cohesion: 0.15
Nodes (12): photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), test_source_storage_preserves_detection_coordinates(), test_unavailable_classification_is_unknown_not_healthy(), fail_gemini() (+4 more)

### Community 76 - "weight_model.py"
Cohesion: 0.15
Nodes (17): last_problems(), load_model(), predict_weight(), _unavailable(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied(), _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts() (+9 more)

### Community 77 - "ref_node_assert"
Cohesion: 0.31
Nodes (3): cropFraction(), defaultFill(), MAX_DEFAULT_CROP

### Community 78 - "useLiveValidation.js"
Cohesion: 0.20
Nodes (15): validateScanImage(), CameraCaptureModal(), frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState() (+7 more)

### Community 79 - "main.py"
Cohesion: 0.10
Nodes (12): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), _maybe_warm_detector(), warm(), unhandled_exception_handler() (+4 more)

### Community 82 - "math"
Cohesion: 0.14
Nodes (14): main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), absolute_percentage_error(), _pairs() (+6 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "ScanDetailModal.jsx"
Cohesion: 0.06
Nodes (38): Badge(), sizes, tones, presentChicken(), EditFarmModal(), FarmCard(), FarmInfoCard(), CONFIG (+30 more)

### Community 85 - "CameraCaptureModal.jsx"
Cohesion: 0.29
Nodes (7): startCamera(), cameraErrorMessage(), constraintLadder(), TONE_STYLE, waitForFrames(), fullscreenElement(), useFullscreen()

### Community 87 - "ai_prediction_route.py"
Cohesion: 0.13
Nodes (12): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema (+4 more)

### Community 88 - "test_scan_integrity.py"
Cohesion: 0.11
Nodes (9): save_farm_image(), compress_image(), convert_to_jpeg(), crop_chicken_image(), decode_photo(), preprocess_image(), save_compressed_image(), should_tile() (+1 more)

### Community 89 - "test_enhanced_scan.py"
Cohesion: 0.15
Nodes (15): aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other(), test_centimetres_use_each_photos_own_scale_never_the_other_photos() (+7 more)

### Community 90 - "test_framing_feedback.py"
Cohesion: 0.20
Nodes (18): guidance(), block(), _upload_text(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther() (+10 more)

### Community 91 - "test_measurement_status.py"
Cohesion: 0.20
Nodes (14): model_diagnostics(), oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such() (+6 more)

### Community 93 - "auth_middleware.py"
Cohesion: 0.23
Nodes (5): get_orchestrator(), get_current_user_id(), optional_user_id(), ai_status(), decode_token()

### Community 94 - "csv"
Cohesion: 0.15
Nodes (10): cv(), main(), metrics(), convert(), _col(), read_first_sheet(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited() (+2 more)

### Community 95 - "analyze"
Cohesion: 0.11
Nodes (27): analyze(), drop_weak_when_confident(), recognise(), whole_photo_detection(), Evidence, local_verdict(), LocalVerdict, settle() (+19 more)

### Community 97 - "scan_validation_route.py"
Cohesion: 0.13
Nodes (9): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), get(), main(), download() (+1 more)

### Community 98 - "sqlalchemy_orm"
Cohesion: 0.10
Nodes (8): DetectionController, _detect_ssl_mode(), _ensure_database_exists(), get_db(), count_chickens(), import_measurements(), test_capacity_rejects_parallel_request_and_releases_after_failure(), scan_capacity()

### Community 99 - "evaluate_health_screening.py"
Cohesion: 0.24
Nodes (7): main(), _market_accuracy(), _mean(), classification_metrics(), test_classification_metrics_counts_inconclusive_separately(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems()

### Community 100 - "test_single_mode_counting.py"
Cohesion: 0.32
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 101 - "FastAPI"
Cohesion: 0.29
Nodes (4): FeedbackController, submit_feedback(), FeedbackSchema, get_google_user_info()

### Community 102 - "os"
Cohesion: 0.10
Nodes (26): _resolve_ssl_ca_path(), _coerce(), load_params(), decode_image(), measure_quality(), inside_fraction(), main(), bench_cv() (+18 more)

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 104 - "map_bounded"
Cohesion: 0.17
Nodes (4): map_bounded(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit()

### Community 111 - "EnhancedScanFlow.jsx"
Cohesion: 0.31
Nodes (12): EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame(), currentStep(), enhancedAllowed(), initialState(), retake() (+4 more)

### Community 112 - "roboflow_client.py"
Cohesion: 0.24
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 113 - "test_plain_language.py"
Cohesion: 0.22
Nodes (4): summarize_screening(), all_texts(), test_health_summary_uses_plain_summary_and_stays_short(), test_no_directional_labels_or_technical_terms_in_user_text()

### Community 114 - "ScanValidationSummary.jsx"
Cohesion: 0.27
Nodes (7): ScanValidationSummary(), Stat(), SCAN_MODES, STATUS, statusInfo(), TONE_CLASSES, WEIGHT_METHOD_LABELS

### Community 115 - "chicken_verifier.py"
Cohesion: 0.10
Nodes (14): _ask_models(), _parse(), _shrink(), verify_chicken(), get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError (+6 more)

### Community 118 - "ModalShell.jsx"
Cohesion: 0.43
Nodes (3): sizes, acquireScrollLock(), scrollLockCount()

## Knowledge Gaps
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `sqlalchemy_orm`, `openrouter_vision.py`, `env.py`, `os`, `test_scale_reading.py`, `test_scan_integrity.py`, `test_enhanced_detection.py`, `test_farm_scenes.py`, `ai_prediction_route.py`, `test_scan_integrity.py`, `test_enhanced_scan.py`, `test_scan_validation_integration.py`, `test_measurement_status.py`, `gemini_disease_classifier.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 30 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.10359408033826638 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `orchestrator.py` to `agents.py`, `providers.py`, `os`, `test_ai_orchestrator.py`, `auth_middleware.py`, `Provider`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.12156448202959831 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `CameraDetectionOverlay.jsx`, `frontend/package.json`, `Register.jsx`, `src/components/index.js`, `verificationMachine.js`, `Profile.jsx`, `Surface.jsx`, `avatarIcons.jsx`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `ResultsView.jsx`, `FarmList.jsx`, `Dashboard.jsx`, `useLiveValidation.js`, `ScanDetailModal.jsx`, `CameraCaptureModal.jsx`, `EnhancedScanFlow.jsx`, `ModalShell.jsx`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.09415584415584416 - nodes in this community are weakly interconnected._