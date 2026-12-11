# Graph Report - Poultry Scanner  (2026-12-11)

## Corpus Check
- 333 files · ~106,075 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 2015 nodes · 5584 edges · 110 communities (72 shown, 38 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 257 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f4647651`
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
- Surface.jsx
- Register.jsx
- test_abstract_email_service.py
- FarmController
- chicken_image_route.py
- app/index.js
- test_scan_integrity.py
- react-icons
- project.yml
- Dashboard.jsx
- test_password_policy_and_verification.py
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
- Orchestrator
- vercel.json
- main.py
- UserService
- Profile.jsx
- main.jsx
- FarmList.jsx
- os
- test_scan_validation_integration.py
- oil_estimator.py
- CameraCaptureModal.jsx
- health_engine.py
- ui/index.js
- detection_service.py
- AIPredictionService
- react
- EmailNotVerifiedError
- os
- orchestrator.py
- ScanDetailModal.jsx
- FarmLocationSelect
- FastAPI
- openrouter_vision.py
- decide_market_readiness
- ai_prediction_route.py
- ChickenWeightEstimator
- ScanCard.jsx
- b8d4e6c2f9a1_add_ai_prediction_insight_columns.py
- ScanParams
- RegisterUserSchema
- pipeline.py
- count_chickens
- ai/config.py
- predict_weight
- Badge.jsx
- validate_detections
- pick_models
- _welcome_email_task_for
- query
- env
- run_migrations_online

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 78 edges
2. `react` - 67 edges
3. `AIPredictionService` - 51 edges
4. `apiRequest()` - 51 edges
5. `Fake` - 40 edges
6. `react-router-dom` - 36 edges
7. `UserService` - 35 edges
8. `screen_chicken()` - 33 edges
9. `Base` - 30 edges
10. `User` - 27 edges

## Surprising Connections (you probably didn't know these)
- `Fake` --uses--> `ProviderConfig`  [INFERRED]
  backend/tests/ai_fakes.py → backend/ai/config.py
- `review_screenings()` --uses--> `Orchestrator`  [INFERRED]
  backend/ai/agents.py → backend/ai/orchestrator.py
- `Orchestrator` --uses--> `Provider`  [INFERRED]
  backend/ai/orchestrator.py → backend/ai/providers.py
- `Orchestrator` --uses--> `ProviderError`  [INFERRED]
  backend/ai/orchestrator.py → backend/ai/providers.py
- `test_reasoner_failure_falls_back_for_that_task_only_and_keeps_results()` --uses--> `ProviderError`  [INFERRED]
  backend/tests/test_ai_agents.py → backend/ai/providers.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenCard.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 5-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`

## Communities (110 total, 38 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.12
Nodes (21): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+13 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.14
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.08
Nodes (24): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+16 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "test_ai_agents.py"
Cohesion: 0.22
Nodes (30): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+22 more)

### Community 5 - "CreateNotificationSchema"
Cohesion: 0.15
Nodes (12): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+4 more)

### Community 6 - "CameraCaptureModal.jsx"
Cohesion: 0.18
Nodes (12): CameraDetectionOverlay(), ScanValidationSummary(), Stat(), boxToRect(), clampToContainer(), contentRect(), normaliseBox(), SCAN_MODES (+4 more)

### Community 7 - "test_scan_integrity.py"
Cohesion: 0.10
Nodes (7): save_farm_image(), compress_image(), convert_to_jpeg(), preprocess_image(), save_compressed_image(), should_tile(), split_into_tiles()

### Community 8 - "sqlalchemy"
Cohesion: 0.07
Nodes (17): upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+9 more)

### Community 9 - "AuthController"
Cohesion: 0.17
Nodes (18): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+10 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+28 more)

### Community 11 - "Surface.jsx"
Cohesion: 0.12
Nodes (20): EmptyState(), paddings, radii, Surface(), tones, AlertFeed(), timeAgo(), typeStyles (+12 more)

