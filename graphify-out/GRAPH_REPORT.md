# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 350 files · ~115,505 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2228 nodes · 6256 edges · 110 communities (72 shown, 38 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 301 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8653dbc6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- CreateNotificationSchema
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
- test_scan_integrity.py
- Profile.jsx
- project.yml
- Surface.jsx
- FastAPI
- load_knowledge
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
- numpy
- health_engine.py
- os
- AIPredictionService
- react
- database.py
- os
- Provider
- providers.py
- openrouter_vision.py
- RecentScansTable.jsx
- scan_validation_route.py
- FarmLocationSelect
- BaseModel
- ai_prediction_route.py
- NeuronLedger
- b8d4e6c2f9a1_add_ai_prediction_insight_columns.py
- benchmark_scan.py
- ScanParams
- BottomNav.jsx
- load_settings
- OpenRouterVisionError
- market_readiness.py
- count_chickens
- predict_weight
- EmailNotVerifiedError
- test_validate_endpoint.py
- run_migrations_online
- run_migrations_offline

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 78 edges
2. `react` - 68 edges
3. `AIPredictionService` - 57 edges
4. `Fake` - 53 edges
5. `apiRequest()` - 50 edges
6. `screen_chicken()` - 47 edges
7. `react-router-dom` - 36 edges
8. `UserService` - 35 edges
9. `review_screenings()` - 32 edges
10. `verdicts()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `DetectionService` --uses--> `DetectorUnavailable`  [INFERRED]
  backend/services/detection_service.py → backend/scan_cv/detector.py
- `validate_image()` --uses--> `DetectorUnavailable`  [INFERRED]
  backend/services/scan_validation_service.py → backend/scan_cv/detector.py
- `ScanSessionService` --uses--> `ScanSession`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `ScanSessionService` --uses--> `ScanStatus`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `ScanSummaryController` --uses--> `ScanSummaryResponseSchema`  [INFERRED]
  backend/controllers/scan_summary_controller.py → backend/schemas/scan_summary_schema.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenCard.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`

## Communities (110 total, 38 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.10
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.12
Nodes (14): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+6 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.09
Nodes (19): JournalEntryController, _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), unhandled_exception_handler(), JournalEntry, create_journal_entry() (+11 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.14
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "CreateNotificationSchema"
Cohesion: 0.16
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.13
Nodes (19): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), CameraDetectionOverlay(), ScanValidationSummary(), Stat(), frameToBlob() (+11 more)

### Community 7 - "test_scan_integrity.py"
Cohesion: 0.14
Nodes (6): save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), should_tile(), split_into_tiles()

### Community 8 - "sqlalchemy"
Cohesion: 0.06
Nodes (17): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+9 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (24): AuthController, _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login() (+16 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+28 more)

### Community 11 - "ScanDetailModal.jsx"
Cohesion: 0.09
Nodes (25): Badge(), sizes, tones, FarmCard(), FarmInfoCard(), CONFIG, ScanStatusBadge(), getPredictionsBySession() (+17 more)

### Community 12 - "Register.jsx"
Cohesion: 0.11
Nodes (22): checkServerHealth(), forgotPassword(), resendVerification(), resetPassword(), verifyEmail(), verifyResetCode(), AuthAlert(), TONES (+14 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.14
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 14 - "FarmController"
Cohesion: 0.12
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (11): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+3 more)

### Community 16 - "src/components/index.js"
Cohesion: 0.11
Nodes (19): ModalShell(), AppModal(), sizeMap, variantConfig, ContactSupportContent(), FeedbackModal(), Footer(), navigateLinks (+11 more)

### Community 17 - "test_scan_integrity.py"
Cohesion: 0.15
Nodes (12): healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_quota_retry_replaces_previous_rows() (+4 more)

