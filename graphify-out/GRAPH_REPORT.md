# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 412 files · ~157,645 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 6, .onnx 2, .css 2)

## Summary
- 2825 nodes · 7995 edges · 123 communities (89 shown, 34 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 363 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `15884369`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- test_ai_agents.py
- test_segmentation.py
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
- frontend_src_components_index_button
- project.yml
- Surface.jsx
- user_service.py
- load_knowledge
- AIPredictionService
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
- NotificationsMenu.jsx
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
- scan_validation_route.py
- scene_context.py
- torch_reference_detector.py
- research_data.py
- _fake_world
- CloudflareProvider
- Dashboard.jsx
- numpy
- health_engine.py
- providers.py
- test_automatic_pipeline.py
- test_scale_reading.py
- test_scan_integrity.py
- test_regression_workflow.py
- apiClient.js
- useLiveValidation.js
- sqlalchemy_orm
- math
- NeuronLedger
- ScanDetailModal.jsx
- ref_node_assert
- ai_prediction_route.py
- test_scan_integrity.py
- test_enhanced_scan.py
- test_framing_feedback.py
- test_measurement_status.py
- csv
- auth_middleware.py
- analyze
- json
- database.py
- evaluate_health_screening.py
- test_single_mode_counting.py
- os
- test_validate_endpoint.py
- EnhancedScanFlow.jsx
- test_plain_language.py
- chicken_verifier.py
- FakeDB

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 79 edges
2. `AIPredictionService` - 77 edges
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
- `ScanSessionService` --uses--> `ScanStatus`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `ScanSessionService` --uses--> `ScanSession`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `FeedbackController` --uses--> `EmailService`  [INFERRED]
  backend/controllers/feedback_controller.py → backend/services/email_service.py
- `FarmService` --uses--> `Farm`  [INFERRED]
  backend/services/farm_service.py → backend/models/farm.py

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

## Communities (123 total, 34 thin omitted)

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

### Community 5 - "test_segmentation.py"
Cohesion: 0.07
Nodes (32): available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), attach_segmentation(), available(), available_sam() (+24 more)

### Community 6 - "ResultsView.jsx"
Cohesion: 0.13
Nodes (13): CameraDetectionOverlay(), ResultsView(), boxToRect(), clampToContainer(), clampToRect(), contentRect(), detectionToNorm(), normaliseBox() (+5 more)

### Community 7 - "test_email_verification_session.py"
Cohesion: 0.10
Nodes (3): EmailNotVerifiedError, EmailVerificationError, test_simultaneous_verification_has_exactly_one_winner()

### Community 8 - "sqlalchemy"
Cohesion: 0.05
Nodes (23): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+15 more)

### Community 9 - "AuthController"
Cohesion: 0.15
Nodes (19): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), resend_verification(), reset_password() (+11 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (35): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+27 more)

### Community 11 - "react"
Cohesion: 0.07
Nodes (11): FeedbackAPI, SettingsMenu(), SEVERITY_STYLES, ChickenCard(), MeasurementEditor(), ReportedSymptomsPicker(), METHODS, ScanValidationSummary() (+3 more)

### Community 12 - "Register.jsx"
Cohesion: 0.09
Nodes (24): LoadingScreen(), HomeRedirect(), ProtectedRoute(), AuthAlert(), TONES, HIGHLIGHTS, ResendVerification(), ForgotPassword() (+16 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.09
Nodes (22): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development() (+14 more)

### Community 14 - "FarmController"
Cohesion: 0.12
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (11): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+3 more)

### Community 16 - "src/components/index.js"
Cohesion: 0.07
Nodes (30): AppLayout(), Button(), buttonStyles(), sizes, variants, ModalShell(), sizes, tones (+22 more)

### Community 17 - "verificationMachine.js"
Cohesion: 0.16
Nodes (20): TONE_STYLE, fullscreenElement(), useFullscreen(), useVerificationView(), classify(), GLYPH, HOLD, initialView() (+12 more)