### Community 12 - "Register.jsx"
Cohesion: 0.11
Nodes (21): checkServerHealth(), forgotPassword(), resendVerification(), resetPassword(), verifyEmail(), verifyResetCode(), AuthAlert(), TONES (+13 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.13
Nodes (19): AbstractEmailService, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production(), fake_get() (+11 more)

### Community 14 - "FarmController"
Cohesion: 0.12
Nodes (12): FarmController, create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms(), update_farm(), CreateFarmSchema (+4 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (11): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+3 more)

### Community 16 - "app/index.js"
Cohesion: 0.08
Nodes (19): FeedbackAPI, ModalShell(), sizes, tones, AppModal(), sizeMap, variantConfig, ContactSupportContent() (+11 more)

### Community 17 - "test_scan_integrity.py"
Cohesion: 0.21
Nodes (12): healthy_observation(), photo(), test_capacity_rejects_parallel_request_and_releases_after_failure(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_out_of_order_response_stays_attached_to_correct_image() (+4 more)

### Community 18 - "react-icons"
Cohesion: 0.06
Nodes (13): SEVERITY_STYLES, AccuracyNotice(), ChickenCard(), Block(), HealthScreeningPanel(), REGION_LABEL(), STAGE_LABEL, STATUS_TONE (+5 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 21 - "test_password_policy_and_verification.py"
Cohesion: 0.10
Nodes (14): _as_utc(), _hash_token(), FakeDB, FakeQuery, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_expired_and_wrong_tokens_rejected(), test_strong_password_accepted() (+6 more)

### Community 22 - "load_knowledge"
Cohesion: 0.11
Nodes (19): Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom, validate_integrity() (+11 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.16
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.14
Nodes (9): _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), GeminiCountingError, _get_image_dimensions(), ImageQualityError, _sanitize_confidence() (+1 more)

### Community 28 - "health_observation.py"
Cohesion: 0.12
Nodes (13): get_orchestrator(), ai_status(), ChickenObservation, test_prompt_is_bounded_and_forbids_diagnosis_and_numbers(), boom(), build_prompt(), _gemini(), HealthObservationError (+5 more)

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.17
Nodes (9): MiniAvatar(), Avatar(), AvatarModal(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar(), resolveAvatarSrc() (+1 more)

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.16
Nodes (12): test_named_disease_requires_confirmed_visible_signs(), _apply_healthy_confidence_floor(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), DiseaseClassificationError, _hash_image(), _load_cache() (+4 more)

### Community 31 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 32 - "agents.py"
Cohesion: 0.10
Nodes (18): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+10 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.23
Nodes (16): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+8 more)

### Community 34 - "AiScan.jsx"
Cohesion: 0.14
Nodes (16): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), presentChicken(), useAiPrediction() (+8 more)

### Community 36 - "apiRequest"
Cohesion: 0.14
Nodes (22): apiRequest(), BASE_URL, formatErrorDetail(), getAuthToken(), setAuthToken(), AuthContext, AuthProvider(), MeasurementEditor() (+14 more)

### Community 38 - "env.py"
Cohesion: 0.17
Nodes (16): Base, run_migrations_offline(), AIPrediction, ImageType, DetectedChicken, Farm, ScanPhoto, ScanSession (+8 more)

### Community 39 - "test_health_engine.py"
Cohesion: 0.19
Nodes (21): screen_chicken(), summarize_screening(), good_item(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate() (+13 more)

### Community 40 - "activity_log_route.py"
Cohesion: 0.16
Nodes (10): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), ActivityLogResponseSchema (+2 more)

### Community 41 - "test_scan_cv.py"
Cohesion: 0.18
Nodes (21): guidance(), box(), _client(), _det(), _jpeg(), status(), test_box_extending_past_frame_is_partial(), test_cm_features_use_calibrated_scale() (+13 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.13
Nodes (22): ProviderError, make_orch(), _mistral(), _provider(), run(), test_chat_adapter_maps_http_errors_without_leaking_bodies(), test_chat_adapter_request_shape_and_usage(), test_discovery_failure_disables_mistral_for_now_and_the_scan_falls_back() (+14 more)

### Community 44 - "json"
Cohesion: 0.29
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "Orchestrator"
Cohesion: 0.16
Nodes (6): Settings, extract_json(), Orchestrator, ScanBudget, TaskResult, test_extract_json_handles_fences_and_prose()

### Community 49 - "main.py"
Cohesion: 0.14
Nodes (7): _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), unhandled_exception_handler(), UserResponseSchema, Config

### Community 50 - "UserService"
Cohesion: 0.15
Nodes (6): User, UserService, test_change_password_flow(), test_resend_cooldown(), hash_password(), verify_password()

### Community 51 - "Profile.jsx"
Cohesion: 0.14
Nodes (13): NotificationAPI, AppLayout(), Button(), buttonStyles(), sizes, variants, NotificationsMenu(), timeAgo() (+5 more)

### Community 53 - "main.jsx"
Cohesion: 0.17
Nodes (7): App(), BottomNav(), QuickScanModal(), navLinks, navLinksRight, ActiveFarmContext, ActiveFarmProvider()

### Community 54 - "FarmList.jsx"
Cohesion: 0.17
Nodes (13): useActiveFarm(), buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm() (+5 more)

### Community 55 - "os"
Cohesion: 0.12
Nodes (7): _is_production(), _send_verification_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 56 - "test_scan_validation_integration.py"
Cohesion: 0.24
Nodes (18): raw_obs(), _det(), photo(), _result(), _ruffled_observation(), test_a_crash_in_the_review_layer_never_breaks_the_scan(), test_detector_failure_is_503_and_never_bypassed(), boom() (+10 more)

### Community 57 - "oil_estimator.py"
Cohesion: 0.07
Nodes (41): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), design() (+33 more)

### Community 58 - "CameraCaptureModal.jsx"
Cohesion: 0.42
Nodes (7): validateScanImage(), CameraCaptureModal(), startCamera(), cameraErrorMessage(), frameToBlob(), sampleGray(), useLiveValidation()

### Community 59 - "health_engine.py"
Cohesion: 0.16
Nodes (9): ImageQuality, Observation, ObservationStatus, ScreeningStatus, Visibility, legacy_disease_label(), _report(), _unavailable() (+1 more)

### Community 60 - "ui/index.js"
Cohesion: 0.18
Nodes (9): LoadingScreen(), PoultryScanLoader(), HomeRedirect(), ProtectedRoute(), getScanSessionsByFarm(), formatDate(), formatScanType(), RecentScansTable() (+1 more)

### Community 61 - "detection_service.py"
Cohesion: 0.12
Nodes (11): get_reportable_symptoms(), validate_scan_image(), _validation_capacity(), detect(), DetectorUnavailable, _get_model(), DetectionService, normalise_mode() (+3 more)

### Community 63 - "AIPredictionService"
Cohesion: 0.17
Nodes (6): AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_unavailable_classification_is_unknown_not_healthy(), fail_gemini(), fail_router()

### Community 65 - "react"
Cohesion: 0.13
Nodes (10): SettingsMenu(), PasswordChecklist(), STRENGTH, links, ProfileAPI, ChangePasswordForm(), ToggleVisibility(), useProfile() (+2 more)

### Community 69 - "os"
Cohesion: 0.20
Nodes (3): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection()

### Community 70 - "orchestrator.py"
Cohesion: 0.10
Nodes (9): ProviderConfig, build_providers(), make(), ChatCompletionsProvider, GeminiTextProvider, _mime(), MistralProvider, Provider (+1 more)

### Community 71 - "ScanDetailModal.jsx"
Cohesion: 0.18
Nodes (12): FarmCard(), FarmInfoCard(), getPredictionsBySession(), ChickenPredictionCard(), DetailStat(), TONES, ManualScanLog(), ScanDetailModal() (+4 more)

### Community 75 - "FarmLocationSelect"
Cohesion: 0.32
Nodes (4): emptyPlaceholder(), FarmLocationSelect(), handleSearchKey(), handleSelect()

### Community 76 - "FastAPI"
Cohesion: 0.12
Nodes (8): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _resolve_ssl_ca_path(), get_current_user_id(), get_google_user_info(), create_access_token(), decode_token()

### Community 77 - "openrouter_vision.py"
Cohesion: 0.16
Nodes (10): test_partial_or_malformed_batch_is_rejected(), _cannot_assess_result(), classify_diseases_batch_openrouter(), _detect_mime_type(), _extract_json_array(), get_disease_insights_batch_openrouter(), _image_to_data_url(), observe_batch_openrouter() (+2 more)

### Community 78 - "decide_market_readiness"
Cohesion: 0.33
Nodes (3): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), decide_market_readiness()

