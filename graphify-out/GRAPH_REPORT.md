# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 362 files · ~125,679 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2368 nodes · 6732 edges · 119 communities (80 shown, 39 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 312 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `052f8ed2`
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
- react-icons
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
- pytest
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
- ScanHistory.jsx
- evaluate_health_screening.py
- ai_prediction_route.py
- math
- NeuronLedger
- load_settings
- dotenv
- map_bounded
- database.py
- test_automatic_pipeline.py
- detection_schema.py
- count_chickens
- scan_validation_route.py
- BaseModel
- EmailNotVerifiedError
- query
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
- `test_multi_angle_persistence_history_and_duplicate_submission()` --uses--> `BatchPredictionResponseSchema`  [INFERRED]
  backend/tests/test_scan_integrity.py → backend/schemas/ai_prediction_schema.py
- `test_invalid_measurement_rejected()` --uses--> `MeasurementSchema`  [INFERRED]
  backend/tests/test_measurements.py → backend/schemas/ai_prediction_schema.py
- `test_an_unsupported_candidate_cannot_be_approved()` --calls--> `approve()`  [EXTRACTED]
  backend/tests/test_automatic_pipeline.py → backend/scripts/model_registry.py
- `AIPredictionController` --uses--> `AIPredictionService`  [INFERRED]
  backend/controllers/ai_prediction_controller.py → backend/services/ai_prediction_service.py
- `get_predictions_by_session()` --uses--> `AIPredictionService`  [INFERRED]
  backend/routes/ai_prediction_route.py → backend/services/ai_prediction_service.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (119 total, 39 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.11
Nodes (22): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+14 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.14
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.12
Nodes (15): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+7 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.14
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "FarmLocationSelect"
Cohesion: 0.32
Nodes (4): emptyPlaceholder(), FarmLocationSelect(), handleSearchKey(), handleSelect()

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.08
Nodes (22): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), CameraDetectionOverlay(), ResultsView(), ScanValidationSummary(), Stat() (+14 more)

### Community 7 - "test_scan_integrity.py"
Cohesion: 0.09
Nodes (17): healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_quota_retry_replaces_previous_rows() (+9 more)

### Community 8 - "sqlalchemy"
Cohesion: 0.05
Nodes (21): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+13 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (24): AuthController, _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login() (+16 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (35): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+27 more)

### Community 11 - "react-icons"
Cohesion: 0.05
Nodes (33): SEVERITY_STYLES, AccuracyNotice(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE, PHASE_LABELS (+25 more)

### Community 12 - "Register.jsx"
Cohesion: 0.08
Nodes (24): App(), LoadingScreen(), ActiveFarmProvider(), HomeRedirect(), ProtectedRoute(), forgotPassword(), resendVerification(), verifyResetCode() (+16 more)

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
Cohesion: 0.07
Nodes (19): FeedbackAPI, ModalShell(), sizes, tones, AppModal(), sizeMap, variantConfig, ContactSupportContent() (+11 more)

### Community 17 - "test_measurement_status.py"
Cohesion: 0.19
Nodes (14): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+6 more)

### Community 18 - "Profile.jsx"
Cohesion: 0.18
Nodes (7): PasswordChecklist(), STRENGTH, ProfileAPI, ChangePasswordForm(), ToggleVisibility(), useProfile(), Profile()

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.08
Nodes (30): Badge(), sizes, tones, EmptyState(), paddings, radii, Surface(), tones (+22 more)

### Community 21 - "user_service.py"
Cohesion: 0.10
Nodes (15): _as_utc(), _hash_token(), FakeDB, FakeQuery, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_expired_and_wrong_tokens_rejected(), test_resend_cooldown() (+7 more)

### Community 22 - "load_knowledge"
Cohesion: 0.10
Nodes (18): Condition, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity(), VisibleLink (+10 more)

### Community 24 - "NotificationController"
Cohesion: 0.16
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.14
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.12
Nodes (11): _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions(), ImageQualityError (+3 more)