### Community 18 - "frontend_src_components_index_button"
Cohesion: 0.07
Nodes (18): AccuracyNotice(), PHASE_LABELS, ScanningView(), PasswordChecklist(), STRENGTH, DeleteFarmModal(), EditFarmModal(), emptyPlaceholder() (+10 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 21 - "user_service.py"
Cohesion: 0.10
Nodes (16): _as_utc(), _hash_token(), _Commitless, test_change_password_flow(), query(), test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted() (+8 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.10
Nodes (4): AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_confirmed_scale_weight_wins_and_the_original_estimate_is_preserved()

### Community 25 - "gemini_client.py"
Cohesion: 0.12
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.12
Nodes (12): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), _filter_implausible(), GeminiCountingError, _get_image_dimensions() (+4 more)

### Community 28 - "health_observation.py"
Cohesion: 0.12
Nodes (20): ChickenObservation, good_item(), test_one_invalid_item_only_affects_that_chicken(), test_parse_discards_fields_the_model_must_not_supply(), test_parse_rejects_bad_json_wrong_count_and_bad_ids(), test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one() (+12 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.17
Nodes (10): MiniAvatar(), PoultryScanLoader(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar() (+2 more)

### Community 30 - "test_enhanced_detection.py"
Cohesion: 0.12
Nodes (19): tile_grid(), _area(), _clip(), display_box(), _framing_status(), _inter(), validate_detections(), b() (+11 more)

### Community 31 - "UserController"
Cohesion: 0.16
Nodes (11): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+3 more)

### Community 32 - "agents.py"
Cohesion: 0.07
Nodes (24): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+16 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.12
Nodes (15): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+7 more)

### Community 35 - "openrouter_vision.py"
Cohesion: 0.08
Nodes (25): test_named_disease_requires_confirmed_visible_signs(), test_partial_or_malformed_batch_is_rejected(), test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini() (+17 more)

### Community 36 - "apiRequest"
Cohesion: 0.09
Nodes (33): apiRequest(), BASE_URL, downloadResearchCsv(), failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+25 more)

