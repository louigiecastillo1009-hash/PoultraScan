# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 359 files · ~124,211 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2342 nodes · 6631 edges · 112 communities (76 shown, 36 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 314 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d9ed5d6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- EditFarmModal.jsx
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
- frontend_src_components_index_button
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
- pytest
- test_scan_integrity.py
- health_engine.py
- os
- research_data.py
- AIPredictionService
- react
- oil_estimator.py
- numpy
- Provider
- providers.py
- OpenRouterVisionError
- os
- Dashboard.jsx
- test_regression_workflow.py
- ResultsView.jsx
- evaluate_health_screening.py
- ai_prediction_route.py
- math
- NeuronLedger
- load_settings
- CameraCaptureModal.jsx
- FastAPI
- FakeDB
- detection_schema.py
- count_chickens
- scan_validation_route.py
- test_validate_endpoint.py
- run_migrations_offline
- run_migrations_online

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
- `get_measurements()` --uses--> `DetectedChicken`  [INFERRED]
  backend/routes/ai_prediction_route.py → backend/models/detected_chicken.py
- `AIPredictionService` --uses--> `DetectedChicken`  [INFERRED]
  backend/services/ai_prediction_service.py → backend/models/detected_chicken.py
- `export_rows()` --uses--> `DetectedChicken`  [INFERRED]
  backend/services/research_data.py → backend/models/detected_chicken.py
- `_owned_chickens()` --uses--> `DetectedChicken`  [INFERRED]
  backend/services/research_data.py → backend/models/detected_chicken.py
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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenCard.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (112 total, 36 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.10
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.14
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.10
Nodes (20): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+12 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.13
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "EditFarmModal.jsx"
Cohesion: 0.18
Nodes (8): DeleteFarmModal(), EditFarmModal(), emptyPlaceholder(), FarmLocationSelect(), handleSearchKey(), handleSelect(), FarmModalShell(), composeFarmAddress()

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.16
Nodes (15): CameraDetectionOverlay(), ResultsView(), ScanValidationSummary(), Stat(), boxToRect(), clampToContainer(), clampToRect(), contentRect() (+7 more)

### Community 7 - "test_scan_integrity.py"
Cohesion: 0.10
Nodes (8): DetectionController, save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), save_compressed_image(), should_tile(), split_into_tiles()

### Community 8 - "sqlalchemy"
Cohesion: 0.05
Nodes (21): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+13 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (26): AuthController, _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login() (+18 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (35): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+27 more)

### Community 11 - "ScanDetailModal.jsx"
Cohesion: 0.08
Nodes (25): Badge(), sizes, tones, FarmCard(), FarmInfoCard(), CONFIG, ScanStatusBadge(), getPredictionsBySession() (+17 more)

