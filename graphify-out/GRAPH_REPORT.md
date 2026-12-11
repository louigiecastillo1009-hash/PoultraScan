# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 376 files · ~134,294 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2467 nodes · 7006 edges · 122 communities (81 shown, 41 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 319 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f95e494f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- NotificationController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- main.jsx
- CameraCaptureModal.jsx
- compress_image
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
- frontend_src_components_index_button
- project.yml
- Surface.jsx
- user_service.py
- load_knowledge
- ScanSummaryService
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
- BottomNav.jsx
- test_farm_scenes.py
- FarmList.jsx
- os
- test_scan_validation_integration.py
- test_oil_estimator.py
- test_automatic_pipeline.py
- health_engine.py
- os
- research_data.py
- AIPredictionService
- load_settings
- oil_estimator.py
- numpy
- ScaleReading
- providers.py
- benchmark_scan.py
- os
- RegisterUserSchema
- test_regression_workflow.py
- numpy
- main.py
- ai_prediction_route.py
- math
- NeuronLedger
- ScanDetailModal.jsx
- map_bounded
- test_scan_integrity.py
- csv
- evaluate_health_screening.py
- detection_schema.py
- count_chickens
- FakeDB
- scan_validation_route.py
- test_single_mode_counting.py
- OpenRouterVisionError
- datetime
- test_validate_endpoint.py
- run_migrations_offline
- read_xlsx_simple.py
- openrouter_vision.py

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 78 edges
2. `react` - 68 edges
3. `AIPredictionService` - 61 edges
4. `Fake` - 53 edges
5. `screen_chicken()` - 52 edges
6. `apiRequest()` - 50 edges
7. `react-router-dom` - 36 edges
8. `UserService` - 35 edges
9. `Base` - 32 edges
10. `review_screenings()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `convert()` --calls--> `read_first_sheet()`  [INFERRED]
  backend/scripts/import_awka_dataset.py → backend/scripts/read_xlsx_simple.py
- `test_an_unsupported_candidate_cannot_be_approved()` --calls--> `approve()`  [EXTRACTED]
  backend/tests/test_automatic_pipeline.py → backend/scripts/model_registry.py
- `test_registry_lists_candidates_under_their_own_kind()` --calls--> `listing()`  [INFERRED]
  backend/tests/test_regression_workflow.py → backend/scripts/model_registry.py
- `ScanSessionService` --uses--> `ScanSession`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `ChickenImageService` --uses--> `ChickenImage`  [INFERRED]
  backend/services/chicken_image_service.py → backend/models/chicken_image.py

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
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`

## Communities (122 total, 41 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.10
Nodes (23): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+15 more)

### Community 1 - "NotificationController"
Cohesion: 0.07
Nodes (26): NotificationController, ScanSessionController, Notification, ScanStatus, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id() (+18 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.13
Nodes (18): ScanSummaryController, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history(), get_scan_summary_by_id() (+10 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.14
Nodes (40): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+32 more)

### Community 5 - "main.jsx"
Cohesion: 0.12
Nodes (9): App(), sizes, ActiveFarmContext, ActiveFarmProvider(), emptyPlaceholder(), FarmLocationSelect(), handleSearchKey(), handleSelect() (+1 more)

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.08
Nodes (30): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), CameraDetectionOverlay(), ResultsView(), frameToBlob(), sampleGray() (+22 more)

### Community 7 - "compress_image"
Cohesion: 0.31
Nodes (3): save_farm_image(), compress_image(), save_compressed_image()

### Community 8 - "sqlalchemy"
Cohesion: 0.05
Nodes (21): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+13 more)

### Community 9 - "AuthController"
Cohesion: 0.13
Nodes (23): AuthController, _send_welcome_email_task(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login(), login(), logout() (+15 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (35): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+27 more)

### Community 11 - "react"
Cohesion: 0.08
Nodes (12): FeedbackAPI, tones, SEVERITY_STYLES, ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL (+4 more)

### Community 12 - "Register.jsx"
Cohesion: 0.11
Nodes (22): checkServerHealth(), forgotPassword(), resendVerification(), resetPassword(), verifyEmail(), verifyResetCode(), AuthAlert(), TONES (+14 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.09
Nodes (22): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development() (+14 more)

### Community 14 - "FarmController"
Cohesion: 0.12
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (10): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+2 more)

### Community 16 - "src/components/index.js"
Cohesion: 0.09
Nodes (21): ModalShell(), AppModal(), sizeMap, variantConfig, ContactSupportContent(), FeedbackModal(), Footer(), navigateLinks (+13 more)

### Community 17 - "test_measurement_status.py"
Cohesion: 0.19
Nodes (14): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+6 more)

### Community 18 - "frontend_src_components_index_button"
Cohesion: 0.09
Nodes (14): AccuracyNotice(), PHASE_LABELS, ScanningView(), PasswordChecklist(), STRENGTH, DeleteFarmModal(), EditFarmModal(), FarmModalShell() (+6 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.09
Nodes (25): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+17 more)

