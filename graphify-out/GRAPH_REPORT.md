# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 354 files · ~118,976 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2271 nodes · 6423 edges · 120 communities (76 shown, 44 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 316 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6b7218f6`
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
- test_scan_integrity.py
- react-icons
- project.yml
- Surface.jsx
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
- numpy
- health_engine.py
- os
- AIPredictionService
- react
- auth_middleware.py
- os
- Provider
- providers.py
- OpenRouterVisionError
- benchmark_scan.py
- Dashboard.jsx
- scan_validation_route.py
- RegisterUserSchema
- database.py
- ai_prediction_route.py
- NeuronLedger
- os
- benchmark_scan.py
- ScanParams
- FastAPI
- count_chickens
- ScanSummaryService
- scan_validation_route.py
- map_bounded
- pytest
- ScaleReading
- CameraCaptureModal.jsx
- test_validate_endpoint.py
- run_migrations_offline
- query
- GeminiInsightsError
- run_migrations_online

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 78 edges
2. `react` - 68 edges
3. `AIPredictionService` - 57 edges
4. `Fake` - 53 edges
5. `screen_chicken()` - 52 edges
6. `apiRequest()` - 50 edges
7. `react-router-dom` - 36 edges
8. `UserService` - 35 edges
9. `review_screenings()` - 32 edges
10. `verdicts()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `warm()` --calls--> `_get_model()`  [EXTRACTED]
  backend/main.py → backend/scan_cv/detector.py
- `screen_chicken()` --uses--> `Visibility`  [INFERRED]
  backend/services/health_engine.py → backend/schemas/analysis_schema.py
- `screen_chicken()` --uses--> `ObservationStatus`  [INFERRED]
  backend/services/health_engine.py → backend/schemas/analysis_schema.py
- `screen_chicken()` --uses--> `ScreeningStatus`  [INFERRED]
  backend/services/health_engine.py → backend/schemas/analysis_schema.py
- `interpret_scale_reading()` --uses--> `ScaleReading`  [INFERRED]
  backend/services/scene_context.py → backend/schemas/analysis_schema.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (120 total, 44 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.11
Nodes (22): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+14 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.14
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.13
Nodes (18): ScanSummaryController, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history(), get_scan_summary_by_id() (+10 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.14
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "RecentScansTable.jsx"
Cohesion: 0.09
Nodes (21): Badge(), sizes, tones, AccuracyNotice(), PHASE_LABELS, ScanningView(), getScanSessionsByFarm(), DeleteFarmModal() (+13 more)

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.11
Nodes (15): CameraDetectionOverlay(), ResultsView(), ScanValidationSummary(), Stat(), boxToRect(), clampToContainer(), clampToRect(), contentRect() (+7 more)

### Community 7 - "test_scan_integrity.py"
Cohesion: 0.12
Nodes (7): save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), save_compressed_image(), should_tile(), split_into_tiles()

### Community 8 - "sqlalchemy"
Cohesion: 0.06
Nodes (19): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+11 more)

### Community 9 - "AuthController"
Cohesion: 0.10
Nodes (25): AuthController, _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login() (+17 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (35): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+27 more)

### Community 11 - "ScanDetailModal.jsx"
Cohesion: 0.11
Nodes (20): FarmCard(), FarmInfoCard(), getPredictionsBySession(), ChickenPredictionCard(), ConfirmDeleteModal(), DetailStat(), TONES, HealthBreakdown() (+12 more)

### Community 12 - "Register.jsx"
Cohesion: 0.10
Nodes (24): LoadingScreen(), HomeRedirect(), ProtectedRoute(), checkServerHealth(), forgotPassword(), resendVerification(), resetPassword(), verifyEmail() (+16 more)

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
Cohesion: 0.10
Nodes (16): ModalShell(), sizes, AppModal(), sizeMap, variantConfig, ContactSupportContent(), FeedbackModal(), Footer() (+8 more)

### Community 17 - "test_scan_integrity.py"
Cohesion: 0.19
Nodes (11): healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_quota_retry_replaces_previous_rows() (+3 more)

### Community 18 - "react-icons"
Cohesion: 0.06
Nodes (11): tones, PasswordChecklist(), STRENGTH, NotFound(), ProfileAPI, ChangePasswordForm(), ToggleVisibility(), useProfile() (+3 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 21 - "FastAPI"
Cohesion: 0.09
Nodes (12): _as_utc(), EmailNotVerifiedError, FakeDB, FakeQuery, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted(), test_too_long_password_rejected() (+4 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 24 - "NotificationController"
Cohesion: 0.16
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.14
Nodes (15): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), get_disease_insights(), get_disease_insights_batch(), _sanitize_weight() (+7 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.14
Nodes (9): _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), GeminiCountingError, _get_image_dimensions(), ImageQualityError, _sanitize_confidence() (+1 more)

### Community 28 - "health_observation.py"
Cohesion: 0.13
Nodes (19): ChickenObservation, good_item(), test_one_invalid_item_only_affects_that_chicken(), test_parse_discards_fields_the_model_must_not_supply(), test_parse_rejects_bad_json_wrong_count_and_bad_ids(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one() (+11 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.19
Nodes (10): MiniAvatar(), PoultryScanLoader(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar() (+2 more)

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.14
Nodes (13): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+5 more)

### Community 31 - "UserController"
Cohesion: 0.17
Nodes (11): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+3 more)

### Community 32 - "agents.py"
Cohesion: 0.12
Nodes (19): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+11 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.13
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), presentChicken(), useAiPrediction() (+8 more)

### Community 36 - "apiRequest"
Cohesion: 0.13
Nodes (24): apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), setAuthToken() (+16 more)

### Community 38 - "env.py"
Cohesion: 0.18
Nodes (12): Base, AIPrediction, ChickenImage, ImageType, DetectedChicken, ScanPhoto, ScanSession, ScanStatus (+4 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.17
Nodes (23): screen_chicken(), summarize_screening(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities() (+15 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.16
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.16
Nodes (24): extract_features(), guidance(), box(), _client(), _det(), _jpeg(), marker_image(), status() (+16 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.12
Nodes (37): classify_cloudflare_error(), make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result() (+29 more)

### Community 44 - "json"
Cohesion: 0.26
Nodes (6): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache(), _extract_json_array()

### Community 46 - "orchestrator.py"
Cohesion: 0.12
Nodes (6): Settings, Orchestrator, ScanBudget, TaskResult, test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 49 - "detector.py"
Cohesion: 0.11
Nodes (17): detect(), DetectorUnavailable, _get_model(), letterbox(), postprocess(), preprocess(), _threads(), raw() (+9 more)

### Community 50 - "UserService"
Cohesion: 0.13
Nodes (10): User, _hash_token(), UserService, test_change_password_flow(), test_expired_and_wrong_tokens_rejected(), test_resend_cooldown(), test_verification_token_roundtrip_and_single_use(), _user() (+2 more)

### Community 51 - "Profile.jsx"
Cohesion: 0.11
Nodes (17): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, BottomNav(), NotificationsMenu() (+9 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.14
Nodes (22): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+14 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.11
Nodes (16): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+8 more)

### Community 55 - "os"
Cohesion: 0.14
Nodes (5): FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.23
Nodes (22): DetectionService, test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan() (+14 more)

### Community 57 - "oil_estimator.py"
Cohesion: 0.05
Nodes (51): load_model(), predict_weight(), _unavailable(), main(), _market_accuracy(), _mean(), fit(), grouped_cv() (+43 more)

### Community 58 - "numpy"
Cohesion: 0.45
Nodes (8): design(), fit(), grouped_cv(), load(), main(), metrics(), predict(), test_fit_script_refuses_small_datasets_and_uses_grouped_cv()

### Community 59 - "health_engine.py"
Cohesion: 0.14
Nodes (12): Verdict, ImageQuality, ObservationStatus, SceneContext, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings() (+4 more)

### Community 60 - "os"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 63 - "AIPredictionService"
Cohesion: 0.16
Nodes (4): get_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 65 - "react"
Cohesion: 0.11
Nodes (11): SettingsMenu(), SEVERITY_STYLES, ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE (+3 more)

### Community 66 - "auth_middleware.py"
Cohesion: 0.25
Nodes (4): get_orchestrator(), get_current_user_id(), ai_status(), decode_token()

### Community 69 - "os"
Cohesion: 0.22
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 70 - "Provider"
Cohesion: 0.20
Nodes (7): ProviderConfig, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 71 - "providers.py"
Cohesion: 0.10
Nodes (11): build_providers(), make(), ChatCompletionsProvider, _data_url(), ProviderError, GeminiTextProvider, _mime(), Provider (+3 more)

### Community 72 - "OpenRouterVisionError"
Cohesion: 0.32
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 73 - "benchmark_scan.py"
Cohesion: 0.20
Nodes (10): decode_image(), measure_quality(), bench_cv(), bench_imports(), bench_pipe(), main(), pct(), rss_mb() (+2 more)

### Community 75 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 76 - "scan_validation_route.py"
Cohesion: 0.21
Nodes (6): analyze(), normalise_mode(), prepare_image(), rejection_message(), validate_image(), test_pipeline_runs_end_to_end_on_blank_image_without_inventing_chickens()

### Community 77 - "RegisterUserSchema"
Cohesion: 0.29
Nodes (4): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email()

### Community 78 - "database.py"
Cohesion: 0.14
Nodes (7): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _resolve_ssl_ca_path(), BoundingBox, ChickenDetection, DetectionResponse

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.16
Nodes (11): AIPredictionController, get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema (+3 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "os"
Cohesion: 0.10
Nodes (16): _csv(), _env(), _flag(), _int(), load_settings(), extract_json(), CloudflareProvider, extract_cloudflare_text() (+8 more)

### Community 85 - "benchmark_scan.py"
Cohesion: 0.16
Nodes (7): _coerce(), load_params(), inside_fraction(), main(), iou(), main(), test_params_env_override()

### Community 88 - "ScanParams"
Cohesion: 0.17
Nodes (8): calibrate(), _get_detector(), ScanParams, _area(), _clip(), _framing_status(), _inter(), validate_detections()

### Community 89 - "FastAPI"
Cohesion: 0.10
Nodes (9): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), _maybe_warm_detector(), warm(), unhandled_exception_handler() (+1 more)

### Community 97 - "scan_validation_route.py"
Cohesion: 0.19
Nodes (7): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), model_diagnostics(), test_model_diagnostics_report_the_missing_weight_model_without_secrets()

### Community 99 - "map_bounded"
Cohesion: 0.17
Nodes (4): map_bounded(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit()

### Community 100 - "pytest"
Cohesion: 0.35
Nodes (6): ScanType, MeasurementSchema, test_user_correction_replaces_display_and_totals_but_keeps_ai_estimate(), test_invalid_measurement_rejected(), test_measurement_roundtrip_ownership_and_partial_update(), test_out_of_range_measurements_rejected()

### Community 102 - "CameraCaptureModal.jsx"
Cohesion: 0.42
Nodes (7): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), frameToBlob(), sampleGray(), useLiveValidation()

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.19
Nodes (11): env(), client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure() (+3 more)

## Knowledge Gaps
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `UserService` to `pytest`, `env.py`, `benchmark_scan.py`, `AuthController`, `RegisterUserSchema`, `test_abstract_email_service.py`, `test_scan_integrity.py`, `FastAPI`, `test_scan_validation_integration.py`, `gemini_client.py`, `UserController`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.11470985155195682 - nodes in this community are weakly interconnected._
- **Why does `AIPredictionService` connect `AIPredictionService` to `pytest`, `env.py`, `OpenRouterVisionError`, `benchmark_scan.py`, `database.py`, `ai_prediction_route.py`, `test_scan_integrity.py`, `.predict`, `test_farm_scenes.py`, `gemini_disease_classifier.py`, `test_scan_validation_integration.py`, `oil_estimator.py`, `count_chickens`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13940256045519203 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `RecentScansTable.jsx`, `CameraCaptureModal.jsx`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Dashboard.jsx`, `Register.jsx`, `ScanDetailModal.jsx`, `src/components/index.js`, `react-icons`, `Profile.jsx`, `Surface.jsx`, `FarmList.jsx`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.13363363363363365 - nodes in this community are weakly interconnected._