### Community 12 - "Register.jsx"
Cohesion: 0.08
Nodes (21): App(), LoadingScreen(), ActiveFarmContext, ActiveFarmProvider(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES (+13 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.14
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 14 - "FarmController"
Cohesion: 0.13
Nodes (13): FarmController, Farm, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm() (+5 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.14
Nodes (11): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+3 more)

### Community 16 - "src/components/index.js"
Cohesion: 0.08
Nodes (18): FeedbackAPI, ModalShell(), sizes, tones, AppModal(), sizeMap, variantConfig, ContactSupportContent() (+10 more)

### Community 17 - "test_measurement_status.py"
Cohesion: 0.21
Nodes (13): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+5 more)

### Community 18 - "frontend_src_components_index_button"
Cohesion: 0.07
Nodes (12): AccuracyNotice(), PHASE_LABELS, ScanningView(), PasswordChecklist(), STRENGTH, NotFound(), ProfileAPI, ChangePasswordForm() (+4 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 21 - "user_service.py"
Cohesion: 0.10
Nodes (14): _as_utc(), EmailNotVerifiedError, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted(), test_too_long_password_rejected() (+6 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 24 - "NotificationController"
Cohesion: 0.16
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.14
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.12
Nodes (12): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+4 more)

### Community 28 - "health_observation.py"
Cohesion: 0.09
Nodes (17): map_bounded(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(), boom() (+9 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.19
Nodes (10): MiniAvatar(), PoultryScanLoader(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar() (+2 more)

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.15
Nodes (13): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+5 more)

### Community 31 - "UserController"
Cohesion: 0.19
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 32 - "agents.py"
Cohesion: 0.10
Nodes (22): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+14 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.14
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), presentChicken(), useAiPrediction() (+8 more)

### Community 35 - "openrouter_vision.py"
Cohesion: 0.16
Nodes (7): test_partial_or_malformed_batch_is_rejected(), _detect_mime_type(), _extract_json_array(), get_disease_insights_batch_openrouter(), _image_to_data_url(), observe_batch_openrouter(), ordered_image_results()

### Community 36 - "apiRequest"
Cohesion: 0.13
Nodes (29): apiRequest(), BASE_URL, downloadResearchCsv(), failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+21 more)

### Community 38 - "env.py"
Cohesion: 0.18
Nodes (14): Base, AIPrediction, ImageType, DetectedChicken, ScanPhoto, ScanSession, ScanStatus, ScanType (+6 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.16
Nodes (21): summarize_screening(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate(), test_hidden_regions_are_never_classified_healthy() (+13 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.15
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.09
Nodes (33): calibrate(), _get_detector(), ScanParams, extract_features(), guidance(), _area(), _clip(), _framing_status() (+25 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "json"
Cohesion: 0.24
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "orchestrator.py"
Cohesion: 0.11
Nodes (8): Settings, extract_json(), Orchestrator, ScanBudget, TaskResult, test_extract_json_handles_fences_and_prose(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 49 - "detector.py"
Cohesion: 0.10
Nodes (22): _maybe_warm_detector(), warm(), detect(), DetectorUnavailable, filter_false_positives(), _get_model(), letterbox(), postprocess() (+14 more)

### Community 50 - "UserService"
Cohesion: 0.11
Nodes (12): User, _hash_token(), UserService, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email() (+4 more)

### Community 51 - "Profile.jsx"
Cohesion: 0.12
Nodes (17): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, BottomNav(), NotificationsMenu() (+9 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.14
Nodes (28): screen_chicken(), interpret_scale_reading(), raw_obs(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested() (+20 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.15
Nodes (13): useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm() (+5 more)

### Community 55 - "os"
Cohesion: 0.09
Nodes (8): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.21
Nodes (21): test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan(), test_a_failure_while_saving_one_chicken_leaves_no_partial_rows() (+13 more)

### Community 57 - "pytest"
Cohesion: 0.13
Nodes (16): absolute_percentage_error(), estimate_oil(), test_invalid_measurement_rejected(), test_out_of_range_measurements_rejected(), test_invalid_measurements_raise_instead_of_returning_numbers(), test_legacy_assumption_is_labelled_unvalidated(), test_legacy_error_range_scales_with_weight_error(), test_no_weight_means_no_oil_estimate_not_zero() (+8 more)

### Community 58 - "test_scan_integrity.py"
Cohesion: 0.14
Nodes (13): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image() (+5 more)

### Community 59 - "health_engine.py"
Cohesion: 0.09
Nodes (14): ChickenObservation, ImageQuality, Observation, ObservationStatus, ScaleReading, SceneContext, ScreeningStatus, Visibility (+6 more)

### Community 60 - "os"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 61 - "research_data.py"
Cohesion: 0.16
Nodes (13): export_measurements(), import_measurements(), measured_yield_or_none(), export_rows(), import_csv(), _num(), _owned_chickens(), parse_row() (+5 more)

### Community 63 - "AIPredictionService"
Cohesion: 0.15
Nodes (6): get_measurements(), get_predictions_by_session(), save_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 65 - "react"
Cohesion: 0.10
Nodes (12): SettingsMenu(), SEVERITY_STYLES, ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE (+4 more)

### Community 66 - "oil_estimator.py"
Cohesion: 0.18
Nodes (11): fit(), grouped_cv(), load(), main(), last_problems(), load_model(), model_problems(), oil_yield_percent() (+3 more)

### Community 69 - "numpy"
Cohesion: 0.24
Nodes (11): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+3 more)

### Community 70 - "Provider"
Cohesion: 0.28
Nodes (6): _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 71 - "providers.py"
Cohesion: 0.07
Nodes (17): ProviderConfig, build_providers(), make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _data_url(), ProviderError (+9 more)

### Community 72 - "OpenRouterVisionError"
Cohesion: 0.22
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 73 - "os"
Cohesion: 0.10
Nodes (18): _resolve_ssl_ca_path(), _coerce(), load_params(), decode_image(), measure_quality(), inside_fraction(), main(), bench_cv() (+10 more)

### Community 75 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 76 - "test_regression_workflow.py"
Cohesion: 0.12
Nodes (19): last_problems(), load_model(), predict_weight(), _unavailable(), main(), model_diagnostics(), estimate_weight(), test_model_diagnostics_report_the_missing_weight_model_without_secrets() (+11 more)

### Community 77 - "ResultsView.jsx"
Cohesion: 0.17
Nodes (5): getScanSessionsByFarm(), formatDate(), formatScanType(), RecentScansTable(), useRecentScans()

### Community 78 - "evaluate_health_screening.py"
Cohesion: 0.24
Nodes (7): main(), _market_accuracy(), _mean(), classification_metrics(), test_classification_metrics_counts_inconclusive_separately(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems()

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.17
Nodes (8): AIPredictionController, _parse_reported(), predict_disease(), BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema, MeasurementResponseSchema, MeasurementSchema

### Community 82 - "math"
Cohesion: 0.33
Nodes (5): evaluate(), _float(), _pairs(), regression_metrics(), scanner_accuracy_score()

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "load_settings"
Cohesion: 0.27
Nodes (10): _csv(), _env(), _flag(), _int(), load_settings(), test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped(), test_mistral_is_gone_from_providers_and_routes_even_if_old_env_vars_remain() (+2 more)

### Community 85 - "CameraCaptureModal.jsx"
Cohesion: 0.42
Nodes (7): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), frameToBlob(), sampleGray(), useLiveValidation()

### Community 89 - "FastAPI"
Cohesion: 0.09
Nodes (12): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status() (+4 more)

### Community 91 - "detection_schema.py"
Cohesion: 0.47
Nodes (3): BoundingBox, ChickenDetection, DetectionResponse

### Community 97 - "scan_validation_route.py"
Cohesion: 0.13
Nodes (11): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), analyze(), DetectionService, normalise_mode() (+3 more)

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.23
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

## Knowledge Gaps
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `oil_estimator.py`, `openrouter_vision.py`, `test_scan_integrity.py`, `env.py`, `OpenRouterVisionError`, `os`, `ai_prediction_route.py`, `test_measurement_status.py`, `test_farm_scenes.py`, `.predict`, `FastAPI`, `test_scan_validation_integration.py`, `count_chickens`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 26 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.10359408033826638 - nodes in this community are weakly interconnected._
- **Why does `react-icons` connect `useAuth` to `react`, `AiScan.jsx`, `EditFarmModal.jsx`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Dashboard.jsx`, `Register.jsx`, `ResultsView.jsx`, `ScanDetailModal.jsx`, `src/components/index.js`, `frontend_src_components_index_button`, `Profile.jsx`, `Surface.jsx`, `CameraCaptureModal.jsx`, `FarmList.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13940256045519203 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `EditFarmModal.jsx`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Dashboard.jsx`, `Register.jsx`, `ResultsView.jsx`, `ScanDetailModal.jsx`, `src/components/index.js`, `frontend_src_components_index_button`, `Profile.jsx`, `Surface.jsx`, `CameraCaptureModal.jsx`, `FarmList.jsx`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.09503843466107617 - nodes in this community are weakly interconnected._