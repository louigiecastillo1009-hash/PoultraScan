# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 367 files · ~127,934 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2397 nodes · 6811 edges · 124 communities (83 shown, 41 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 311 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6ddf5e60`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- FarmLocationSelect
- CameraCaptureModal.jsx
- test_scan_integrity.py
- sqlalchemy
- AuthController
- frontend/package.json
- react
- Register.jsx
- test_abstract_email_service.py
- FarmController
- chicken_image_route.py
- src/components/index.js
- test_measurement_status.py
- Profile.jsx
- project.yml
- Surface.jsx
- user_service.py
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
- openrouter_vision.py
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
- test_oil_estimator.py
- ScanParams
- health_engine.py
- os
- research_data.py
- AIPredictionService
- ScaleReading
- oil_estimator.py
- numpy
- Provider
- providers.py
- benchmark_scan.py
- os
- Dashboard.jsx
- test_regression_workflow.py
- frontend_src_components_index_button
- main.py
- ai_prediction_route.py
- math
- NeuronLedger
- ScanCard.jsx
- ScanDetailModal.jsx
- test_scan_integrity.py
- auth_middleware.py
- test_automatic_pipeline.py
- detection_schema.py
- count_chickens
- scan_validation_route.py
- test_single_mode_counting.py
- EmailNotVerifiedError
- model_registry.py
- test_validate_endpoint.py
- run_migrations_offline
- run_migrations_online
- thumbnailSrc
- _fake_world
- Badge.jsx
- database.py
- test_invalid_measurement_rejected

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 78 edges
2. `react` - 68 edges
3. `AIPredictionService` - 60 edges
4. `Fake` - 53 edges
5. `screen_chicken()` - 52 edges
6. `apiRequest()` - 50 edges
7. `react-router-dom` - 36 edges
8. `UserService` - 35 edges
9. `Base` - 32 edges
10. `review_screenings()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `ScanSessionService` --uses--> `ScanSession`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `ScanSessionService` --uses--> `ScanStatus`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `FarmService` --uses--> `Farm`  [INFERRED]
  backend/services/farm_service.py → backend/models/farm.py
- `ChickenImageService` --uses--> `ChickenImage`  [INFERRED]
  backend/services/chicken_image_service.py → backend/models/chicken_image.py
- `ScanSummaryService` --uses--> `DetectedChicken`  [INFERRED]
  backend/services/scan_summary_service.py → backend/models/detected_chicken.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenCard.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (124 total, 41 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.10
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.14
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.08
Nodes (22): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+14 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.15
Nodes (38): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+30 more)

### Community 5 - "FarmLocationSelect"
Cohesion: 0.32
Nodes (4): emptyPlaceholder(), FarmLocationSelect(), handleSearchKey(), handleSelect()

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.07
Nodes (32): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), CameraDetectionOverlay(), ResultsView(), ScanValidationSummary(), Stat() (+24 more)

### Community 7 - "test_scan_integrity.py"
Cohesion: 0.10
Nodes (8): save_farm_image(), compress_image(), convert_to_jpeg(), decode_photo(), preprocess_image(), save_compressed_image(), should_tile(), split_into_tiles()

### Community 8 - "sqlalchemy"
Cohesion: 0.05
Nodes (21): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+13 more)

### Community 9 - "AuthController"
Cohesion: 0.12
Nodes (26): AuthController, _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login() (+18 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+28 more)

### Community 11 - "react"
Cohesion: 0.08
Nodes (11): tones, SEVERITY_STYLES, ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE (+3 more)

### Community 12 - "Register.jsx"
Cohesion: 0.10
Nodes (25): LoadingScreen(), HomeRedirect(), ProtectedRoute(), checkServerHealth(), forgotPassword(), resendVerification(), resetPassword(), verifyEmail() (+17 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.14
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 14 - "FarmController"
Cohesion: 0.12
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.18
Nodes (9): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+1 more)

### Community 16 - "src/components/index.js"
Cohesion: 0.12
Nodes (18): ModalShell(), sizes, AppModal(), sizeMap, variantConfig, ContactSupportContent(), FeedbackModal(), Footer() (+10 more)

### Community 17 - "test_measurement_status.py"
Cohesion: 0.16
Nodes (19): oil_status(), _reason(), weight_status(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), codes(), Row (+11 more)

### Community 18 - "Profile.jsx"
Cohesion: 0.14
Nodes (7): PasswordChecklist(), STRENGTH, ProfileAPI, ChangePasswordForm(), ToggleVisibility(), useProfile(), Profile()

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 21 - "user_service.py"
Cohesion: 0.08
Nodes (20): _as_utc(), _hash_token(), test_out_of_range_measurements_rejected(), FakeDB, FakeQuery, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected() (+12 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 24 - "NotificationController"
Cohesion: 0.15
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.14
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.10
Nodes (11): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+3 more)

### Community 28 - "health_observation.py"
Cohesion: 0.10
Nodes (15): map_bounded(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom(), build_prompt(), _gemini() (+7 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.17
Nodes (10): MiniAvatar(), PoultryScanLoader(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar() (+2 more)

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.17
Nodes (9): test_named_disease_requires_confirmed_visible_signs(), fail_gemini(), _apply_healthy_confidence_floor(), classify_disease_with_gemini(), _confirmed_visible_signs(), DiseaseClassificationError, _hash_image(), _load_cache() (+1 more)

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
Cohesion: 0.14
Nodes (15): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+7 more)

### Community 35 - "openrouter_vision.py"
Cohesion: 0.12
Nodes (14): fail_router(), _cannot_assess_result(), classify_diseases_batch_with_gemini(), _parse_framing(), _sanitize_confidence(), _sanitize_disease_name(), classify_diseases_batch_openrouter(), _detect_mime_type() (+6 more)

### Community 36 - "apiRequest"
Cohesion: 0.12
Nodes (26): apiRequest(), BASE_URL, downloadResearchCsv(), failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+18 more)

### Community 38 - "env.py"
Cohesion: 0.19
Nodes (14): Base, AIPrediction, ChickenImage, ImageType, DetectedChicken, Farm, ScanPhoto, ScanSession (+6 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.19
Nodes (22): screen_chicken(), summarize_screening(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate() (+14 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.16
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.15
Nodes (23): extract_features(), guidance(), box(), _client(), _det(), _jpeg(), status(), test_box_extending_past_frame_is_partial() (+15 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "json"
Cohesion: 0.29
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "orchestrator.py"
Cohesion: 0.10
Nodes (9): Settings, Orchestrator, ScanBudget, TaskResult, test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_parallel_review_never_mixes_chickens(), test_request_budget_is_exact_under_concurrent_reservation(), test_review_chunks_run_concurrently_and_the_request_cap_still_holds() (+1 more)

### Community 49 - "detector.py"
Cohesion: 0.10
Nodes (22): _maybe_warm_detector(), warm(), detect(), DetectorUnavailable, filter_false_positives(), _get_model(), letterbox(), postprocess() (+14 more)

### Community 50 - "UserService"
Cohesion: 0.12
Nodes (8): User, UserService, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email(), create_access_token()

### Community 51 - "Profile.jsx"
Cohesion: 0.11
Nodes (17): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, BottomNav(), NotificationsMenu() (+9 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.16
Nodes (20): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+12 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.11
Nodes (16): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+8 more)

### Community 55 - "os"
Cohesion: 0.09
Nodes (8): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.18
Nodes (23): MeasurementSchema, test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation() (+15 more)

### Community 57 - "test_oil_estimator.py"
Cohesion: 0.13
Nodes (16): main(), _market_accuracy(), _mean(), estimate_oil(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems(), test_invalid_measurements_raise_instead_of_returning_numbers(), test_legacy_assumption_is_labelled_unvalidated() (+8 more)

### Community 58 - "ScanParams"
Cohesion: 0.15
Nodes (10): calibrate(), _get_detector(), ScanParams, drop_weak_when_confident(), _area(), _clip(), _framing_status(), _inter() (+2 more)

### Community 59 - "health_engine.py"
Cohesion: 0.19
Nodes (8): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), _unavailable(), determine_status()

### Community 60 - "os"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 61 - "research_data.py"
Cohesion: 0.18
Nodes (12): export_measurements(), import_measurements(), scanner_accuracy(), measured_yield_or_none(), export_rows(), import_csv(), _num(), _owned_chickens() (+4 more)

### Community 63 - "AIPredictionService"
Cohesion: 0.12
Nodes (5): get_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_unavailable_classification_is_unknown_not_healthy()

### Community 65 - "ScaleReading"
Cohesion: 0.13
Nodes (6): ChickenObservation, ImageQuality, Observation, ScaleReading, SceneContext, scene_report()

### Community 66 - "oil_estimator.py"
Cohesion: 0.14
Nodes (15): fit(), grouped_cv(), load(), main(), last_problems(), load_model(), model_problems(), oil_yield_percent() (+7 more)

### Community 69 - "numpy"
Cohesion: 0.24
Nodes (11): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+3 more)

### Community 70 - "Provider"
Cohesion: 0.09
Nodes (8): ProviderConfig, build_providers(), make(), ChatCompletionsProvider, ProviderError, GeminiTextProvider, Provider, _utcnow()

### Community 71 - "providers.py"
Cohesion: 0.08
Nodes (21): _csv(), _env(), _flag(), _int(), load_settings(), extract_json(), classify_cloudflare_error(), CloudflareProvider (+13 more)

### Community 72 - "benchmark_scan.py"
Cohesion: 0.20
Nodes (11): _resolve_ssl_ca_path(), decode_image(), measure_quality(), bench_cv(), bench_imports(), bench_pipe(), main(), pct() (+3 more)

### Community 73 - "os"
Cohesion: 0.18
Nodes (8): _coerce(), load_params(), inside_fraction(), main(), iou(), main(), main(), score()

### Community 75 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 76 - "test_regression_workflow.py"
Cohesion: 0.11
Nodes (19): last_problems(), load_model(), predict_weight(), _unavailable(), main(), evaluate(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied() (+11 more)

### Community 77 - "frontend_src_components_index_button"
Cohesion: 0.10
Nodes (8): AccuracyNotice(), PHASE_LABELS, ScanningView(), getScanSessionsByFarm(), formatDate(), formatScanType(), RecentScansTable(), useRecentScans()

### Community 78 - "main.py"
Cohesion: 0.13
Nodes (9): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), unhandled_exception_handler(), Config, model_diagnostics() (+1 more)

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.13
Nodes (11): AIPredictionController, get_db(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema (+3 more)

### Community 82 - "math"
Cohesion: 0.18
Nodes (9): _float(), weight_errors(), absolute_percentage_error(), classification_metrics(), _pairs(), regression_metrics(), scanner_accuracy_score(), test_classification_metrics_counts_inconclusive_separately() (+1 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "ScanCard.jsx"
Cohesion: 0.17
Nodes (7): ConfirmDeleteModal(), HealthBreakdown(), MarketReadyBar(), ScanCard(), ScanRow(), StatusBadge(), formatDateTime()

### Community 85 - "ScanDetailModal.jsx"
Cohesion: 0.21
Nodes (10): presentChicken(), getPredictionsBySession(), ChickenPredictionCard(), DetailStat(), TONES, ManualScanLog(), ScanDetailModal(), LABELS (+2 more)

### Community 88 - "test_scan_integrity.py"
Cohesion: 0.21
Nodes (12): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image() (+4 more)

### Community 89 - "auth_middleware.py"
Cohesion: 0.20
Nodes (4): get_orchestrator(), get_current_user_id(), ai_status(), decode_token()

### Community 90 - "test_automatic_pipeline.py"
Cohesion: 0.17
Nodes (9): DetectionService, rejection_message(), jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), env() (+1 more)

### Community 91 - "detection_schema.py"
Cohesion: 0.24
Nodes (4): ImageTypeSchema, BoundingBox, ChickenDetection, DetectionResponse

### Community 97 - "scan_validation_route.py"
Cohesion: 0.14
Nodes (10): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), analyze(), normalise_mode(), prepare_image() (+2 more)

### Community 100 - "test_single_mode_counting.py"
Cohesion: 0.32
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 102 - "model_registry.py"
Cohesion: 0.38
Nodes (8): approve(), listing(), main(), _paths(), _read(), rollback(), test_an_unsupported_candidate_cannot_be_approved(), test_candidate_approval_archives_the_previous_model_and_rollback_restores_it()

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.23
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 118 - "thumbnailSrc"
Cohesion: 0.40
Nodes (5): EditFarmModal(), FarmCard(), FarmInfoCard(), composeFarmAddress(), thumbnailSrc()

### Community 120 - "_fake_world"
Cohesion: 0.28
Nodes (6): _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 121 - "Badge.jsx"
Cohesion: 0.31
Nodes (6): Badge(), sizes, tones, CONFIG, ScanStatusBadge(), CONFIG

## Knowledge Gaps
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react-icons` connect `useAuth` to `AiScan.jsx`, `FarmLocationSelect`, `CameraCaptureModal.jsx`, `frontend/package.json`, `react`, `Register.jsx`, `frontend_src_components_index_button`, `Dashboard.jsx`, `src/components/index.js`, `Profile.jsx`, `Profile.jsx`, `Surface.jsx`, `ScanDetailModal.jsx`, `thumbnailSrc`, `FarmList.jsx`, `ScanCard.jsx`, `Badge.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.10359408033826638 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `FarmLocationSelect`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Register.jsx`, `src/components/index.js`, `Profile.jsx`, `Surface.jsx`, `avatarIcons.jsx`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `Profile.jsx`, `FarmList.jsx`, `Dashboard.jsx`, `frontend_src_components_index_button`, `ScanCard.jsx`, `ScanDetailModal.jsx`, `thumbnailSrc`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13940256045519203 - nodes in this community are weakly interconnected._
- **Why does `screen_chicken()` connect `test_health_engine.py` to `agents.py`, `ScaleReading`, `test_ai_agents.py`, `env.py`, `test_measurement_status.py`, `test_farm_scenes.py`, `load_knowledge`, `test_scan_validation_integration.py`, `health_engine.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.08182349503214495 - nodes in this community are weakly interconnected._