### Community 21 - "user_service.py"
Cohesion: 0.10
Nodes (13): EmailNotVerifiedError, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted(), test_too_long_password_rejected(), test_weak_passwords_rejected() (+5 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.14
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.08
Nodes (18): DetectionService, normalise_mode(), prepare_image(), rejection_message(), validate_image(), test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box() (+10 more)

### Community 28 - "health_observation.py"
Cohesion: 0.12
Nodes (19): ChickenObservation, good_item(), test_one_invalid_item_only_affects_that_chicken(), test_parse_discards_fields_the_model_must_not_supply(), test_parse_rejects_bad_json_wrong_count_and_bad_ids(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one() (+11 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.20
Nodes (9): MiniAvatar(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar(), resolveAvatarSrc() (+1 more)

### Community 30 - "test_enhanced_detection.py"
Cohesion: 0.16
Nodes (16): _area(), _clip(), display_box(), _framing_status(), _inter(), validate_detections(), b(), test_display_box_is_padded_clamped_and_leaves_original_untouched() (+8 more)

### Community 31 - "UserController"
Cohesion: 0.20
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 32 - "agents.py"
Cohesion: 0.10
Nodes (22): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+14 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.13
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), presentChicken(), useAiPrediction() (+8 more)

### Community 35 - "openrouter_vision.py"
Cohesion: 0.14
Nodes (13): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache() (+5 more)

### Community 36 - "apiRequest"
Cohesion: 0.09
Nodes (31): apiRequest(), BASE_URL, downloadResearchCsv(), failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+23 more)

### Community 38 - "env.py"
Cohesion: 0.16
Nodes (19): Base, AIPrediction, ChickenImage, ImageType, DetectedChicken, Farm, ScanPhoto, ScanSession (+11 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.17
Nodes (23): screen_chicken(), summarize_screening(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities() (+15 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.16
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.12
Nodes (25): calibrate(), _get_detector(), extract_features(), guidance(), box(), _client(), _det(), _jpeg() (+17 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.12
Nodes (37): classify_cloudflare_error(), make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result() (+29 more)

### Community 44 - "json"
Cohesion: 0.33
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "orchestrator.py"
Cohesion: 0.11
Nodes (10): Settings, Orchestrator, ScanBudget, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__() (+2 more)

### Community 49 - "detector.py"
Cohesion: 0.07
Nodes (32): _maybe_warm_detector(), warm(), ScanParams, detect(), detect_tiled(), DetectorUnavailable, enhance(), filter_false_positives() (+24 more)

### Community 50 - "UserService"
Cohesion: 0.15
Nodes (8): User, _as_utc(), _hash_token(), UserService, test_expired_and_wrong_tokens_rejected(), test_resend_cooldown(), test_verification_token_roundtrip_and_single_use(), _user()

### Community 51 - "BottomNav.jsx"
Cohesion: 0.11
Nodes (17): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, BottomNav(), NotificationsMenu() (+9 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.11
Nodes (13): useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm() (+5 more)

### Community 55 - "os"
Cohesion: 0.12
Nodes (7): _is_production(), _send_verification_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.16
Nodes (22): test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan() (+14 more)

### Community 57 - "test_oil_estimator.py"
Cohesion: 0.17
Nodes (14): estimate_oil(), last_problems(), load_model(), to_grams(), test_classification_metrics_counts_inconclusive_separately(), test_legacy_assumption_is_labelled_unvalidated(), test_legacy_error_range_scales_with_weight_error(), test_no_weight_means_no_oil_estimate_not_zero() (+6 more)

### Community 58 - "test_automatic_pipeline.py"
Cohesion: 0.24
Nodes (10): analyze(), drop_weak_when_confident(), jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_percentage_error_helper_and_oil_yield_are_separate_quantities(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why() (+2 more)

### Community 59 - "health_engine.py"
Cohesion: 0.19
Nodes (8): ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report(), _unavailable(), determine_status()

### Community 60 - "os"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 61 - "research_data.py"
Cohesion: 0.16
Nodes (12): export_measurements(), import_measurements(), scanner_accuracy(), measured_yield_or_none(), OilMeasurementError, export_rows(), import_csv(), _num() (+4 more)

### Community 63 - "AIPredictionService"
Cohesion: 0.13
Nodes (5): get_measurements(), get_predictions_by_session(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake()

### Community 65 - "load_settings"
Cohesion: 0.13
Nodes (14): _csv(), _env(), _flag(), _int(), load_settings(), extract_json(), TaskResult, main() (+6 more)

### Community 66 - "oil_estimator.py"
Cohesion: 0.24
Nodes (8): fit(), grouped_cv(), load(), main(), model_problems(), oil_yield_percent(), test_invalid_measurements_raise_instead_of_returning_numbers(), test_oil_yield_formula()

### Community 69 - "numpy"
Cohesion: 0.20
Nodes (12): model_problems(), design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main() (+4 more)

### Community 70 - "ScaleReading"
Cohesion: 0.16
Nodes (5): ImageQuality, Observation, ScaleReading, SceneContext, scene_report()

### Community 71 - "providers.py"
Cohesion: 0.07
Nodes (15): ProviderConfig, build_providers(), make(), ChatCompletionsProvider, CloudflareProvider, _data_url(), ProviderError, extract_cloudflare_text() (+7 more)

### Community 72 - "benchmark_scan.py"
Cohesion: 0.18
Nodes (11): _resolve_ssl_ca_path(), decode_image(), measure_quality(), bench_cv(), bench_imports(), bench_pipe(), main(), pct() (+3 more)

### Community 73 - "os"
Cohesion: 0.22
Nodes (9): _coerce(), load_params(), inside_fraction(), main(), iou(), main(), main(), score() (+1 more)

### Community 75 - "RegisterUserSchema"
Cohesion: 0.21
Nodes (6): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email()

### Community 76 - "test_regression_workflow.py"
Cohesion: 0.17
Nodes (14): last_problems(), load_model(), predict_weight(), _unavailable(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied(), test_a_valid_weight_artifact_activates_and_predicts(), test_incomplete_or_unsupported_weight_artifacts_are_never_activated() (+6 more)

### Community 77 - "numpy"
Cohesion: 0.31
Nodes (8): cv_predict(), grouped_folds(), main(), metrics(), parse_stamp(), test_arabic_indic_timestamps_are_parsed(), test_grouped_folds_never_split_a_group(), test_metrics_perfect_and_mean_baseline()

### Community 78 - "main.py"
Cohesion: 0.09
Nodes (10): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), unhandled_exception_handler(), get_current_user_id(), Config (+2 more)

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.15
Nodes (12): AIPredictionController, _detect_ssl_mode(), _ensure_database_exists(), get_db(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema (+4 more)

### Community 82 - "math"
Cohesion: 0.14
Nodes (12): main(), evaluate(), _float(), weight_errors(), absolute_percentage_error(), _pairs(), regression_metrics(), scanner_accuracy_score() (+4 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "ScanDetailModal.jsx"
Cohesion: 0.09
Nodes (25): Badge(), sizes, tones, FarmCard(), FarmInfoCard(), CONFIG, ScanStatusBadge(), getPredictionsBySession() (+17 more)

### Community 85 - "map_bounded"
Cohesion: 0.15
Nodes (5): map_bounded(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest()

### Community 88 - "test_scan_integrity.py"
Cohesion: 0.11
Nodes (15): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image() (+7 more)

### Community 89 - "csv"
Cohesion: 0.25
Nodes (6): cv(), main(), metrics(), convert(), _synthetic_weight_csv(), test_fitting_produces_an_activatable_artifact_and_reports_what_it_dropped()

### Community 90 - "evaluate_health_screening.py"
Cohesion: 0.27
Nodes (6): main(), _market_accuracy(), _mean(), classification_metrics(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems()

### Community 91 - "detection_schema.py"
Cohesion: 0.47
Nodes (3): BoundingBox, ChickenDetection, DetectionResponse

### Community 97 - "scan_validation_route.py"
Cohesion: 0.17
Nodes (5): get_reportable_symptoms(), get_scan_params(), runtime(), validate_scan_image(), _validation_capacity()

### Community 100 - "test_single_mode_counting.py"
Cohesion: 0.32
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 101 - "OpenRouterVisionError"
Cohesion: 0.28
Nodes (5): test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), DiseaseClassificationError, OpenRouterVisionError

### Community 102 - "datetime"
Cohesion: 0.14
Nodes (13): main(), measure(), photos_of(), list_archive(), main(), approve(), listing(), main() (+5 more)

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.23
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 120 - "openrouter_vision.py"
Cohesion: 0.16
Nodes (7): test_partial_or_malformed_batch_is_rejected(), _detect_mime_type(), _extract_json_array(), get_disease_insights_batch_openrouter(), _image_to_data_url(), observe_batch_openrouter(), ordered_image_results()

## Knowledge Gaps
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `openrouter_vision.py`, `test_automatic_pipeline.py`, `OpenRouterVisionError`, `env.py`, `benchmark_scan.py`, `ai_prediction_route.py`, `test_measurement_status.py`, `test_farm_scenes.py`, `test_enhanced_detection.py`, `openrouter_vision.py`, `test_scan_validation_integration.py`, `test_scan_integrity.py`, `count_chickens`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.10359408033826638 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `main.jsx`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Register.jsx`, `src/components/index.js`, `frontend_src_components_index_button`, `BottomNav.jsx`, `Surface.jsx`, `ScanDetailModal.jsx`, `FarmList.jsx`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `NotificationController` be split into smaller, more focused modules?**
  _Cohesion score 0.07226107226107226 - nodes in this community are weakly interconnected._
- **Why does `react-icons` connect `useAuth` to `AiScan.jsx`, `apiRequest`, `main.jsx`, `CameraCaptureModal.jsx`, `frontend/package.json`, `react`, `Register.jsx`, `src/components/index.js`, `frontend_src_components_index_button`, `BottomNav.jsx`, `Surface.jsx`, `ScanDetailModal.jsx`, `FarmList.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.13363363363363365 - nodes in this community are weakly interconnected._