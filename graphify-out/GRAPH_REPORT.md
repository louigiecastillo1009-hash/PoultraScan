# Graph Report - Poultry Scanner  (2026-11-28)

## Corpus Check
- 276 files · ~76,292 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 6, .css 2, .example 1)

## Summary
- 1446 nodes · 4119 edges · 67 communities (49 shown, 18 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 216 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f0897944`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- useAuth
- ScanSessionController
- ScanSummaryController
- JournalEntryController
- AiScan.jsx
- CreateNotificationSchema
- typing
- os
- sqlalchemy
- AuthController
- frontend/package.json
- Surface
- Register.jsx
- test_abstract_email_service.py
- activity_log_route.py
- chicken_image_route.py
- Button
- ForgotPassword.jsx
- react-icons
- project.yml
- apiRequest
- test_password_policy_and_verification.py
- ai_prediction_route.py
- AIPredictionService
- gemini_client.py
- gemini_image_counter.py
- AppRoutes
- avatarIcons.jsx
- gemini_disease_classifier.py
- UserController
- test_scan_integrity.py
- psgcApi.js
- auth_controller.py
- openrouter_vision.py
- ScanHistory.jsx
- ai_prediction_service.py
- Dashboard.jsx
- RecentScansTable.jsx
- ResultsView.jsx
- .oxlintrc.json
- detection_service.py
- json
- RegisterUserSchema
- vercel.json
- UserService
- Profile.jsx
- FarmLocationSelect
- src/components/index.js
- ScanDetailModal.jsx
- home/components/Footer.jsx
- user_service.py

## God Nodes (most connected - your core abstractions)
1. `react-icons` - 75 edges
2. `react` - 63 edges
3. `apiRequest()` - 46 edges
4. `AIPredictionService` - 39 edges
5. `UserService` - 37 edges
6. `Button()` - 36 edges
7. `react-router-dom` - 35 edges
8. `AuthController` - 32 edges
9. `Base` - 29 edges
10. `User` - 27 edges

## Surprising Connections (you probably didn't know these)
- `AIPredictionService` --uses--> `ScanStatus`  [INFERRED]
  backend/services/ai_prediction_service.py → backend/models/scan_session.py
- `ScanSessionService` --uses--> `ScanStatus`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `test_quota_retry_replaces_previous_rows()` --uses--> `ScanStatus`  [INFERRED]
  backend/tests/test_scan_integrity.py → backend/models/scan_session.py
- `ScanSessionService` --uses--> `ScanSession`  [INFERRED]
  backend/services/scan_session_service.py → backend/models/scan_session.py
- `FeedbackController` --uses--> `EmailService`  [INFERRED]
  backend/controllers/feedback_controller.py → backend/services/email_service.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/AccuracyNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/CameraCaptureModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenCard.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/TotalsFooter.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx`
- 5-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 5-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`
- 5-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/TopNav.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`

## Communities (67 total, 18 thin omitted)

### Community 0 - "useAuth"
Cohesion: 0.12
Nodes (21): useAuth(), CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+13 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.13
Nodes (13): ScanSessionController, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status(), CreateScanSessionSchema (+5 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.10
Nodes (20): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+12 more)

### Community 3 - "JournalEntryController"
Cohesion: 0.15
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 4 - "AiScan.jsx"
Cohesion: 0.15
Nodes (15): SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), useAiPrediction(), useDetection() (+7 more)

### Community 5 - "CreateNotificationSchema"
Cohesion: 0.13
Nodes (14): NotificationController, get_current_user_id(), Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user() (+6 more)

### Community 6 - "typing"
Cohesion: 0.08
Nodes (17): FarmController, downgrade(), upgrade(), create_farm(), delete_farm(), get_all_farms(), get_farm_by_id(), get_my_farms() (+9 more)

### Community 7 - "os"
Cohesion: 0.05
Nodes (12): DetectionController, _detect_ssl_mode(), _ensure_database_exists(), _resolve_ssl_ca_path(), ChickenWeightEstimator, save_farm_image(), compress_image(), convert_to_jpeg() (+4 more)

### Community 8 - "sqlalchemy"
Cohesion: 0.06
Nodes (19): Base, run_migrations_offline(), run_migrations_online(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+11 more)

### Community 9 - "AuthController"
Cohesion: 0.18
Nodes (20): AuthController, forgot_password(), get_current_user(), google_login(), login(), logout(), register(), resend_verification() (+12 more)

### Community 10 - "frontend/package.json"
Cohesion: 0.07
Nodes (35): dependencies, lucide-react@^1.23.0, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1, tailwindcss@^4.3.2 (+27 more)

### Community 11 - "Surface"
Cohesion: 0.12
Nodes (21): EmptyState(), paddings, radii, Surface(), tones, NoActiveFarmNotice(), AlertFeed(), timeAgo() (+13 more)