### Community 28 - "health_observation.py"
Cohesion: 0.10
Nodes (21): get_orchestrator(), ai_status(), ChickenObservation, good_item(), test_one_invalid_item_only_affects_that_chicken(), test_parse_discards_fields_the_model_must_not_supply(), test_parse_rejects_bad_json_wrong_count_and_bad_ids(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers() (+13 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.19
Nodes (10): MiniAvatar(), PoultryScanLoader(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar() (+2 more)

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.12
Nodes (15): test_named_disease_requires_confirmed_visible_signs(), test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), _apply_healthy_confidence_floor(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs() (+7 more)

### Community 31 - "UserController"
Cohesion: 0.18
Nodes (10): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+2 more)

### Community 32 - "agents.py"
Cohesion: 0.11
Nodes (21): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+13 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.14
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), presentChicken(), useAiPrediction() (+8 more)

### Community 35 - "openrouter_vision.py"
Cohesion: 0.14
Nodes (10): test_partial_or_malformed_batch_is_rejected(), _cannot_assess_result(), classify_diseases_batch_openrouter(), _detect_mime_type(), _extract_json_array(), get_disease_insights_batch_openrouter(), _image_to_data_url(), observe_batch_openrouter() (+2 more)

### Community 36 - "apiRequest"
Cohesion: 0.12
Nodes (27): apiRequest(), BASE_URL, downloadResearchCsv(), failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+19 more)