### Community 38 - "env.py"
Cohesion: 0.16
Nodes (17): Base, run_migrations_offline(), run_migrations_online(), AIPrediction, ImageType, DetectedChicken, Farm, ScanPhoto (+9 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.19
Nodes (22): screen_chicken(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted() (+14 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.07
Nodes (20): ActivityLogController, FeedbackController, _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), _log_model_status(), unhandled_exception_handler() (+12 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.10
Nodes (29): extract_features(), predict_weight(), _unavailable(), estimate_weight(), test_regression_executes_when_its_documented_requirements_are_satisfied(), test_width_outside_trained_range_is_unavailable_not_extrapolated(), box(), _client() (+21 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (36): make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result(), test_a_deprecated_model_is_skipped_for_the_day_but_the_provider_keeps_working() (+28 more)

### Community 44 - "NotificationsMenu.jsx"
Cohesion: 0.33
Nodes (4): NotificationAPI, NotificationsMenu(), timeAgo(), useNotifications()

### Community 46 - "orchestrator.py"
Cohesion: 0.10
Nodes (8): Settings, Orchestrator, ScanBudget, TaskResult, test_errors_propagate_like_a_plain_loop(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 49 - "detector.py"
Cohesion: 0.08
Nodes (29): _maybe_warm_detector(), warm(), ScanParams, detect(), detect_tiled(), DetectorUnavailable, enhance(), filter_false_positives() (+21 more)

### Community 50 - "UserService"
Cohesion: 0.13
Nodes (6): User, UserService, env(), make_user(), test_a_new_link_replaces_the_old_one(), test_resend_cooldown()

### Community 51 - "datetime"
Cohesion: 0.16
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 53 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 54 - "FarmList.jsx"
Cohesion: 0.10
Nodes (16): App(), ActiveFarmContext, ActiveFarmProvider(), useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById() (+8 more)

### Community 55 - "auth_controller.py"
Cohesion: 0.10
Nodes (9): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _session_response(), _set_session_cookie(), _welcome_email_task_for(), app_url(), EmailService (+1 more)

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.19
Nodes (24): DetectionService, mask_summary(), test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_scale_value_is_not_used_for_weight_or_readiness_until_the_user_confirms(), test_sitting_bird_on_a_scale_without_a_marker_gets_reasons_and_a_confirmable_scale_weight(), _det(), photo(), _result() (+16 more)

### Community 57 - "pytest"
Cohesion: 0.09
Nodes (30): fit(), grouped_cv(), load(), main(), absolute_percentage_error(), _pairs(), regression_metrics(), estimate_oil() (+22 more)

### Community 58 - "scan_validation_route.py"
Cohesion: 0.18
Nodes (7): validate_scan_image(), _validation_capacity(), normalise_mode(), prepare_image(), rejection_message(), validate_image(), _vision_check()

### Community 59 - "scene_context.py"
Cohesion: 0.14
Nodes (5): ScaleReading, SceneContext, _capacity_value(), _number(), scene_report()

### Community 60 - "torch_reference_detector.py"
Cohesion: 0.19
Nodes (6): detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 61 - "research_data.py"
Cohesion: 0.15
Nodes (14): export_measurements(), import_measurements(), scanner_accuracy(), measured_yield_or_none(), export_rows(), import_csv(), _num(), _owned_chickens() (+6 more)

### Community 63 - "_fake_world"
Cohesion: 0.11
Nodes (9): ProviderConfig, build_providers(), Provider, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__() (+1 more)

### Community 65 - "CloudflareProvider"
Cohesion: 0.13
Nodes (14): _csv(), _env(), _flag(), _int(), load_settings(), extract_json(), CloudflareProvider, main() (+6 more)

### Community 66 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 69 - "numpy"
Cohesion: 0.14
Nodes (18): model_problems(), cv_predict(), grouped_folds(), main(), metrics(), design(), distance_consistency(), fit() (+10 more)

### Community 70 - "health_engine.py"
Cohesion: 0.13
Nodes (11): ImageQuality, Observation, ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _region_findings(), _report() (+3 more)

### Community 71 - "providers.py"
Cohesion: 0.10
Nodes (12): make(), ChatCompletionsProvider, classify_cloudflare_error(), _data_url(), ProviderError, extract_cloudflare_text(), GeminiTextProvider, _mime() (+4 more)

### Community 72 - "test_automatic_pipeline.py"
Cohesion: 0.19
Nodes (9): calibrate(), _get_detector(), jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image() (+1 more)

### Community 73 - "test_scale_reading.py"
Cohesion: 0.19
Nodes (21): interpret_scale_display(), _attach(), Chick, raw(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used(), test_an_independent_visual_estimate_is_kept_untouched(), test_capacity_is_not_a_reading() (+13 more)

### Community 75 - "test_scan_integrity.py"
Cohesion: 0.14
Nodes (13): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image() (+5 more)

### Community 76 - "test_regression_workflow.py"
Cohesion: 0.15
Nodes (14): last_problems(), load_model(), model_diagnostics(), test_model_diagnostics_report_the_missing_weight_model_without_secrets(), _synthetic_weight_csv(), test_a_valid_weight_artifact_activates_and_predicts(), test_evaluation_script_reports_methods_and_distance_consistency(), test_fitting_produces_an_activatable_artifact_and_reports_what_it_dropped() (+6 more)

### Community 77 - "apiClient.js"
Cohesion: 0.14
Nodes (16): Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE, presentChicken(), BY_STATUS, diseaseText() (+8 more)

### Community 78 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 79 - "sqlalchemy_orm"
Cohesion: 0.15
Nodes (6): _detect_ssl_mode(), _ensure_database_exists(), get_db(), BoundingBox, ChickenDetection, DetectionResponse

### Community 82 - "math"
Cohesion: 0.18
Nodes (9): main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), scanner_accuracy_score(), test_percentage_error_helper_and_oil_yield_are_separate_quantities() (+1 more)

### Community 83 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 84 - "ScanDetailModal.jsx"
Cohesion: 0.08
Nodes (28): Badge(), sizes, tones, FarmCard(), FarmInfoCard(), formatDate(), formatScanType(), RecentScansTable() (+20 more)

### Community 85 - "ref_node_assert"
Cohesion: 0.17
Nodes (7): cropFraction(), defaultFill(), MAX_DEFAULT_CROP, createLatestRun(), HEALTH, acquireScrollLock(), scrollLockCount()

### Community 87 - "ai_prediction_route.py"
Cohesion: 0.15
Nodes (11): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema (+3 more)

### Community 88 - "test_scan_integrity.py"
Cohesion: 0.13
Nodes (7): save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), save_compressed_image(), should_tile(), split_into_tiles()

### Community 89 - "test_enhanced_scan.py"
Cohesion: 0.14
Nodes (18): aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), env(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other() (+10 more)

### Community 90 - "test_framing_feedback.py"
Cohesion: 0.20
Nodes (18): guidance(), block(), _upload_text(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther() (+10 more)

### Community 91 - "test_measurement_status.py"
Cohesion: 0.19
Nodes (13): oil_status(), _reason(), weight_status(), codes(), Row, test_an_available_weight_has_no_reasons(), test_an_ineligible_detection_is_reported_as_such(), test_model_and_marker_present_but_no_value_means_outside_trained_range() (+5 more)

### Community 93 - "csv"
Cohesion: 0.13
Nodes (8): main(), metrics(), convert(), list_archive(), main(), parse_stamp(), _col(), read_first_sheet()

### Community 94 - "auth_middleware.py"
Cohesion: 0.29
Nodes (4): get_current_user_id(), optional_user_id(), create_access_token(), decode_token()

### Community 95 - "analyze"
Cohesion: 0.10
Nodes (26): analyze(), drop_weak_when_confident(), recognise(), whole_photo_detection(), Evidence, local_verdict(), LocalVerdict, settle() (+18 more)

### Community 97 - "json"
Cohesion: 0.11
Nodes (12): get_reportable_symptoms(), get_scan_params(), runtime(), get(), main(), download(), search(), get_disease_recommendation() (+4 more)

### Community 99 - "evaluate_health_screening.py"
Cohesion: 0.27
Nodes (6): main(), _market_accuracy(), _mean(), classification_metrics(), test_evaluation_script_reports_only_measured_extras(), test_health_evaluation_script_compares_both_systems()

### Community 100 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 102 - "os"
Cohesion: 0.08
Nodes (34): _resolve_ssl_ca_path(), _coerce(), load_params(), decode_image(), measure_quality(), inside_fraction(), main(), bench_cv() (+26 more)

### Community 103 - "test_validate_endpoint.py"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 111 - "EnhancedScanFlow.jsx"
Cohesion: 0.22
Nodes (16): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame() (+8 more)

### Community 113 - "test_plain_language.py"
Cohesion: 0.22
Nodes (4): summarize_screening(), all_texts(), test_health_summary_uses_plain_summary_and_stays_short(), test_no_directional_labels_or_technical_terms_in_user_text()

### Community 115 - "chicken_verifier.py"
Cohesion: 0.11
Nodes (16): cv(), test_identical_photos_are_checked_once_and_failures_are_not_cached(), test_the_vision_check_is_rate_limited(), test_verifier_parses_answers_and_ignores_garbage(), test_one_request_per_photo_cached_and_failures_not_cached(), _ask_models(), _parse(), _shrink() (+8 more)

### Community 118 - "FakeDB"
Cohesion: 0.26
Nodes (5): register(), RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email()

## Knowledge Gaps
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `test_enhanced_scan.py`, `database.py`, `openrouter_vision.py`, `env.py`, `os`, `test_automatic_pipeline.py`, `test_scale_reading.py`, `test_scan_integrity.py`, `sqlalchemy_orm`, `test_farm_scenes.py`, `ai_prediction_route.py`, `test_scan_validation_integration.py`, `gemini_client.py`, `test_measurement_status.py`, `test_enhanced_detection.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 32 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 32 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.0966183574879227 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `orchestrator.py` to `agents.py`, `os`, `providers.py`, `test_ai_orchestrator.py`, `_fake_world`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13940256045519203 - nodes in this community are weakly interconnected._
- **Why does `react-icons` connect `useAuth` to `AiScan.jsx`, `Dashboard.jsx`, `apiRequest`, `ResultsView.jsx`, `frontend/package.json`, `react`, `NotificationsMenu.jsx`, `apiClient.js`, `Register.jsx`, `EnhancedScanFlow.jsx`, `src/components/index.js`, `verificationMachine.js`, `frontend_src_components_index_button`, `Surface.jsx`, `ScanDetailModal.jsx`, `FarmList.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.09503843466107617 - nodes in this community are weakly interconnected._