### Community 12 - "Register.jsx"
Cohesion: 0.16
Nodes (13): checkServerHealth(), resendVerification(), verifyEmail(), PasswordChecklist(), ResendVerification(), Login(), CheckEmailModal(), Register() (+5 more)

### Community 13 - "test_abstract_email_service.py"
Cohesion: 0.07
Nodes (25): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), FeedbackController, submit_feedback(), FeedbackSchema, AbstractEmailService, FakeResponse (+17 more)

### Community 14 - "activity_log_route.py"
Cohesion: 0.09
Nodes (16): ActivityLogController, _build_alembic_config(), ensure_migrated(), health_check(), lifespan(), unhandled_exception_handler(), ActivityLog, create_activity_log() (+8 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.15
Nodes (10): ChickenImageController, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema, CreateChickenImageSchema (+2 more)

### Community 16 - "Button"
Cohesion: 0.14
Nodes (29): Button(), ModalShell(), Notice(), PageHeader(), TextField(), AppModal(), sizeMap, variantConfig (+21 more)

### Community 17 - "ForgotPassword.jsx"
Cohesion: 0.22
Nodes (12): forgotPassword(), verifyResetCode(), AuthAlert(), TONES, AuthCard(), AuthField(), AuthLayout(), AuthStatusIcon() (+4 more)

### Community 18 - "react-icons"
Cohesion: 0.09
Nodes (11): QuickScanModal(), SettingsMenu(), navLinks, navLinksRight, SEVERITY_STYLES, CameraCaptureModal(), VIEWS, HIGHLIGHTS (+3 more)

### Community 19 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 20 - "apiRequest"
Cohesion: 0.16
Nodes (19): apiRequest(), BASE_URL, formatErrorDetail(), FeedbackAPI, NotificationAPI, AuthContext, AuthProvider(), getCurrentUser() (+11 more)

### Community 21 - "test_password_policy_and_verification.py"
Cohesion: 0.11
Nodes (13): _hash_token(), FakeDB, FakeQuery, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_expired_and_wrong_tokens_rejected(), test_strong_password_accepted(), test_too_long_password_rejected() (+5 more)

### Community 22 - "ai_prediction_route.py"
Cohesion: 0.16
Nodes (9): AIPredictionController, count_chickens(), BatchPredictionResponseSchema, ChickenPredictionSchema, ImageTypeSchema, MeasurementResponseSchema, MeasurementSchema, test_capacity_rejects_parallel_request_and_releases_after_failure() (+1 more)

### Community 24 - "AIPredictionService"
Cohesion: 0.12
Nodes (9): get_measurements(), get_predictions_by_session(), predict_disease(), save_measurements(), AIPredictionService, test_illness_is_only_flagged_at_80_percent_confidence(), test_market_target_is_generic(), test_provider_failure_is_distinct_from_photo_retake() (+1 more)

### Community 25 - "gemini_client.py"
Cohesion: 0.13
Nodes (11): test_no_fabricated_weight_or_oil_when_provider_cannot_estimate(), test_scan_estimates_keep_image_mapping_and_calculate_oil(), _build_prompt(), _compute_oil_ml(), _detect_mime_type(), GeminiInsightsError, get_disease_insights(), get_disease_insights_batch() (+3 more)

### Community 26 - "gemini_image_counter.py"
Cohesion: 0.16
Nodes (9): _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini(), _detect_mime_type(), GeminiCountingError, _get_image_dimensions(), ImageQualityError, _sanitize_confidence() (+1 more)

### Community 28 - "AppRoutes"
Cohesion: 0.27
Nodes (3): App(), ActiveFarmContext, ActiveFarmProvider()

### Community 29 - "avatarIcons.jsx"
Cohesion: 0.22
Nodes (8): MiniAvatar(), Avatar(), AVATAR_ICON_KEYS, AVATAR_ICONS, getIconKey(), isIconAvatar(), resolveAvatarSrc(), getInitials()

### Community 30 - "gemini_disease_classifier.py"
Cohesion: 0.23
Nodes (6): test_named_disease_requires_confirmed_visible_signs(), classify_disease_with_gemini(), _confirmed_visible_signs(), _hash_image(), _load_cache(), _save_cache()

### Community 31 - "UserController"
Cohesion: 0.15
Nodes (10): UserController, get_db(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), UpdateUserSchema (+2 more)

### Community 32 - "test_scan_integrity.py"
Cohesion: 0.17
Nodes (14): photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), test_quota_retry_replaces_previous_rows(), fail_gemini(), fail_router(), test_source_storage_preserves_detection_coordinates() (+6 more)

### Community 33 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 34 - "auth_controller.py"
Cohesion: 0.11
Nodes (7): _is_production(), _send_verification_email_task(), _send_welcome_email_task(), _welcome_email_task_for(), app_url(), EmailService, get_google_user_info()

