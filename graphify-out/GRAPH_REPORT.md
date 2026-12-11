# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 398 files · ~146,902 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 6, .onnx 2, .css 2)

## Summary
- 2647 nodes · 7481 edges · 118 communities (85 shown, 33 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 343 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `44c0dbfe`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- ui/index.js
- ResultsView.jsx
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
- test_password_policy_and_verification.py
- load_knowledge
- ._is_healthy
- gemini_client.py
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
- json
- orchestrator.py
- vercel.json
- detector.py
- UserService
- datetime
- test_farm_scenes.py
- FarmList.jsx
- auth_controller.py
- AIPredictionService
- pytest
- scan_validation_route.py
- ChickenObservation
- torch_reference_detector.py
- research_data.py
- Provider
- load_settings
- Dashboard.jsx
- numpy
- health_engine.py
- providers.py
- test_oil_estimator.py
- test_plain_language.py
- c9d2f7a1b3e5_add_hybrid_screening_columns.py
- test_regression_workflow.py
- apiClient.js
- useLiveValidation.js
- auth_controller.py
- math
- NeuronLedger
- ScanDetailModal.jsx
- CameraCaptureModal.jsx
- FastAPI
- test_scan_integrity.py
- evaluate_health_screening.py
- os
- ScanValidationSummary.jsx
- analyze
- fetch_recognition_eval_set.py
- test_single_mode_counting.py
- OpenRouterVisionError
- datetime
- test_validate_endpoint.py
- dotenv
- frontend_src_components_index_button
- rate_limit.py
- pytest

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 78 edges
2. `react` - 70 edges
3. `AIPredictionService` - 62 edges
4. `Fake` - 53 edges
5. `screen_chicken()` - 52 edges
6. `apiRequest()` - 50 edges
7. `UserService` - 40 edges
8. `analyze()` - 38 edges
9. `react-router-dom` - 36 edges
10. `Base` - 33 edges

## Surprising Connections (you probably didn't know these)
- `detect()` --uses--> `ScanParams`  [INFERRED]
  backend/scan_cv/detector.py → backend/scan_cv/config.py
- `detect_tiled()` --uses--> `ScanParams`  [INFERRED]
  backend/scan_cv/detector.py → backend/scan_cv/config.py
- `enhance()` --uses--> `ScanParams`  [INFERRED]
  backend/scan_cv/detector.py → backend/scan_cv/config.py
- `filter_false_positives()` --uses--> `ScanParams`  [INFERRED]
  backend/scan_cv/detector.py → backend/scan_cv/config.py
- `_lenient()` --uses--> `ScanParams`  [INFERRED]
  backend/scan_cv/detector.py → backend/scan_cv/config.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenCard.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 5-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`

## Communities (118 total, 33 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.10
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.13
Nodes (14): ScanSessionController, ScanStatus, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status() (+6 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.11
Nodes (14): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+6 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.14
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "ui/index.js"
Cohesion: 0.33
Nodes (4): LoadingScreen(), PoultryScanLoader(), HomeRedirect(), ProtectedRoute()

### Community 6 - "ResultsView.jsx"
Cohesion: 0.21
Nodes (8): CameraDetectionOverlay(), ResultsView(), boxToRect(), clampToContainer(), clampToRect(), contentRect(), detectionToNorm(), normaliseBox()

### Community 7 - "test_email_verification_session.py"
Cohesion: 0.09
Nodes (4): _as_utc(), EmailNotVerifiedError, EmailVerificationError, test_simultaneous_verification_has_exactly_one_winner()

### Community 8 - "sqlalchemy"
Cohesion: 0.04
Nodes (17): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+9 more)

### Community 9 - "AuthController"
Cohesion: 0.11
Nodes (25): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+17 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.08
Nodes (34): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2, @tailwindcss/vite@^4.3.2 (+26 more)

### Community 11 - "react"
Cohesion: 0.11
Nodes (6): FeedbackAPI, SettingsMenu(), SEVERITY_STYLES, ReportedSymptomsPicker(), VIEWS, react

### Community 12 - "Register.jsx"
Cohesion: 0.08
Nodes (27): App(), ActiveFarmProvider(), AuthAlert(), TONES, HIGHLIGHTS, PasswordChecklist(), STRENGTH, ResendVerification() (+19 more)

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
Cohesion: 0.06
Nodes (32): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, ModalShell(), sizes (+24 more)

### Community 17 - "verificationMachine.js"
Cohesion: 0.20
Nodes (16): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, READY_AFTER (+8 more)

### Community 18 - "Profile.jsx"
Cohesion: 0.11
Nodes (9): ProfileMenu(), ProfileAPI, useProfile(), Profile(), deleteScanSummary(), getScanHistory(), getScanSummaryBySession(), useScanHistory() (+1 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 21 - "test_password_policy_and_verification.py"
Cohesion: 0.10
Nodes (15): _hash_token(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted(), test_token_is_stored_hashed_and_differs_from_the_link_token() (+7 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.11
Nodes (15): test_partial_or_malformed_batch_is_rejected(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights() (+7 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.08
Nodes (19): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), test_verifier_parses_answers_and_ignores_garbage(), _ask_models(), _parse(), _shrink(), verify_chicken(), _build_model_chain(), _convert_box_2d_to_pixel_box() (+11 more)

### Community 28 - "health_observation.py"
Cohesion: 0.12
Nodes (19): ChickenObservation, good_item(), test_one_invalid_item_only_affects_that_chicken(), test_parse_discards_fields_the_model_must_not_supply(), test_parse_rejects_bad_json_wrong_count_and_bad_ids(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one() (+11 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.17
Nodes (9): MiniAvatar(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar(), resolveAvatarSrc() (+1 more)

### Community 30 - "test_enhanced_detection.py"
Cohesion: 0.09
Nodes (21): calibrate(), _get_detector(), ScanParams, drop_weak_when_confident(), _area(), _clip(), display_box(), _framing_status() (+13 more)

### Community 31 - "UserController"
Cohesion: 0.19
Nodes (10): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+2 more)

### Community 32 - "agents.py"
Cohesion: 0.07
Nodes (24): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+16 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.12
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+8 more)

### Community 35 - "openrouter_vision.py"
Cohesion: 0.12
Nodes (13): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+5 more)

### Community 36 - "apiRequest"
Cohesion: 0.17
Nodes (18): apiRequest(), setAuthToken(), AuthContext, AuthProvider(), checkServerHealth(), forgotPassword(), getCurrentUser(), googleLogin() (+10 more)

### Community 38 - "env.py"
Cohesion: 0.14
Nodes (19): Base, run_migrations_offline(), run_migrations_online(), downgrade(), upgrade(), AIPrediction, ImageType, DetectedChicken (+11 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.19
Nodes (22): screen_chicken(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted() (+14 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.07
Nodes (22): ActivityLogController, _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), _maybe_warm_detector(), warm() (+14 more)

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
Cohesion: 0.16
Nodes (8): _parse_reported(), _col(), read_first_sheet(), get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "orchestrator.py"
Cohesion: 0.11
Nodes (8): Settings, extract_json(), Orchestrator, ScanBudget, TaskResult, test_extract_json_handles_fences_and_prose(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 49 - "detector.py"
Cohesion: 0.08
Nodes (29): detect(), detect_tiled(), DetectorUnavailable, enhance(), filter_false_positives(), _get_model(), _lenient(), letterbox() (+21 more)

### Community 50 - "UserService"
Cohesion: 0.11
Nodes (11): User, UserService, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email(), env() (+3 more)

### Community 51 - "datetime"
Cohesion: 0.15
Nodes (13): _utcnow(), NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user() (+5 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.14
Nodes (14): ActiveFarmContext, useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm() (+6 more)

### Community 55 - "auth_controller.py"
Cohesion: 0.12
Nodes (8): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "AIPredictionService"
Cohesion: 0.05
Nodes (50): AIPredictionController, DetectionController, get_measurements(), get_predictions_by_session(), predict_disease(), save_measurements(), count_chickens(), AIPredictionService (+42 more)

### Community 57 - "pytest"
Cohesion: 0.14
Nodes (13): fit(), grouped_cv(), load(), main(), load_model(), model_problems(), oil_yield_percent(), OilMeasurementError (+5 more)

### Community 58 - "scan_validation_route.py"
Cohesion: 0.10
Nodes (12): validate_scan_image(), _validation_capacity(), available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), normalise_mode() (+4 more)

### Community 59 - "ChickenObservation"
Cohesion: 0.16
Nodes (5): ImageQuality, Observation, ScaleReading, SceneContext, scene_report()

### Community 60 - "torch_reference_detector.py"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 61 - "research_data.py"
Cohesion: 0.16
Nodes (11): export_measurements(), import_measurements(), scanner_accuracy(), measured_yield_or_none(), export_rows(), import_csv(), _num(), _owned_chickens() (+3 more)

### Community 63 - "Provider"
Cohesion: 0.11
Nodes (9): ProviderConfig, build_providers(), Provider, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__() (+1 more)

### Community 65 - "load_settings"
Cohesion: 0.24
Nodes (10): _csv(), _env(), _flag(), _int(), load_settings(), test_cloudflare_config_needs_both_credentials_and_can_be_switched_off(), test_default_models_exclude_the_deprecated_qwen_and_paid_only_models_are_dropped(), test_mistral_is_gone_from_providers_and_routes_even_if_old_env_vars_remain() (+2 more)

### Community 66 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 69 - "numpy"
Cohesion: 0.12
Nodes (21): cv(), main(), metrics(), cv_predict(), grouped_folds(), main(), metrics(), design() (+13 more)

### Community 70 - "health_engine.py"
Cohesion: 0.16
Nodes (9): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), _unavailable(), determine_status() (+1 more)

### Community 71 - "providers.py"
Cohesion: 0.09
Nodes (13): make(), ChatCompletionsProvider, classify_cloudflare_error(), CloudflareProvider, _data_url(), ProviderError, extract_cloudflare_text(), GeminiTextProvider (+5 more)

### Community 72 - "test_oil_estimator.py"
Cohesion: 0.22
Nodes (10): estimate_oil(), test_legacy_assumption_is_labelled_unvalidated(), test_legacy_error_range_scales_with_weight_error(), test_no_weight_means_no_oil_estimate_not_zero(), test_oil_fit_script_refuses_small_data_and_writes_model_otherwise(), test_percentage_error_formula(), test_regression_metrics_known_values(), test_regression_model_used_inside_range_and_errors_propagate() (+2 more)

### Community 73 - "test_plain_language.py"
Cohesion: 0.22
Nodes (4): summarize_screening(), all_texts(), test_health_summary_uses_plain_summary_and_stays_short(), test_no_directional_labels_or_technical_terms_in_user_text()

### Community 76 - "test_regression_workflow.py"
Cohesion: 0.17
Nodes (11): load_model(), model_problems(), predict_weight(), _unavailable(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied(), _synthetic_weight_csv(), test_fitting_produces_an_activatable_artifact_and_reports_what_it_dropped() (+3 more)

### Community 77 - "apiClient.js"
Cohesion: 0.10
Nodes (23): BASE_URL, downloadResearchCsv(), failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send(), ChickenCard() (+15 more)

### Community 78 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 79 - "auth_controller.py"
Cohesion: 0.10
Nodes (10): get_orchestrator(), _session_response(), _set_session_cookie(), _welcome_email_task_for(), get_current_user_id(), optional_user_id(), ai_status(), get_google_user_info() (+2 more)

### Community 82 - "math"
Cohesion: 0.17
Nodes (10): main(), evaluate(), _float(), weight_errors(), absolute_percentage_error(), _pairs(), regression_metrics(), scanner_accuracy_score() (+2 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "ScanDetailModal.jsx"
Cohesion: 0.07
Nodes (29): Badge(), sizes, tones, MeasurementEditor(), presentChicken(), FarmCard(), FarmInfoCard(), CONFIG (+21 more)

### Community 85 - "CameraCaptureModal.jsx"
Cohesion: 0.21
Nodes (11): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), TONE_STYLE, fullscreenElement(), useFullscreen(), cropFraction() (+3 more)

### Community 87 - "FastAPI"
Cohesion: 0.11
Nodes (14): _detect_ssl_mode(), _ensure_database_exists(), get_db(), BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema, MeasurementResponseSchema, MeasurementSchema (+6 more)

### Community 88 - "test_scan_integrity.py"
Cohesion: 0.08
Nodes (18): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), observe(), test_out_of_order_response_stays_attached_to_correct_image(), test_quota_retry_replaces_previous_rows() (+10 more)

### Community 90 - "evaluate_health_screening.py"
Cohesion: 0.24
Nodes (7): main(), _market_accuracy(), _mean(), classification_metrics(), test_classification_metrics_counts_inconclusive_separately(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems()

### Community 93 - "os"
Cohesion: 0.11
Nodes (19): _resolve_ssl_ca_path(), main(), measure(), photos_of(), convert(), list_archive(), main(), parse_stamp() (+11 more)

### Community 94 - "ScanValidationSummary.jsx"
Cohesion: 0.27
Nodes (7): ScanValidationSummary(), Stat(), SCAN_MODES, STATUS, statusInfo(), TONE_CLASSES, WEIGHT_METHOD_LABELS

### Community 95 - "analyze"
Cohesion: 0.12
Nodes (25): analyze(), recognise(), whole_photo_detection(), Evidence, local_verdict(), LocalVerdict, settle(), ev() (+17 more)

### Community 97 - "fetch_recognition_eval_set.py"
Cohesion: 0.15
Nodes (7): get_reportable_symptoms(), get_scan_params(), runtime(), get(), main(), download(), search()

### Community 100 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 101 - "OpenRouterVisionError"
Cohesion: 0.22
Nodes (6): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, observe_batch_openrouter(), OpenRouterVisionError

### Community 102 - "datetime"
Cohesion: 0.11
Nodes (25): _coerce(), load_params(), decode_image(), measure_quality(), inside_fraction(), main(), bench_cv(), bench_imports() (+17 more)

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 104 - "dotenv"
Cohesion: 0.20
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 112 - "frontend_src_components_index_button"
Cohesion: 0.09
Nodes (18): react-dom@^19.2.7, AccuracyNotice(), PHASE_LABELS, ScanningView(), getScanSessionsByFarm(), DeleteFarmModal(), EditFarmModal(), emptyPlaceholder() (+10 more)

### Community 115 - "rate_limit.py"
Cohesion: 0.29
Nodes (3): client_ip(), enforce(), RateLimiter

### Community 122 - "pytest"
Cohesion: 0.26
Nodes (8): last_problems(), test_invalid_measurement_rejected(), test_a_valid_weight_artifact_activates_and_predicts(), test_incomplete_or_unsupported_weight_artifacts_are_never_activated(), test_oil_artifact_guard(), test_row_validation_catches_unit_mistakes_and_impossible_oil(), test_unreadable_artifact_is_rejected_not_crashing(), _write()

## Knowledge Gaps
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `openrouter_vision.py`, `OpenRouterVisionError`, `env.py`, `datetime`, `test_farm_scenes.py`, `FastAPI`, `._is_healthy`, `gemini_client.py`, `test_scan_integrity.py`, `test_enhanced_detection.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 26 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.10359408033826638 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `ui/index.js`, `ResultsView.jsx`, `frontend/package.json`, `Register.jsx`, `src/components/index.js`, `verificationMachine.js`, `Profile.jsx`, `Surface.jsx`, `avatarIcons.jsx`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `FarmList.jsx`, `Dashboard.jsx`, `useLiveValidation.js`, `ScanDetailModal.jsx`, `CameraCaptureModal.jsx`, `frontend_src_components_index_button`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.1346153846153846 - nodes in this community are weakly interconnected._
- **Why does `react-icons` connect `useAuth` to `AiScan.jsx`, `Dashboard.jsx`, `ResultsView.jsx`, `frontend/package.json`, `react`, `Register.jsx`, `apiClient.js`, `src/components/index.js`, `frontend_src_components_index_button`, `Profile.jsx`, `Surface.jsx`, `CameraCaptureModal.jsx`, `FarmList.jsx`, `ScanDetailModal.jsx`, `avatarIcons.jsx`, `ScanValidationSummary.jsx`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.11205073995771671 - nodes in this community are weakly interconnected._