### Community 79 - "ai_prediction_route.py"
Cohesion: 0.12
Nodes (12): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), BatchPredictionResponseSchema, ChickenPredictionSchema (+4 more)

### Community 83 - "ScanCard.jsx"
Cohesion: 0.17
Nodes (7): ConfirmDeleteModal(), HealthBreakdown(), MarketReadyBar(), ScanCard(), ScanRow(), StatusBadge(), formatDateTime()

### Community 88 - "ScanParams"
Cohesion: 0.16
Nodes (9): get_scan_params(), calibrate(), _get_detector(), _coerce(), load_params(), ScanParams, marker_image(), test_marker_scale_is_recovered() (+1 more)

### Community 89 - "RegisterUserSchema"
Cohesion: 0.21
Nodes (6): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email(), blocked(), test_update_email_change_checks_new_email()

### Community 90 - "pipeline.py"
Cohesion: 0.24
Nodes (6): extract_features(), analyze(), decode_image(), measure_quality(), test_blur_and_darkness_detected(), test_pipeline_runs_end_to_end_on_blank_image_without_inventing_chickens()

### Community 95 - "ai/config.py"
Cohesion: 0.36
Nodes (8): _csv(), _env(), _flag(), _int(), load_settings(), test_mistral_needs_only_a_key_and_can_be_switched_off(), test_only_free_openrouter_models_are_ever_used(), test_routes_can_be_overridden_and_unknown_providers_dropped()