### Community 35 - "openrouter_vision.py"
Cohesion: 0.12
Nodes (14): test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_diseases_batch_with_gemini(), _parse_framing(), _sanitize_confidence(), _sanitize_disease_name() (+6 more)

### Community 36 - "ScanHistory.jsx"
Cohesion: 0.17
Nodes (5): deleteScanSummary(), getScanHistory(), getScanSummaryBySession(), useScanHistory(), ScanHistory()

### Community 38 - "ai_prediction_service.py"
Cohesion: 0.24
Nodes (11): AIPrediction, DetectedChicken, Farm, ScanSession, ScanStatus, ScanType, test_summary_does_not_count_low_confidence_findings_as_disease(), test_user_correction_replaces_display_and_totals_but_keeps_ai_estimate() (+3 more)

### Community 39 - "Dashboard.jsx"
Cohesion: 0.23
Nodes (6): getDashboardStats(), useDashboardStats(), Dashboard(), formatOil(), getFirstName(), getGreeting()

### Community 40 - "RecentScansTable.jsx"
Cohesion: 0.22
Nodes (11): Badge(), sizes, tones, formatDate(), formatScanType(), RecentScansTable(), CONFIG, ScanStatusBadge() (+3 more)

### Community 42 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 43 - "detection_service.py"
Cohesion: 0.31
Nodes (3): ChickenImage, ScanPhoto, DetectionService

### Community 44 - "json"
Cohesion: 0.22
Nodes (5): get_disease_recommendation(), _hygiene_only(), _load_cache(), RecommendationError, _save_cache()

### Community 46 - "RegisterUserSchema"
Cohesion: 0.27
Nodes (4): RegisterUserSchema, FakeDB, test_register_allows_valid_email(), test_register_rejects_risky_email()

### Community 50 - "UserService"
Cohesion: 0.19
Nodes (3): User, UserService, test_resend_cooldown()

### Community 51 - "Profile.jsx"
Cohesion: 0.44
Nodes (3): ProfileAPI, InfoRow(), useProfile()

### Community 53 - "FarmLocationSelect"
Cohesion: 0.22
Nodes (6): sizes, emptyPlaceholder(), FarmLocationSelect(), handleSearchKey(), handleSelect(), react-dom

### Community 57 - "src/components/index.js"
Cohesion: 0.14
Nodes (9): LoadingScreen(), NotificationsMenu(), timeAgo(), PoultryScanLoader(), useNotifications(), HomeRedirect(), ProtectedRoute(), AccuracyNotice() (+1 more)

### Community 58 - "ScanDetailModal.jsx"
Cohesion: 0.14
Nodes (18): ChickenCard(), MeasurementEditor(), FarmCard(), FarmInfoCard(), getPredictionsBySession(), ChickenPredictionCard(), ConfirmDeleteModal(), DetailStat() (+10 more)

### Community 65 - "home/components/Footer.jsx"
Cohesion: 0.11
Nodes (21): AppLayout(), buttonStyles(), sizes, variants, tones, BottomNav(), ContactSupportContent(), FeedbackModal() (+13 more)

### Community 66 - "user_service.py"
Cohesion: 0.16
Nodes (5): _as_utc(), EmailNotVerifiedError, create_access_token(), hash_password(), verify_password()

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react-icons` connect `react-icons` to `useAuth`, `home/components/Footer.jsx`, `AiScan.jsx`, `ScanHistory.jsx`, `Dashboard.jsx`, `RecentScansTable.jsx`, `ResultsView.jsx`, `frontend/package.json`, `Surface`, `Register.jsx`, `Button`, `ForgotPassword.jsx`, `Profile.jsx`, `FarmLocationSelect`, `src/components/index.js`, `ScanDetailModal.jsx`, `avatarIcons.jsx`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `useAuth` be split into smaller, more focused modules?**
  _Cohesion score 0.12162162162162163 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react-icons` to `useAuth`, `home/components/Footer.jsx`, `psgcApi.js`, `AiScan.jsx`, `ScanHistory.jsx`, `Dashboard.jsx`, `ResultsView.jsx`, `frontend/package.json`, `Surface`, `Register.jsx`, `Button`, `ForgotPassword.jsx`, `Profile.jsx`, `apiRequest`, `FarmLocationSelect`, `src/components/index.js`, `ScanDetailModal.jsx`, `AppRoutes`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `User` connect `UserService` to `test_scan_integrity.py`, `user_service.py`, `ai_prediction_service.py`, `sqlalchemy`, `test_abstract_email_service.py`, `RegisterUserSchema`, `test_password_policy_and_verification.py`, `gemini_client.py`, `UserController`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.09643605870020965 - nodes in this community are weakly interconnected._
- **Should `CreateNotificationSchema` be split into smaller, more focused modules?**
  _Cohesion score 0.1273532668881506 - nodes in this community are weakly interconnected._