### Community 18 - "Profile.jsx"
Cohesion: 0.11
Nodes (14): AccuracyNotice(), PHASE_LABELS, ScanningView(), PasswordChecklist(), STRENGTH, DeleteFarmModal(), EditFarmModal(), FarmModalShell() (+6 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 21 - "FastAPI"
Cohesion: 0.11
Nodes (14): _as_utc(), _hash_token(), FakeDB, FakeQuery, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_expired_and_wrong_tokens_rejected(), test_strong_password_accepted() (+6 more)

### Community 22 - "load_knowledge"
Cohesion: 0.10
Nodes (18): Condition, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity(), VisibleLink (+10 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.15
Nodes (10): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch(), _sanitize_weight() (+2 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.16
Nodes (9): _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), GeminiCountingError, _get_image_dimensions(), ImageQualityError, _sanitize_confidence() (+1 more)

### Community 28 - "health_observation.py"
Cohesion: 0.08
Nodes (19): get_orchestrator(), map_bounded(), ai_status(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom() (+11 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.17
Nodes (9): MiniAvatar(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar(), resolveAvatarSrc() (+1 more)

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.14
Nodes (13): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+5 more)

### Community 31 - "UserController"
Cohesion: 0.19
Nodes (10): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+2 more)

### Community 32 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.09
Nodes (17): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), presentChicken(), ResultsView() (+9 more)

### Community 36 - "apiRequest"
Cohesion: 0.08
Nodes (31): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+23 more)

### Community 38 - "env.py"
Cohesion: 0.21
Nodes (13): Base, AIPrediction, ImageType, DetectedChicken, Farm, ScanPhoto, ScanSession, ScanStatus (+5 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.19
Nodes (22): screen_chicken(), summarize_screening(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate() (+14 more)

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
Cohesion: 0.33
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "orchestrator.py"
Cohesion: 0.11
Nodes (8): Settings, extract_json(), Orchestrator, ScanBudget, TaskResult, test_extract_json_handles_fences_and_prose(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 49 - "detector.py"
Cohesion: 0.11
Nodes (19): _maybe_warm_detector(), warm(), detect(), DetectorUnavailable, _get_model(), letterbox(), postprocess(), preprocess() (+11 more)

### Community 50 - "UserService"
Cohesion: 0.09
Nodes (12): User, UserService, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email(), test_change_password_flow() (+4 more)

### Community 51 - "Profile.jsx"
Cohesion: 0.14
Nodes (13): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, NotificationsMenu(), timeAgo() (+5 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.14
Nodes (22): interpret_scale_reading(), raw_obs(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+14 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.09
Nodes (13): useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm() (+5 more)

### Community 55 - "os"
Cohesion: 0.14
Nodes (5): FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.23
Nodes (19): test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan(), test_a_failure_while_saving_one_chicken_leaves_no_partial_rows(), test_detector_failure_is_503_and_never_bypassed() (+11 more)

### Community 57 - "oil_estimator.py"
Cohesion: 0.08
Nodes (33): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), absolute_percentage_error() (+25 more)

### Community 58 - "numpy"
Cohesion: 0.45
Nodes (8): design(), fit(), grouped_cv(), load(), main(), metrics(), predict(), test_fit_script_refuses_small_datasets_and_uses_grouped_cv()

### Community 59 - "health_engine.py"
Cohesion: 0.10
Nodes (13): ChickenObservation, ImageQuality, Observation, ObservationStatus, ScaleReading, SceneContext, ScreeningStatus, Visibility (+5 more)

### Community 60 - "os"
Cohesion: 0.15
Nodes (7): _resolve_ssl_ca_path(), detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 63 - "AIPredictionService"
Cohesion: 0.18
Nodes (4): get_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 65 - "react"
Cohesion: 0.08
Nodes (12): sizes, tones, SEVERITY_STYLES, ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL (+4 more)

### Community 66 - "database.py"
Cohesion: 0.15
Nodes (6): _detect_ssl_mode(), _ensure_database_exists(), get_db(), get_current_user_id(), create_access_token(), decode_token()

### Community 69 - "os"
Cohesion: 0.20
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 70 - "Provider"
Cohesion: 0.11
Nodes (9): ProviderConfig, build_providers(), Provider, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__() (+1 more)

### Community 71 - "providers.py"
Cohesion: 0.09
Nodes (14): make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _data_url(), ProviderError, extract_cloudflare_text(), GeminiTextProvider (+6 more)

### Community 72 - "openrouter_vision.py"
Cohesion: 0.17
Nodes (8): test_partial_or_malformed_batch_is_rejected(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _detect_mime_type(), _extract_json_array(), get_disease_insights_batch_openrouter(), _image_to_data_url(), observe_batch_openrouter(), ordered_image_results()

### Community 75 - "RecentScansTable.jsx"
Cohesion: 0.43
Nodes (5): getScanSessionsByFarm(), formatDate(), formatScanType(), RecentScansTable(), useRecentScans()

### Community 76 - "scan_validation_route.py"
Cohesion: 0.12
Nodes (12): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), analyze(), DetectionService, normalise_mode() (+4 more)

### Community 77 - "FarmLocationSelect"
Cohesion: 0.33
Nodes (4): emptyPlaceholder(), FarmLocationSelect(), handleSearchKey(), handleSelect()

### Community 78 - "BaseModel"
Cohesion: 0.18
Nodes (11): ObsVerdict, BoundingBox, ChickenDetection, DetectionResponse, DashboardStatsSchema, DiseaseBreakdownItemSchema, FarmHealthIndexItemSchema, RecentEventSchema (+3 more)

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.11
Nodes (13): AIPredictionController, get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema (+5 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 85 - "benchmark_scan.py"
Cohesion: 0.13
Nodes (12): _coerce(), load_params(), bench_cv(), bench_imports(), bench_pipe(), main(), pct(), rss_mb() (+4 more)

### Community 88 - "ScanParams"
Cohesion: 0.13
Nodes (13): calibrate(), _get_detector(), ScanParams, decode_image(), measure_quality(), _area(), _clip(), _framing_status() (+5 more)

### Community 89 - "BottomNav.jsx"
Cohesion: 0.17
Nodes (7): App(), BottomNav(), QuickScanModal(), navLinks, navLinksRight, ActiveFarmContext, ActiveFarmProvider()

### Community 90 - "load_settings"
Cohesion: 0.24
Nodes (10): _csv(), _env(), _flag(), _int(), load_settings(), test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped(), test_mistral_is_gone_from_providers_and_routes_even_if_old_env_vars_remain() (+2 more)

### Community 91 - "OpenRouterVisionError"
Cohesion: 0.32
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 96 - "predict_weight"
Cohesion: 0.33
Nodes (6): load_model(), predict_weight(), _unavailable(), estimate_weight(), test_model_requires_calibrated_features_and_range(), test_no_model_returns_none_not_zero()

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.19
Nodes (11): env(), client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure() (+3 more)

## Knowledge Gaps
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react-icons` connect `useAuth` to `react`, `AiScan.jsx`, `apiRequest`, `CameraCaptureModal.jsx`, `frontend/package.json`, `ScanDetailModal.jsx`, `Register.jsx`, `RecentScansTable.jsx`, `src/components/index.js`, `Profile.jsx`, `Profile.jsx`, `Surface.jsx`, `FarmList.jsx`, `BottomNav.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.10359408033826638 - nodes in this community are weakly interconnected._
- **Why does `Provider` connect `Provider` to `test_ai_agents.py`, `benchmark_scan.py`, `orchestrator.py`, `providers.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13360323886639677 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `CameraCaptureModal.jsx`, `frontend/package.json`, `RecentScansTable.jsx`, `Register.jsx`, `ScanDetailModal.jsx`, `src/components/index.js`, `Profile.jsx`, `Profile.jsx`, `Surface.jsx`, `FarmList.jsx`, `BottomNav.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.11884057971014493 - nodes in this community are weakly interconnected._