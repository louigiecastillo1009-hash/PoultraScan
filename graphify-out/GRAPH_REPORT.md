# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 354 files · ~119,026 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2271 nodes · 6406 edges · 116 communities (74 shown, 42 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 301 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `551f0b0a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- RecentScansTable.jsx
- CameraCaptureModal.jsx
- test_scan_integrity.py
- sqlalchemy
- AuthController
- frontend/package.json
- ScanDetailModal.jsx
- Register.jsx
- test_abstract_email_service.py
- FarmController
- chicken_image_route.py
- src/components/index.js
- test_measurement_status.py
- Profile.jsx
- project.yml
- ScanHistory.jsx
- FastAPI
- load_knowledge
- NotificationController
- gemini_client.py
- gemini_image_counter.py
- health_observation.py
- avatarIcons.jsx
- gemini_disease_classifier.py
- UserController
- agents.py
- psgcApi.js
- AiScan.jsx
- apiRequest
- env.py
- test_health_engine.py
- activity_log_route.py
- test_scan_cv.py
- .oxlintrc.json
- test_ai_orchestrator.py
- json
- orchestrator.py
- vercel.json
- detector.py
- UserService
- Profile.jsx
- test_farm_scenes.py
- FarmList.jsx
- os
- test_scan_validation_integration.py
- oil_estimator.py
- user_service.py
- health_engine.py
- os
- AIPredictionService
- react
- BaseModel
- os
- Provider
- providers.py
- OpenRouterVisionError
- benchmark_scan.py
- Dashboard.jsx
- predict_weight
- RegisterUserSchema
- market_readiness.py
- ai_prediction_route.py
- NeuronLedger
- os
- benchmark_scan.py
- ScanParams
- FastAPI
- count_chickens
- scan_validation_route.py
- map_bounded
- ScaleReading
- test_validate_endpoint.py
- run_migrations_offline
- run_migrations_online

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 78 edges
2. `react` - 68 edges
3. `AIPredictionService` - 58 edges
4. `Fake` - 53 edges
5. `screen_chicken()` - 52 edges
6. `apiRequest()` - 50 edges
7. `react-router-dom` - 36 edges
8. `UserService` - 35 edges
9. `review_screenings()` - 32 edges
10. `verdicts()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `AIPredictionController` --uses--> `AIPredictionService`  [INFERRED]
  backend/controllers/ai_prediction_controller.py → backend/services/ai_prediction_service.py
- `get_predictions_by_session()` --uses--> `AIPredictionService`  [INFERRED]
  backend/routes/ai_prediction_route.py → backend/services/ai_prediction_service.py
- `predict_disease()` --uses--> `AIPredictionService`  [INFERRED]
  backend/routes/ai_prediction_route.py → backend/services/ai_prediction_service.py
- `save_measurements()` --uses--> `AIPredictionService`  [INFERRED]
  backend/routes/ai_prediction_route.py → backend/services/ai_prediction_service.py
- `count_chickens()` --uses--> `AIPredictionService`  [INFERRED]
  backend/routes/detection_route.py → backend/services/ai_prediction_service.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (116 total, 42 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.10
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.14
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.12
Nodes (14): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+6 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.11
Nodes (17): JournalEntryController, _detect_ssl_mode(), _ensure_database_exists(), get_db(), _resolve_ssl_ca_path(), JournalEntry, create_journal_entry(), delete_journal_entry() (+9 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.14
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "RecentScansTable.jsx"
Cohesion: 0.11
Nodes (12): AccuracyNotice(), PHASE_LABELS, ScanningView(), getScanSessionsByFarm(), DeleteFarmModal(), EditFarmModal(), FarmModalShell(), formatDate() (+4 more)

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.09
Nodes (22): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), CameraDetectionOverlay(), ResultsView(), ScanValidationSummary(), Stat() (+14 more)

### Community 7 - "test_scan_integrity.py"
Cohesion: 0.08
Nodes (18): healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_quota_retry_replaces_previous_rows() (+10 more)

### Community 8 - "sqlalchemy"
Cohesion: 0.06
Nodes (19): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+11 more)

### Community 9 - "AuthController"
Cohesion: 0.13
Nodes (22): AuthController, _welcome_email_task_for(), forgot_password(), get_current_user(), google_login(), login(), logout(), register() (+14 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.06
Nodes (40): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+32 more)

### Community 11 - "ScanDetailModal.jsx"
Cohesion: 0.05
Nodes (45): Badge(), sizes, tones, EmptyState(), paddings, radii, Surface(), tones (+37 more)

### Community 12 - "Register.jsx"
Cohesion: 0.10
Nodes (19): App(), ActiveFarmContext, ActiveFarmProvider(), AuthAlert(), TONES, HIGHLIGHTS, ResendVerification(), ForgotPassword() (+11 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.14
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 14 - "FarmController"
Cohesion: 0.13
Nodes (13): FarmController, Farm, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm() (+5 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (10): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+2 more)

### Community 16 - "src/components/index.js"
Cohesion: 0.11
Nodes (19): ModalShell(), AppModal(), sizeMap, variantConfig, ContactSupportContent(), FeedbackModal(), Footer(), navigateLinks (+11 more)

### Community 17 - "test_measurement_status.py"
Cohesion: 0.21
Nodes (13): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+5 more)

### Community 18 - "Profile.jsx"
Cohesion: 0.21
Nodes (7): PasswordChecklist(), STRENGTH, ProfileAPI, ChangePasswordForm(), ToggleVisibility(), useProfile(), Profile()

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "ScanHistory.jsx"
Cohesion: 0.16
Nodes (5): deleteScanSummary(), getScanHistory(), getScanSummaryBySession(), useScanHistory(), ScanHistory()

### Community 21 - "FastAPI"
Cohesion: 0.11
Nodes (14): _hash_token(), test_out_of_range_measurements_rejected(), FakeDB, FakeQuery, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_expired_and_wrong_tokens_rejected(), test_strong_password_accepted() (+6 more)

### Community 22 - "load_knowledge"
Cohesion: 0.10
Nodes (18): Condition, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity(), VisibleLink (+10 more)

### Community 24 - "NotificationController"
Cohesion: 0.16
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.12
Nodes (15): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+7 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.15
Nodes (9): _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), GeminiCountingError, _get_image_dimensions(), ImageQualityError, _sanitize_confidence() (+1 more)

### Community 28 - "health_observation.py"
Cohesion: 0.13
Nodes (16): get_orchestrator(), ai_status(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom(), build_prompt(), _gemini() (+8 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.17
Nodes (9): MiniAvatar(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar(), resolveAvatarSrc() (+1 more)

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.14
Nodes (14): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+6 more)

### Community 31 - "UserController"
Cohesion: 0.17
Nodes (10): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+2 more)

### Community 32 - "agents.py"
Cohesion: 0.13
Nodes (19): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+11 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.13
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), presentChicken(), useAiPrediction() (+8 more)

### Community 36 - "apiRequest"
Cohesion: 0.12
Nodes (25): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+17 more)

### Community 38 - "env.py"
Cohesion: 0.21
Nodes (13): Base, AIPrediction, ChickenImage, ImageType, DetectedChicken, ScanPhoto, ScanSession, ScanStatus (+5 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.18
Nodes (23): ChickenObservation, screen_chicken(), summarize_screening(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted() (+15 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.16
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.16
Nodes (22): extract_features(), guidance(), box(), _client(), _det(), _jpeg(), status(), test_box_extending_past_frame_is_partial() (+14 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "json"
Cohesion: 0.26
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "orchestrator.py"
Cohesion: 0.17
Nodes (5): Settings, Orchestrator, ScanBudget, TaskResult, test_request_budget_is_exact_under_concurrent_reservation()

### Community 49 - "detector.py"
Cohesion: 0.11
Nodes (19): _maybe_warm_detector(), warm(), detect(), DetectorUnavailable, _get_model(), letterbox(), postprocess(), preprocess() (+11 more)

### Community 50 - "UserService"
Cohesion: 0.13
Nodes (8): User, UserService, test_register_allows_valid_email(), test_change_password_flow(), query(), test_resend_cooldown(), hash_password(), verify_password()

### Community 51 - "Profile.jsx"
Cohesion: 0.12
Nodes (17): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, BottomNav(), NotificationsMenu() (+9 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.11
Nodes (28): interpret_scale_reading(), raw_obs(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed() (+20 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.16
Nodes (13): useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm() (+5 more)

### Community 55 - "os"
Cohesion: 0.11
Nodes (8): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.20
Nodes (22): DetectionService, test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan() (+14 more)

### Community 57 - "oil_estimator.py"
Cohesion: 0.07
Nodes (40): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), design() (+32 more)

### Community 58 - "user_service.py"
Cohesion: 0.14
Nodes (4): _utcnow(), _as_utc(), EmailNotVerifiedError, create_access_token()

### Community 59 - "health_engine.py"
Cohesion: 0.14
Nodes (12): Verdict, ImageTypeSchema, ObservationStatus, SceneContext, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings() (+4 more)

### Community 60 - "os"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 63 - "AIPredictionService"
Cohesion: 0.13
Nodes (4): get_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 65 - "react"
Cohesion: 0.07
Nodes (13): sizes, tones, SEVERITY_STYLES, ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL (+5 more)

### Community 66 - "BaseModel"
Cohesion: 0.24
Nodes (9): ObsVerdict, ImageQuality, DashboardStatsSchema, DiseaseBreakdownItemSchema, FarmHealthIndexItemSchema, RecentEventSchema, ScanHistoryItemSchema, ScanSummaryResponseSchema (+1 more)

### Community 69 - "os"
Cohesion: 0.21
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 70 - "Provider"
Cohesion: 0.22
Nodes (7): ProviderConfig, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 71 - "providers.py"
Cohesion: 0.08
Nodes (13): build_providers(), make(), ChatCompletionsProvider, classify_cloudflare_error(), _data_url(), ProviderError, extract_cloudflare_text(), GeminiTextProvider (+5 more)

### Community 72 - "OpenRouterVisionError"
Cohesion: 0.24
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 73 - "benchmark_scan.py"
Cohesion: 0.20
Nodes (10): decode_image(), measure_quality(), bench_cv(), bench_imports(), bench_pipe(), main(), pct(), rss_mb() (+2 more)

### Community 75 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 76 - "predict_weight"
Cohesion: 0.29
Nodes (7): load_model(), predict_weight(), _unavailable(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied(), test_model_requires_calibrated_features_and_range(), test_no_model_returns_none_not_zero()

### Community 77 - "RegisterUserSchema"
Cohesion: 0.29
Nodes (3): FakeDB, test_register_rejects_risky_email(), blocked()

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.12
Nodes (12): AIPredictionController, get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema, MeasurementResponseSchema (+4 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "os"
Cohesion: 0.13
Nodes (14): _csv(), _env(), _flag(), _int(), load_settings(), extract_json(), CloudflareProvider, main() (+6 more)

### Community 85 - "benchmark_scan.py"
Cohesion: 0.19
Nodes (4): inside_fraction(), main(), iou(), main()

### Community 88 - "ScanParams"
Cohesion: 0.15
Nodes (13): calibrate(), _get_detector(), _coerce(), load_params(), ScanParams, _area(), _clip(), _framing_status() (+5 more)

### Community 89 - "FastAPI"
Cohesion: 0.11
Nodes (9): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), unhandled_exception_handler(), get_current_user_id(), Config (+1 more)

### Community 94 - "count_chickens"
Cohesion: 0.14
Nodes (5): DetectionController, count_chickens(), BoundingBox, ChickenDetection, DetectionResponse

### Community 97 - "scan_validation_route.py"
Cohesion: 0.11
Nodes (13): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), analyze(), model_diagnostics(), normalise_mode() (+5 more)

### Community 99 - "map_bounded"
Cohesion: 0.14
Nodes (5): map_bounded(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest()

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.23
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

## Knowledge Gaps
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react-icons` connect `useAuth` to `react`, `AiScan.jsx`, `RecentScansTable.jsx`, `CameraCaptureModal.jsx`, `frontend/package.json`, `ScanDetailModal.jsx`, `Register.jsx`, `Dashboard.jsx`, `src/components/index.js`, `Profile.jsx`, `Profile.jsx`, `ScanHistory.jsx`, `FarmList.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.10359408033826638 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `RecentScansTable.jsx`, `CameraCaptureModal.jsx`, `frontend/package.json`, `ScanDetailModal.jsx`, `Register.jsx`, `Dashboard.jsx`, `src/components/index.js`, `Profile.jsx`, `Profile.jsx`, `ScanHistory.jsx`, `FarmList.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13940256045519203 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `orchestrator.py` to `agents.py`, `Provider`, `providers.py`, `benchmark_scan.py`, `test_ai_orchestrator.py`, `health_observation.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.11884057971014493 - nodes in this community are weakly interconnected._