### Community 96 - "predict_weight"
Cohesion: 0.33
Nodes (6): load_model(), predict_weight(), _unavailable(), estimate_weight(), test_model_requires_calibrated_features_and_range(), test_no_model_returns_none_not_zero()

### Community 98 - "Badge.jsx"
Cohesion: 0.31
Nodes (6): Badge(), sizes, tones, CONFIG, ScanStatusBadge(), CONFIG

### Community 99 - "validate_detections"
Cohesion: 0.48
Nodes (5): _area(), _clip(), _framing_status(), _inter(), validate_detections()

### Community 100 - "pick_models"
Cohesion: 0.33
Nodes (4): pick_models(), ordered(), test_pick_models_is_deterministic_cheap_first_and_skips_non_chat_and_archived(), test_vision_models_come_only_from_the_models_own_capability_flag()

## Knowledge Gaps
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react-icons` connect `react-icons` to `useAuth`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Surface.jsx`, `Register.jsx`, `app/index.js`, `Dashboard.jsx`, `avatarIcons.jsx`, `psgcApi.js`, `AiScan.jsx`, `Profile.jsx`, `main.jsx`, `FarmList.jsx`, `CameraCaptureModal.jsx`, `ui/index.js`, `react`, `ScanDetailModal.jsx`, `FarmLocationSelect`, `ScanCard.jsx`, `Badge.jsx`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.12162162162162163 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `useAuth`, `CameraCaptureModal.jsx`, `frontend/package.json`, `Surface.jsx`, `Register.jsx`, `app/index.js`, `react-icons`, `Dashboard.jsx`, `avatarIcons.jsx`, `psgcApi.js`, `AiScan.jsx`, `apiRequest`, `Profile.jsx`, `main.jsx`, `FarmList.jsx`, `CameraCaptureModal.jsx`, `ui/index.js`, `ScanDetailModal.jsx`, `FarmLocationSelect`, `ScanCard.jsx`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.13940256045519203 - nodes in this community are weakly interconnected._
- **Why does `screen_chicken()` connect `test_health_engine.py` to `agents.py`, `.predict`, `test_ai_agents.py`, `env.py`, `load_knowledge`, `health_engine.py`, `health_observation.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.08306010928961749 - nodes in this community are weakly interconnected._