### Community 38 - "env.py"
Cohesion: 0.17
Nodes (15): Base, AIPrediction, ImageType, DetectedChicken, Farm, ScanPhoto, ScanSession, ScanStatus (+7 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.17
Nodes (23): screen_chicken(), summarize_screening(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities() (+15 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.08
Nodes (17): ActivityLogController, _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), unhandled_exception_handler(), ActivityLog (+9 more)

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
Cohesion: 0.29
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "orchestrator.py"
Cohesion: 0.12
Nodes (6): Settings, Orchestrator, ScanBudget, TaskResult, test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 49 - "detector.py"
Cohesion: 0.09
Nodes (23): _maybe_warm_detector(), warm(), detect(), filter_false_positives(), _get_model(), letterbox(), postprocess(), preprocess() (+15 more)

### Community 50 - "UserService"
Cohesion: 0.11
Nodes (10): User, UserService, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email(), test_change_password_flow() (+2 more)

### Community 51 - "Profile.jsx"
Cohesion: 0.15
Nodes (12): NotificationAPI, Button(), buttonStyles(), sizes, variants, NotificationsMenu(), timeAgo(), ProfileMenu() (+4 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.12
Nodes (20): AppLayout(), BottomNav(), QuickScanModal(), navLinks, navLinksRight, ActiveFarmContext, useActiveFarm(), buildFarmFormData() (+12 more)

### Community 55 - "os"
Cohesion: 0.14
Nodes (5): FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.20
Nodes (22): test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan() (+14 more)

### Community 57 - "pytest"
Cohesion: 0.10
Nodes (21): estimate_oil(), measured_yield_or_none(), oil_yield_percent(), OilMeasurementError, to_grams(), parse_row(), test_percentage_error_helper_and_oil_yield_are_separate_quantities(), test_invalid_measurement_rejected() (+13 more)

### Community 58 - "ScanParams"
Cohesion: 0.14
Nodes (12): calibrate(), _get_detector(), ScanParams, decode_image(), measure_quality(), _area(), _clip(), _framing_status() (+4 more)

### Community 59 - "health_engine.py"
Cohesion: 0.19
Nodes (8): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), _unavailable(), determine_status()

### Community 60 - "os"
Cohesion: 0.17
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 61 - "research_data.py"
Cohesion: 0.29
Nodes (7): export_rows(), import_csv(), _num(), _owned_chickens(), RowError, to_csv(), test_export_import_round_trip_validates_ownership_duplicates_and_pairs()

### Community 63 - "AIPredictionService"
Cohesion: 0.13
Nodes (4): get_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 65 - "ScaleReading"
Cohesion: 0.16
Nodes (5): ImageQuality, Observation, ScaleReading, SceneContext, scene_report()

### Community 66 - "oil_estimator.py"
Cohesion: 0.18
Nodes (10): fit(), grouped_cv(), load(), main(), model_diagnostics(), last_problems(), load_model(), model_problems() (+2 more)

### Community 69 - "numpy"
Cohesion: 0.24
Nodes (11): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+3 more)

### Community 70 - "Provider"
Cohesion: 0.11
Nodes (9): ProviderConfig, build_providers(), Provider, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__() (+1 more)

### Community 71 - "providers.py"
Cohesion: 0.08
Nodes (16): extract_json(), make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _data_url(), ProviderError, extract_cloudflare_text() (+8 more)

### Community 72 - "benchmark_scan.py"
Cohesion: 0.26
Nodes (8): _resolve_ssl_ca_path(), bench_cv(), bench_imports(), bench_pipe(), main(), pct(), rss_mb(), summary()

### Community 73 - "os"
Cohesion: 0.15
Nodes (14): _coerce(), load_params(), inside_fraction(), main(), iou(), main(), approve(), listing() (+6 more)

### Community 75 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 76 - "test_regression_workflow.py"
Cohesion: 0.17
Nodes (13): last_problems(), load_model(), predict_weight(), _unavailable(), estimate_weight(), _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts(), test_fitting_produces_an_activatable_artifact_and_reports_what_it_dropped() (+5 more)

### Community 77 - "ScanHistory.jsx"
Cohesion: 0.21
Nodes (5): deleteScanSummary(), getScanHistory(), getScanSummaryBySession(), useScanHistory(), ScanHistory()

### Community 78 - "evaluate_health_screening.py"
Cohesion: 0.21
Nodes (8): main(), _market_accuracy(), _mean(), classification_metrics(), test_classification_metrics_counts_inconclusive_separately(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems(), test_fitting_refuses_to_write_an_unsupported_artifact()

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.13
Nodes (12): AIPredictionController, get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema (+4 more)

### Community 82 - "math"
Cohesion: 0.16
Nodes (11): main(), evaluate(), _float(), weight_errors(), absolute_percentage_error(), _pairs(), regression_metrics(), scanner_accuracy_score() (+3 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "load_settings"
Cohesion: 0.24
Nodes (10): _csv(), _env(), _flag(), _int(), load_settings(), test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped(), test_mistral_is_gone_from_providers_and_routes_even_if_old_env_vars_remain() (+2 more)

### Community 85 - "dotenv"
Cohesion: 0.22
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 88 - "map_bounded"
Cohesion: 0.17
Nodes (4): map_bounded(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit()

### Community 89 - "database.py"
Cohesion: 0.12
Nodes (9): _detect_ssl_mode(), _ensure_database_exists(), get_db(), get_current_user_id(), export_measurements(), import_measurements(), scanner_accuracy(), create_access_token() (+1 more)

### Community 90 - "test_automatic_pipeline.py"
Cohesion: 0.27
Nodes (8): analyze(), jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), test_pipeline_runs_end_to_end_on_blank_image_without_inventing_chickens()

### Community 91 - "detection_schema.py"
Cohesion: 0.47
Nodes (3): BoundingBox, ChickenDetection, DetectionResponse

### Community 94 - "count_chickens"
Cohesion: 0.19
Nodes (3): DetectionController, count_chickens(), DetectionService

### Community 97 - "scan_validation_route.py"
Cohesion: 0.11
Nodes (10): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity(), DetectorUnavailable, normalise_mode(), prepare_image() (+2 more)

### Community 100 - "BaseModel"
Cohesion: 0.33
Nodes (6): DashboardStatsSchema, DiseaseBreakdownItemSchema, FarmHealthIndexItemSchema, RecentEventSchema, ScanHistoryItemSchema, ForgotPasswordResponseSchema

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.23
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

## Knowledge Gaps
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react-icons` connect `react-icons` to `useAuth`, `AiScan.jsx`, `FarmLocationSelect`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Dashboard.jsx`, `Register.jsx`, `ScanHistory.jsx`, `src/components/index.js`, `Profile.jsx`, `Profile.jsx`, `Surface.jsx`, `FarmList.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.11470985155195682 - nodes in this community are weakly interconnected._
- **Why does `User` connect `UserService` to `env.py`, `test_scan_integrity.py`, `benchmark_scan.py`, `test_regression_workflow.py`, `test_abstract_email_service.py`, `user_service.py`, `test_scan_validation_integration.py`, `gemini_client.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13940256045519203 - nodes in this community are weakly interconnected._
- **Why does `NeuronLedger` connect `NeuronLedger` to `test_ai_orchestrator.py`, `test_ai_agents.py`, `Provider`, `providers.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.11563367252543941 - nodes in this community are weakly interconnected._