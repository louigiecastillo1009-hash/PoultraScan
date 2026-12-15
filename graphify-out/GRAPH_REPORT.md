# Graph Report - Poultry Scanner  (2026-12-15)

## Corpus Check
- 598 files · ~330,125 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 7, .onnx 3, .csv 2)

## Summary
- 5088 nodes · 14871 edges · 158 communities (143 shown, 15 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 645 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f4281ab2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- agents.py
- ScanSessionController
- ScanSummaryController
- pio_common.py
- decide_market_readiness
- test_segmentation.py
- routes.jsx
- test_resilience.py
- test_abstract_email_service.py
- AuthController
- Fake
- test_object_validation.py
- frontend/package.json
- yolo.js
- ScanDetailModal.jsx
- chicken_image_route.py
- UnionFind
- Button
- analyze
- activity_log_route.py
- useAuth
- pio_metrics.py
- health_engine.py
- test_dual_vision.py
- test_weight_selection.py
- args.yaml
- numpy
- project.yml
- test_enhanced_scan.py
- training_config.yaml
- typing
- validate
- csv
- collections
- cv2
- ScanParams
- useLiveValidation.js
- evaluate_gel_models.py
- gemini_client.py
- openrouter_vision.py
- test_measurement_status.py
- psgcApi.js
- datetime
- test_ai_orchestrator.py
- test_scale_reading.py
- pio_v2/training_config.yaml
- Surface
- photo_storage.py
- prepare-live-assets.mjs
- user_service.py
- UserService
- test_scan_cv.py
- UserController
- compare_models_v2.py
- regression_metrics
- json
- .oxlintrc.json
- AIPredictionService
- math
- test_framing_feedback.py
- vercel.json
- test_fat_oil_allometric.py
- evaluate_unseen_fat_oil.py
- useLocalDetection.js
- providers.py
- screen_chicken
- Farm.jsx
- detection_controller.py
- Provider
- dual_vision.py
- test_individual_assessment.py
- io
- CameraDetectionOverlay.jsx
- NeuronLedger
- test_provider_failure_kind.py
- ScanBudget
- verificationMachine.js
- test_pipeline_integration.py
- EnhancedScanFlow.jsx
- torch_reference_detector.py
- frameQuality.js
- journal_entry_route.py
- BottomNav.jsx
- cv2
- guards
- test_scan_integrity.py
- test_performance.py
- FastAPI
- test_recognition.py
- test_output_adapter.py
- test_geometry.py
- landmarks.py
- health_engine.py
- grid
- assess
- fit_weight_model.py
- estimate_fat_oil
- parse_response
- export
- post
- smoke
- FastAPI
- pilot
- test_single_mode_counting.py
- inits
- test_benchmark_coverage_script.py
- test_plain_language.py
- check_ai_providers.py
- apiRequest
- ask_objects
- model_registry.py
- ndarray
- plot_training_curves.py
- fat_oil_science.py
- research_dataset.py
- test_automatic_pipeline.py
- _scene
- ._require_verified
- assert_independent
- health_observation.py
- ref_node_assert
- local_screen
- reset_cache
- research_data.py
- ChickenObservation
- scene
- test_farm_scenes.py
- sqlalchemy
- AiScan.jsx
- test_fat_oil_engine.py
- test_verified_count.py
- test_group_limit_and_recovery.py
- EmailService
- CameraCaptureModal.jsx
- test_research_collection.py
- cv2
- test_scan_validation_integration.py
- fat_oil_engine.py
- test_research_scripts.py
- test_regression_workflow.py
- extract_roi
- distance_features.py
- classify
- react
- scale_reader.py
- fat_oil_training.py
- scanPresentation.js
- test_distance_robust.py

## God Nodes (most connected - your core abstractions)
1. `AIPredictionService` - 117 edges
2. `ScanParams` - 86 edges
3. `analyze()` - 79 edges
4. `react` - 75 edges
5. `react-icons` - 69 edges
6. `Fake` - 63 edges
7. `ScanSession` - 60 edges
8. `Base` - 58 edges
9. `screen_chicken()` - 52 edges
10. `apiRequest()` - 51 edges

## Surprising Connections (you probably didn't know these)
- `test_chicken_images_are_owner_scoped()` --uses--> `ChickenImage`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/chicken_image.py
- `test_research_sample_has_no_fat_or_oil_label_columns()` --uses--> `ResearchSample`  [INFERRED]
  backend/tests/test_fat_oil_engine.py → backend/models/research_sample.py
- `test_scan_summaries_are_owner_scoped()` --uses--> `ScanSummary`  [INFERRED]
  backend/tests/test_authorization.py → backend/models/scan_summary.py
- `test_every_status_has_a_label_and_codes_are_unchanged()` --uses--> `ScreeningStatus`  [INFERRED]
  backend/tests/test_plain_language.py → backend/schemas/analysis_schema.py
- `run()` --indirect_call--> `c()`  [INFERRED]
  backend/scripts/check_ai_providers.py → backend/scripts/benchmark_fat_oil_architectures.py

## Import Cycles
- 2-file cycle: `frontend/src/pages/home/components/HowItWorks.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HowItWorks.jsx`
- 2-file cycle: `frontend/src/pages/home/components/Hero.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/Hero.jsx`
- 2-file cycle: `frontend/src/pages/home/components/FeatureGrid.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/FeatureGrid.jsx`
- 2-file cycle: `frontend/src/pages/home/components/CtaBanner.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/CtaBanner.jsx`
- 2-file cycle: `frontend/src/pages/home/components/HeroVisual.jsx -> frontend/src/pages/home/components/index.js -> frontend/src/pages/home/components/HeroVisual.jsx`
- 2-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/BottomNav.jsx`
- 2-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/Footer.jsx`
- 3-file cycle: `frontend/src/pages/scan-history/components/ScanPhotoPreview.jsx -> frontend/src/pages/scan-history/components/ScanRow.jsx -> frontend/src/pages/scan-history/components/index.js -> frontend/src/pages/scan-history/components/ScanPhotoPreview.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ChickenTable.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/FarmRequiredModal.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/BottomNav.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/BottomNav.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanMethodSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/NoActiveFarmNotice.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanModeSelector.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/SingleChickenResult.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/EnhancedScanFlow.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ResearchApproval.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanningView.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/QuickScanModal.jsx -> frontend/src/pages/ai-scan/components/index.js -> frontend/src/pages/ai-scan/components/ScanValidationSummary.jsx -> frontend/src/components/index.js -> frontend/src/components/QuickScanModal.jsx`
- 4-file cycle: `frontend/src/components/Footer.jsx -> frontend/src/components/index.js -> frontend/src/components/app/index.js -> frontend/src/components/app/AppLayout.jsx -> frontend/src/components/Footer.jsx`

## Communities (158 total, 15 thin omitted)

### Community 0 - "agents.py"
Cohesion: 0.11
Nodes (20): additional_evidence(), ChickenReview, _chunks(), _context(), make_review_parser(), parse(), make_visual_parser(), _needs_reasoning() (+12 more)

### Community 1 - "ScanSessionController"
Cohesion: 0.12
Nodes (15): ScanSessionController, ScanStatus, create_scan_session(), delete_scan_session(), get_all_scan_sessions(), get_scan_session_by_id(), get_scan_sessions_by_farm(), update_scan_session_status() (+7 more)

### Community 2 - "ScanSummaryController"
Cohesion: 0.09
Nodes (22): ScanSummaryController, ScanSummary, create_scan_summary(), delete_scan_summary(), generate_scan_summary(), get_all_scan_summaries(), get_my_dashboard_stats(), get_my_scan_history() (+14 more)

### Community 3 - "pio_common.py"
Cohesion: 0.05
Nodes (45): box_iou_norm(), count_bucket(), count_distribution(), dhash(), group_key(), LabelReport, list_images(), near_duplicate_pairs() (+37 more)

### Community 4 - "decide_market_readiness"
Cohesion: 0.13
Nodes (14): test_market_readiness_outcomes(), test_ready_note_is_marked_preliminary_and_not_certification(), test_market_readiness_rule_is_unchanged_and_its_note_states_the_market_criterion_not_the_health_message(), test_market_target_is_generic(), test_a_flagged_health_issue_always_blocks_readiness(), test_an_ai_guess_under_target_is_still_simply_not_ready(), test_an_ai_visual_guess_over_target_needs_checking_not_ready(), test_measured_calibrated_or_unlabelled_weights_keep_the_existing_rule() (+6 more)

### Community 5 - "test_segmentation.py"
Cohesion: 0.08
Nodes (29): run_migrations_online(), attach_segmentation(), available(), available_sam(), _clean(), colour_signature(), enabled(), engine() (+21 more)

### Community 6 - "routes.jsx"
Cohesion: 0.10
Nodes (43): ContactSupportContent(), FeedbackModal(), Footer(), InfoModal(), LoadingScreen(), PrivacyPolicyContent(), TermsOfServiceContent(), useAuth() (+35 more)

### Community 7 - "test_resilience.py"
Cohesion: 0.11
Nodes (19): CircuitBreaker, classify(), _env_float(), Failure, Clock, Http, test_a_429_that_names_a_daily_cap_is_daily_quota_exhaustion(), test_a_429_with_a_per_minute_message_is_a_temporary_rate_limit_with_its_retry_delay() (+11 more)

### Community 8 - "test_abstract_email_service.py"
Cohesion: 0.11
Nodes (24): AbstractEmailService, FakeDB, FakeResponse, test_check_disabled_in_development_without_api_call(), fake_get(), test_check_disabled_when_app_env_is_development(), fake_get(), test_check_skipped_when_api_key_missing_in_production() (+16 more)

### Community 9 - "AuthController"
Cohesion: 0.10
Nodes (26): AuthController, _session_response(), _set_session_cookie(), _welcome_email_task_for(), forgot_password(), get_current_user(), google_login(), login() (+18 more)

### Community 10 - "Fake"
Cohesion: 0.17
Nodes (37): Fake, verdicts(), script(), item(), review(), sup(), test_agents_can_be_switched_off_entirely(), test_agreement_never_confirms_or_upgrades_anything() (+29 more)

### Community 11 - "test_object_validation.py"
Cohesion: 0.18
Nodes (20): box(), reply(), run(), test_a_contested_rejection_that_the_second_look_disputes_becomes_uncertain(), test_a_recovered_box_that_is_not_a_chicken_is_rejected_not_counted(), test_a_verified_chicken_keeps_its_identity_when_it_cannot_be_measured(), test_duplicate_boxes_become_one_chicken_and_overlapping_neighbours_stay_two(), test_equipment_only_photo_is_not_a_chicken_scan() (+12 more)

### Community 12 - "frontend/package.json"
Cohesion: 0.06
Nodes (40): dependencies, lucide-react@^1.23.0, onnxruntime-web@^1.31.1, react@^19.2.7, react-dom@^19.2.7, react-icons@^5.7.0, @react-oauth/google@^0.13.5, react-router-dom@^7.18.1 (+32 more)

### Community 13 - "yolo.js"
Cohesion: 0.42
Nodes (6): detect(), decodeOutput(), filterFalseBoxes(), nms(), overlapShare(), rgbaToTensor()

### Community 14 - "ScanDetailModal.jsx"
Cohesion: 0.06
Nodes (34): Badge(), sizes, tones, createScanSession(), deleteScanSession(), getScanSessionById(), getScanSessionsByFarm(), formatDate() (+26 more)

### Community 15 - "chicken_image_route.py"
Cohesion: 0.13
Nodes (13): ChickenImageController, ChickenImage, create_chicken_image(), delete_chicken_image(), get_all_chicken_images(), get_chicken_image_by_id(), get_images_by_detected_chicken(), ChickenImageResponseSchema (+5 more)

### Community 16 - "UnionFind"
Cohesion: 0.24
Nodes (4): hamming(), forbidden_overlap(), near_duplicate_components(), UnionFind

### Community 17 - "Button"
Cohesion: 0.10
Nodes (27): Button(), EmptyState(), ModalShell(), TextField(), AppModal(), sizeMap, FarmRequiredModal(), NoActiveFarmNotice() (+19 more)

### Community 18 - "analyze"
Cohesion: 0.03
Nodes (61): get_scan_params(), validate_scan_image(), _validation_capacity(), _coerce(), load_params(), _area(), overlap(), DetectorUnavailable (+53 more)

### Community 19 - "activity_log_route.py"
Cohesion: 0.16
Nodes (11): ActivityLogController, ActivityLog, create_activity_log(), delete_activity_log(), get_activity_log_by_id(), get_activity_logs_by_user(), get_all_activity_logs(), _own_log() (+3 more)

### Community 20 - "useAuth"
Cohesion: 0.10
Nodes (24): sizes, CtaBanner(), FeatureCard(), FeatureGrid(), features, checks, Hero(), HeroVisual() (+16 more)

### Community 21 - "pio_metrics.py"
Cohesion: 0.13
Nodes (16): average_precision(), counting_by_actual(), counting_metrics(), detection_metrics(), iou_matrix(), match(), over_limit_detection(), box() (+8 more)

### Community 22 - "health_engine.py"
Cohesion: 0.10
Nodes (20): get_reportable_symptoms(), Condition, KnowledgeBase, load_knowledge(), _read(), Reference, Rules, Symptom (+12 more)

### Community 23 - "test_dual_vision.py"
Cohesion: 0.11
Nodes (25): _csv(), _env(), _flag(), _int(), load_settings(), Settings, compare(), test_cloudflare_config_needs_both_credentials_and_can_be_switched_off() (+17 more)

### Community 24 - "test_weight_selection.py"
Cohesion: 0.12
Nodes (29): mark_scale_applied(), verified_scale(), test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient(), test_oil_survives_when_health_is_unavailable(), test_reference_cases_keep_full_precision_through_the_api_and_truncate_only_for_display(), test_truncation_does_not_leak_into_the_authoritative_weight_or_market_readiness(), test_confirmed_scale_weight_wins_and_the_original_estimate_is_preserved(), chicken() (+21 more)

### Community 25 - "args.yaml"
Cohesion: 0.02
Nodes (111): agnostic_nms, amp, angle, augment, auto_augment, batch, bgr, box (+103 more)

### Community 26 - "numpy"
Cohesion: 0.04
Nodes (69): stability(), contour_mask(), classify(), complete(), consistency(), cross_dataset(), distance_set(), fat_oil_propagation() (+61 more)

### Community 27 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 28 - "test_enhanced_scan.py"
Cohesion: 0.17
Nodes (11): aggregate(), colour_distance(), consistency(), merge_observation(), _reliable(), seg(), test_a_view_without_a_reliable_outline_does_not_discard_the_other(), test_centimetres_use_each_photos_own_scale_never_the_other_photos() (+3 more)

### Community 29 - "training_config.yaml"
Cohesion: 0.05
Nodes (42): amp, base_weights, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic (+34 more)

### Community 30 - "typing"
Cohesion: 0.03
Nodes (34): FarmController, upgrade(), downgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade() (+26 more)

### Community 31 - "validate"
Cohesion: 0.13
Nodes (16): assign_ids(), batch_prompt(), CandidateDecision, CandidateVerdict, crop_prompt(), _decision_from(), depiction_prompt(), _depiction_recheck() (+8 more)

### Community 32 - "csv"
Cohesion: 0.03
Nodes (76): _resolve_ssl_ca_path(), _flag(), main(), measure(), photos_of(), convert(), list_archive(), main() (+68 more)

### Community 33 - "collections"
Cohesion: 0.08
Nodes (25): audit(), dhash(), hamming(), main(), read_labels(), audit_split(), cross_split_leakage(), main() (+17 more)

### Community 34 - "cv2"
Cohesion: 0.10
Nodes (20): inside_fraction(), main(), iou(), main(), main(), run(), count_inside(), groups() (+12 more)

### Community 35 - "ScanParams"
Cohesion: 0.03
Nodes (78): _maybe_warm_detector(), warm(), _allowed_ids(), calibrate(), _failure(), _get_detector(), ScanParams, candidate_path() (+70 more)

### Community 36 - "useLiveValidation.js"
Cohesion: 0.24
Nodes (13): frameToBlob(), sampleGray(), useLiveValidation(), blend(), CONFIRM_HITS, createState(), deriveGuidance(), iou() (+5 more)

### Community 37 - "evaluate_gel_models.py"
Cohesion: 0.15
Nodes (17): bucket_of(), dhash256(), draw(), DSU, failure_categories(), main(), make_params(), read_manifest() (+9 more)

### Community 38 - "gemini_client.py"
Cohesion: 0.07
Nodes (22): ai_weight_enabled(), last_problems(), load_model(), test_oil_artifact_guard(), test_out_of_order_response_stays_attached_to_correct_image(), test_partial_or_malformed_batch_is_rejected(), fail_router(), test_no_fabricated_weight_or_oil_when_provider_cannot_estimate() (+14 more)

### Community 39 - "openrouter_vision.py"
Cohesion: 0.11
Nodes (16): test_named_disease_requires_confirmed_visible_signs(), fail_gemini(), _apply_healthy_confidence_floor(), _cannot_assess_result(), classify_disease_with_gemini(), classify_diseases_batch_with_gemini(), _confirmed_visible_signs(), DiseaseClassificationError (+8 more)

### Community 40 - "test_measurement_status.py"
Cohesion: 0.09
Nodes (31): oil_status(), _reason(), weight_status(), raw_obs(), test_garbage_scene_values_are_normalised_not_trusted(), test_old_observation_without_scene_fields_still_works(), one(), test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size() (+23 more)

### Community 41 - "psgcApi.js"
Cohesion: 0.27
Nodes (14): cache, fetchBarangays(), fetchProvinceCitiesMunicipalities(), fetchProvinces(), fetchPsgc(), fetchRegionCitiesMunicipalities(), fetchRegions(), inFlight (+6 more)

### Community 42 - "datetime"
Cohesion: 0.17
Nodes (13): NotificationController, Notification, create_notification(), delete_notification(), get_all_notifications(), get_notification_by_id(), get_notifications_by_user(), mark_notification_as_read() (+5 more)

### Community 43 - "test_ai_orchestrator.py"
Cohesion: 0.12
Nodes (37): classify_cloudflare_error(), make_orch(), cf(), cf_error(), envelope(), _provider(), run(), test_a_200_response_with_success_false_is_an_error_not_a_result() (+29 more)

### Community 44 - "test_scale_reading.py"
Cohesion: 0.16
Nodes (25): interpret_scale_display(), analog(), _attach(), Chick, raw(), test_a_clearly_read_analog_needle_is_only_an_approximate_suggestion(), test_a_flock_photo_is_read_once_and_no_chicken_is_assigned_the_weight(), test_a_price_read_as_the_weight_is_rejected_not_used() (+17 more)

### Community 45 - "pio_v2/training_config.yaml"
Cohesion: 0.05
Nodes (38): amp, batch, close_mosaic, copy_paste, cos_lr, degrees, deterministic, epochs (+30 more)

### Community 46 - "Surface"
Cohesion: 0.11
Nodes (24): buttonStyles(), sizes, variants, tones, PageHeader(), SectionHeading(), paddings, radii (+16 more)

### Community 47 - "photo_storage.py"
Cohesion: 0.14
Nodes (17): main(), test_durable_storage_is_off_without_credentials(), _cloudinary(), derived_jpeg(), dimensions(), _download(), durable_enabled(), exists_locally() (+9 more)

### Community 48 - "prepare-live-assets.mjs"
Cohesion: 0.22
Nodes (4): modelOut, ortDist, ortOut, root

### Community 49 - "user_service.py"
Cohesion: 0.08
Nodes (15): _as_utc(), EmailNotVerifiedError, EmailVerificationError, _hash_token(), _Commitless, test_common_and_personal_passwords_rejected(), test_enforce_raises_422(), test_strong_password_accepted() (+7 more)

### Community 50 - "UserService"
Cohesion: 0.08
Nodes (14): _send_welcome_email_task(), User, UserService, env(), make_user(), test_a_new_link_replaces_the_old_one(), test_invalid_and_expired_links_are_rejected_with_distinct_codes(), test_session_failure_keeps_the_account_verified() (+6 more)

### Community 51 - "test_scan_cv.py"
Cohesion: 0.07
Nodes (41): tile_grid(), extract_features(), _area(), _clip(), display_box(), _framing_status(), _inter(), validate_detections() (+33 more)

### Community 52 - "UserController"
Cohesion: 0.21
Nodes (9): UserController, change_password(), delete_user(), get_all_users(), get_user(), update_user(), upload_avatar(), ChangePasswordSchema (+1 more)

### Community 53 - "compare_models_v2.py"
Cohesion: 0.10
Nodes (20): activate(), apply_selection_rule(), cmp_not_worse(), count_table(), _get(), rec(), rule(), slice_with() (+12 more)

### Community 54 - "regression_metrics"
Cohesion: 0.15
Nodes (12): _metrics(), main(), compare_methods(), evaluate(), _float(), method_group(), weight_errors(), _pairs() (+4 more)

### Community 55 - "json"
Cohesion: 0.03
Nodes (67): audit(), main(), probe_image(), probe_video(), sha256(), summarize_json(), summarize_notebook(), main() (+59 more)

### Community 56 - ".oxlintrc.json"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 57 - "AIPredictionService"
Cohesion: 0.09
Nodes (6): AIPredictionService, public_record(), test_illness_is_only_flagged_at_80_percent_confidence(), test_provider_failure_is_distinct_from_photo_retake(), test_prompt_notes_include_depth_as_relative_only(), test_unavailable_classification_is_unknown_not_healthy()

### Community 58 - "math"
Cohesion: 0.09
Nodes (27): main(), _market_accuracy(), _mean(), fit(), grouped_cv(), load(), main(), classification_metrics() (+19 more)

### Community 59 - "test_framing_feedback.py"
Cohesion: 0.17
Nodes (20): guidance(), block(), _upload_text(), box(), guide(), one(), test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders(), test_cut_off_bird_is_explained_before_closer_or_farther() (+12 more)

### Community 61 - "test_fat_oil_allometric.py"
Cohesion: 0.11
Nodes (26): est(), pw(), test_a_weight_that_truncates_to_zero_is_unavailable_not_extrapolated(), test_allometric_fit_rejects_non_positive_non_finite_or_too_few_inputs(), test_beyond_experimental_range_is_unavailable_with_a_specific_reason(), test_boundary_selection_reports_raw_and_processed_range_status_separately(), test_density_and_formulas_live_in_one_module(), test_disabled_flag_never_falls_back_to_the_linear_model_for_out_of_range_weights() (+18 more)

### Community 63 - "evaluate_unseen_fat_oil.py"
Cohesion: 0.23
Nodes (16): evaluate(), EvaluationRefused, load_measurements(), load_predictions(), main(), training_ids(), _when(), meas() (+8 more)

### Community 64 - "useLocalDetection.js"
Cohesion: 0.10
Nodes (35): box(), boxProblems(), evaluate(), median(), result(), sizeBandFor(), cfg, ev() (+27 more)

### Community 65 - "providers.py"
Cohesion: 0.06
Nodes (19): extract_json(), TaskResult, build_providers(), make(), ChatCompletionsProvider, CloudflareProvider, _daily_quota(), _data_url() (+11 more)

### Community 66 - "screen_chicken"
Cohesion: 0.26
Nodes (17): screen_chicken(), obs(), status(), test_clean_chicken_with_enough_regions_has_no_visible_abnormalities(), test_contradictions_are_downgraded_not_trusted(), test_farmer_reported_signs_are_separate_and_can_escalate(), test_hidden_regions_are_never_classified_healthy(), test_invalid_or_missing_model_output_is_rescan_never_healthy() (+9 more)

### Community 67 - "Farm.jsx"
Cohesion: 0.18
Nodes (11): buildFarmFormData(), createFarm(), deleteFarm(), getFarmById(), getMyFarms(), updateFarm(), useSaveFarm(), useFarm() (+3 more)

### Community 68 - "detection_controller.py"
Cohesion: 0.11
Nodes (5): DetectionController, save_farm_image(), GeminiCountingError, compress_image(), convert_to_jpeg()

### Community 69 - "Provider"
Cohesion: 0.22
Nodes (7): ProviderConfig, _fake_world(), det(), fake_analyze(), fake_gemini(), __init__(), make_obs()

### Community 70 - "dual_vision.py"
Cohesion: 0.26
Nodes (6): enabled(), parse_evidence(), primary_from_observation(), run_secondary(), scale_kg(), VisionEvidence

### Community 71 - "test_individual_assessment.py"
Cohesion: 0.10
Nodes (26): legacy_disease_label(), assess_verified_chicken(), ChickenContext, _eligible_for_weight(), finalize_isolated(), IndependentAssessment, retry_missing_observations(), chick() (+18 more)

### Community 72 - "io"
Cohesion: 0.06
Nodes (20): test_gemini_filter_drops_low_confidence_nested_and_odd_boxes(), _ask_models(), _log_failure(), _shrink(), verify_chicken(), _build_model_chain(), _convert_box_2d_to_pixel_box(), count_chickens_with_gemini() (+12 more)

### Community 73 - "CameraDetectionOverlay.jsx"
Cohesion: 0.13
Nodes (24): ResearchAPI, Notice(), AccuracyNotice(), CameraDetectionOverlay(), ResearchApproval(), scaleText(), statusOf(), ResultsView() (+16 more)

### Community 74 - "NeuronLedger"
Cohesion: 0.22
Nodes (5): NeuronLedger, Clock, test_estimates_use_published_rates_where_known_and_never_invent_rates(), test_ledger_persists_within_a_day_and_counts_unestimated_requests_honestly(), test_ledger_stops_before_the_budget_with_a_safety_margin_and_resets_at_midnight_utc()

### Community 75 - "test_provider_failure_kind.py"
Cohesion: 0.11
Nodes (13): failure_kind(), build(), log(), ConnectError, Err, ReadTimeout, test_a_failed_check_logs_the_reason_and_the_env_var_but_never_the_key(), generate_content() (+5 more)

### Community 76 - "ScanBudget"
Cohesion: 0.15
Nodes (6): Orchestrator, ScanBudget, default_live_estimator(), run(), _validate(), test_request_budget_is_exact_under_concurrent_reservation()

### Community 77 - "verificationMachine.js"
Cohesion: 0.19
Nodes (17): useVerificationView(), classify(), GLYPH, HOLD, initialView(), LEAVE_READY_AFTER, PHASE, present() (+9 more)

### Community 78 - "test_pipeline_integration.py"
Cohesion: 0.08
Nodes (33): enrich_detections(), ChickenObservation, validation_reason_code(), assess(), depth_note(), hints(), _quality_reason(), run_dual_vision() (+25 more)

### Community 79 - "EnhancedScanFlow.jsx"
Cohesion: 0.27
Nodes (13): validateScanImage(), EnhancedScanFlow(), PhotoSlot(), canStart(), confirmSame(), currentStep(), enhancedAllowed(), initialState() (+5 more)

### Community 80 - "torch_reference_detector.py"
Cohesion: 0.16
Nodes (7): runtime(), detect(), DetectorUnavailable, _get_model(), memory_limit_mb(), rss_mb(), snapshot()

### Community 81 - "frameQuality.js"
Cohesion: 0.33
Nodes (7): captureBestFrame(), exposureStats(), laplacianVariance(), measureFrame(), motionBetween(), pickBestFrame(), toGray()

### Community 82 - "journal_entry_route.py"
Cohesion: 0.17
Nodes (13): JournalEntryController, JournalEntry, create_journal_entry(), delete_journal_entry(), get_journal_entries_by_farm(), get_journal_entry_by_id(), get_my_journal_entries(), update_journal_entry() (+5 more)

### Community 83 - "BottomNav.jsx"
Cohesion: 0.13
Nodes (15): App(), AppLayout(), readCollapsed(), BottomNav(), ProfileMenu(), QuickScanModal(), BrandMark(), Sidebar() (+7 more)

### Community 84 - "cv2"
Cohesion: 0.20
Nodes (13): blank_display(), crop_display(), display_region(), find_lcd_fields(), panel(), test_a_lone_green_blob_is_not_enough_evidence(), test_analog_dial_and_plain_scenes_give_no_digital_region(), test_blank_display_removes_the_digits_for_prediction_inputs() (+5 more)

### Community 85 - "guards"
Cohesion: 0.10
Nodes (20): approval_for_authorized_activation, data_never_used_for_selection, data_used_for_selection, development_targets_not_guaranteed, guards, median_cpu_latency_max_ratio_vs_existing, negative_image_false_positive_rate_max_pct_points_above_existing, onnx_file_size_max_mb (+12 more)

### Community 86 - "test_scan_integrity.py"
Cohesion: 0.18
Nodes (11): mask_summary(), healthy_observation(), photo(), test_crop_cap_preserves_aspect_ratio(), test_invalid_box_never_substitutes_whole_flock(), test_multi_angle_persistence_history_and_duplicate_submission(), observe(), test_quota_retry_replaces_previous_rows() (+3 more)

### Community 87 - "test_performance.py"
Cohesion: 0.15
Nodes (5): map_bounded(), test_errors_propagate_like_a_plain_loop(), test_limit_one_runs_inline_without_threads(), test_map_bounded_preserves_order_and_never_exceeds_the_limit(), test_observation_chunks_are_concurrent_ordered_and_one_failed_chunk_keeps_the_rest()

### Community 88 - "FastAPI"
Cohesion: 0.07
Nodes (17): _detect_ssl_mode(), _ensure_database_exists(), get_db(), _build_alembic_config(), ensure_migrated(), lifespan(), _log_model_status(), PublicStaticFiles (+9 more)

### Community 89 - "test_recognition.py"
Cohesion: 0.05
Nodes (42): available(), best_crop_score(), chicken_score(), _get_session(), _tensor(), _crop_score(), recognise(), Evidence (+34 more)

### Community 90 - "test_output_adapter.py"
Cohesion: 0.17
Nodes (10): canonical_rows(), describe(), UnsupportedOutput, rows(), test_channels_first_is_the_legacy_layout(), test_channels_last_is_transposed_to_the_same_rows(), test_end_to_end_corner_boxes_become_centre_boxes(), test_multi_class_head_uses_the_requested_class_column() (+2 more)

### Community 92 - "test_geometry.py"
Cohesion: 0.23
Nodes (11): ellipsoid_volume_cm3(), fuse_views(), _round(), view_features(), _valid_box(), seg(), test_centimetres_only_with_calibration(), test_ellipsoid_formula_and_invalid_inputs() (+3 more)

### Community 95 - "landmarks.py"
Cohesion: 0.20
Nodes (9): detect(), enabled(), model_status(), needs(), validate_landmarks(), test_disabled_by_default(), test_landmarks_outside_image_are_invisible_and_block_dependent_measurements(), test_model_needs_chicken_specific_documented_sidecar() (+1 more)

### Community 96 - "health_engine.py"
Cohesion: 0.16
Nodes (10): ImageQuality, Observation, ObservationStatus, ScreeningStatus, Visibility, _region_findings(), _report(), _unavailable() (+2 more)

### Community 97 - "grid"
Cohesion: 0.15
Nodes (15): grid(), _install(), _scene_reply(), test_a_box_reason_hint_alone_keeps_the_first_verdict_when_the_second_look_cannot_tell(), test_a_confident_local_classifier_verifies_without_any_api_call(), test_a_depiction_flag_on_a_non_animal_object_does_not_trigger_the_picture_check(), test_a_real_chicken_next_to_a_poster_survives_the_physical_presence_check(), test_a_scene_the_model_calls_a_picture_rechecks_even_locally_accepted_candidates() (+7 more)

### Community 98 - "assess"
Cohesion: 0.15
Nodes (9): assess(), _result(), signals_from(), test_angle_advice_only_when_the_angle_is_known(), test_missing_optional_inputs_never_invalidate_an_eligible_scan(), test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance(), test_tier_good_limited_insufficient(), test_verified_scale_is_good_even_if_the_framing_is_poor() (+1 more)

### Community 99 - "fit_weight_model.py"
Cohesion: 0.25
Nodes (10): design(), distance_consistency(), fit(), grouped_cv(), load(), load_with_report(), main(), metrics() (+2 more)

### Community 100 - "estimate_fat_oil"
Cohesion: 0.19
Nodes (10): estimate_fat_oil(), load_models(), _read(), test_boundary_jumps_between_the_two_forms_are_bounded_and_documented(), test_error_propagation_uses_the_power_law_derivative(), test_inconsistent_models_are_withheld_not_clamped(), test_linear_model_still_gives_the_negative_value_and_it_is_never_returned(), test_missing_allometric_artifact_only_disables_extrapolation() (+2 more)

### Community 101 - "parse_response"
Cohesion: 0.15
Nodes (17): parse_response(), ParsedVerification, _trusted(), test_a_chicken_verdict_whose_own_reason_names_a_depiction_is_rejected(), test_a_self_contradicting_chicken_verdict_is_uncertain_not_verified(), test_code_fences_and_extra_keys_are_tolerated_but_validated(), test_conflicting_duplicate_answers_are_uncertain_not_last_wins(), test_final_photos_always_pass_the_object_verifier() (+9 more)

### Community 102 - "export"
Cohesion: 0.29
Nodes (7): export, dynamic, format, half, nms, opset, simplify

### Community 103 - "post"
Cohesion: 0.25
Nodes (10): client(), jpeg(), post(), test_absurd_dimensions_are_refused_before_decoding(), test_concurrent_validation_is_bounded_and_extra_requests_get_a_fast_429(), test_detector_failure_is_503_never_a_silent_pass(), test_gate_is_released_after_a_failure(), test_invalid_inputs_get_structured_400s_not_500s() (+2 more)

### Community 104 - "smoke"
Cohesion: 0.29
Nodes (7): smoke, batch, epochs, fraction, freeze_epochs, imgsz, workers

### Community 105 - "FastAPI"
Cohesion: 0.10
Nodes (15): AIPredictionController, get_measurements(), get_predictions_by_session(), _parse_reported(), predict_disease(), save_measurements(), count_chickens(), BatchPredictionResponseSchema (+7 more)

### Community 106 - "pilot"
Cohesion: 0.40
Nodes (5): pilot, close_mosaic, epochs, freeze_epochs, patience

### Community 107 - "test_single_mode_counting.py"
Cohesion: 0.42
Nodes (8): box(), jpeg(), run(), test_a_weak_fragment_beside_one_confident_chicken_is_not_a_second_chicken(), test_multiple_scan_keeps_every_detection(), test_no_chicken_is_reported_as_no_chicken(), test_only_weak_detections_are_reported_as_low_confidence_not_hidden(), test_two_confident_chickens_still_block_a_single_scan()

### Community 108 - "inits"
Cohesion: 0.50
Nodes (4): inits, A_existing, B_pio_v1, C_coco

### Community 109 - "test_benchmark_coverage_script.py"
Cohesion: 0.21
Nodes (6): Http, _rec(), test_a_torn_last_line_is_ignored_on_resume(), test_disrupted_photos_are_excluded_from_coverage_and_reported_separately(), test_provider_exhaustion_detection_requires_every_provider_to_be_out(), test_rate_limit_alone_does_not_count_as_exhausted()

### Community 111 - "test_plain_language.py"
Cohesion: 0.22
Nodes (5): summarize_screening(), all_texts(), test_every_status_has_a_label_and_codes_are_unchanged(), test_health_summary_uses_plain_summary_and_stays_short(), test_no_directional_labels_or_technical_terms_in_user_text()

### Community 112 - "check_ai_providers.py"
Cohesion: 0.09
Nodes (20): RoboflowAPIError, RoboflowTimeoutError, run_chicken_detection(), call(), classify(), error_message(), evaluate_vision(), fmt() (+12 more)

### Community 113 - "apiRequest"
Cohesion: 0.09
Nodes (31): apiBlob(), apiRequest(), BASE_URL, failure(), formatErrorDetail(), FRIENDLY, getAuthToken(), send() (+23 more)

### Community 114 - "ask_objects"
Cohesion: 0.22
Nodes (4): SingleFlight, test_identical_concurrent_questions_are_asked_once(), ask_objects(), ask()

### Community 115 - "model_registry.py"
Cohesion: 0.47
Nodes (7): approve(), listing(), main(), _paths(), _read(), rollback(), test_candidate_approval_archives_the_previous_model_and_rollback_restores_it()

### Community 116 - "ndarray"
Cohesion: 0.32
Nodes (5): annotate(), context_crop(), _jpeg(), load_gt(), test_annotated_image_marks_judged_and_context_boxes()

### Community 119 - "research_dataset.py"
Cohesion: 0.07
Nodes (32): dual_vision_report(), digits_match(), main(), default_raw(), main(), decode(), discover(), label_kg() (+24 more)

### Community 120 - "test_automatic_pipeline.py"
Cohesion: 0.27
Nodes (7): jpeg(), test_a_configured_weight_model_runs_automatically_on_a_calibrated_scan(), test_an_unsupported_candidate_cannot_be_approved(), test_without_a_marker_no_physical_size_is_invented(), test_without_a_model_the_scan_still_works_and_says_why(), marker_image(), env()

### Community 121 - "_scene"
Cohesion: 0.33
Nodes (5): _scene(), test_branches_are_separate_and_original_is_untouched(), test_invalid_crops_raise_instead_of_returning_the_whole_photo(), test_roi_rejects_misaligned_mask_and_anchor_is_explicit(), test_roi_without_mask_is_plain_crop_and_says_so()

### Community 130 - "health_observation.py"
Cohesion: 0.09
Nodes (22): get_orchestrator(), CircuitOpen, guarded(), observe_once(), secondary_read(), test_observer_outage_is_reported_unavailable_never_as_an_estimate(), good_item(), test_one_invalid_item_only_affects_that_chicken() (+14 more)

### Community 133 - "ref_node_assert"
Cohesion: 0.15
Nodes (8): cropFraction(), defaultFill(), MAX_DEFAULT_CROP, HEALTH, createImageCache(), setup(), acquireScrollLock(), scrollLockCount()

### Community 135 - "local_screen"
Cohesion: 0.50
Nodes (3): local_screen(), test_malformed_and_duplicate_boxes_are_dropped_but_overlapping_chickens_are_kept(), test_two_heavily_overlapping_real_chickens_are_not_merged()

### Community 140 - "reset_cache"
Cohesion: 0.50
Nodes (3): reset_cache(), data(), _env()

### Community 141 - "research_data.py"
Cohesion: 0.07
Nodes (27): health_check(), ai_status(), export_measurements(), import_measurements(), research_sample_history(), research_sample_stats(), research_samples_by_chickens(), scan_research_samples() (+19 more)

### Community 142 - "ChickenObservation"
Cohesion: 0.15
Nodes (6): ScaleReading, SceneContext, _capacity_value(), _interpret_analog_dial(), _number(), scene_report()

### Community 143 - "scene"
Cohesion: 0.25
Nodes (6): db(), local_scores(), scene(), install(), test_live_frames_are_untouched_boxes_stay_provisional(), test_validation_can_be_switched_off_for_rollback()

### Community 163 - "test_farm_scenes.py"
Cohesion: 0.15
Nodes (21): interpret_scale_reading(), _box(), read(), scene_obs(), test_a_legible_scale_is_only_a_suggestion_that_needs_confirmation(), test_a_reading_without_a_declared_digital_display_is_not_suggested(), test_a_sign_in_a_visible_region_is_kept_while_other_regions_stay_unassessed(), test_a_wide_low_sitting_box_is_accepted_like_any_other_shape() (+13 more)

### Community 165 - "sqlalchemy"
Cohesion: 0.05
Nodes (51): Base, run_migrations_offline(), downgrade(), upgrade(), downgrade(), upgrade(), downgrade(), upgrade() (+43 more)

### Community 170 - "AiScan.jsx"
Cohesion: 0.14
Nodes (21): Segmented(), SEVERITY_RANK, summarize(), useQuickScan(), predictDisease(), countChickens(), createScanSession(), ReportedSymptomsPicker() (+13 more)

### Community 175 - "test_fat_oil_engine.py"
Cohesion: 0.07
Nodes (29): record_of(), estimate_oil(), chicken(), data(), _fresh_engine(), _models(), pred(), test_benchmark_report_flags_scenario_b_pending_and_labels_sensitivity() (+21 more)

### Community 176 - "test_verified_count.py"
Cohesion: 0.08
Nodes (38): ask_secondary(), combine(), validate(), _crop_score(), resolve(), install_simulation(), checker_for(), run() (+30 more)

### Community 181 - "test_group_limit_and_recovery.py"
Cohesion: 0.10
Nodes (35): verify_group_count(), _long_side(), recover(), signals(), uncovered_weak(), box(), fake_detector(), install() (+27 more)

### Community 183 - "EmailService"
Cohesion: 0.13
Nodes (7): _is_production(), _send_verification_email_task(), FeedbackController, submit_feedback(), FeedbackSchema, app_url(), EmailService

### Community 187 - "CameraCaptureModal.jsx"
Cohesion: 0.14
Nodes (19): CameraCaptureModal(), startCamera(), cameraErrorMessage(), constraintLadder(), MULTI_FRAME_COUNT, MULTI_FRAME_INTERVAL_MS, TONE_STYLE, waitForFrames() (+11 more)

### Community 190 - "test_research_collection.py"
Cohesion: 0.08
Nodes (56): ResearchSample, ResearchSampleEvent, approved_research_csv(), review_research_sample(), fetch_db(), _ai_estimate(), _apply(), approved_rows() (+48 more)

### Community 192 - "cv2"
Cohesion: 0.14
Nodes (15): depth_features(), depth_map(), enabled(), estimate(), input_size(), release(), _session(), _unavailable() (+7 more)

### Community 193 - "test_scan_validation_integration.py"
Cohesion: 0.15
Nodes (32): bench_pipe(), DetectionService, test_oil_regression_runs_after_weight_and_actual_weight_keeps_the_original_prediction(), test_quick_scan_is_labelled_and_uses_features_when_the_outline_is_reliable(), test_retaking_the_top_photo_replaces_only_that_photo(), test_side_plus_top_gives_one_chicken_with_both_views_and_one_vision_request(), test_top_photo_before_the_side_photo_is_refused(), test_without_a_reliable_outline_the_ai_gets_no_invented_facts() (+24 more)

### Community 197 - "fat_oil_engine.py"
Cohesion: 0.12
Nodes (18): allometric_problems(), artifact_problems(), consistency_problems(), enabled(), _estimate(), experimental_range(), extrapolation_enabled(), _finish() (+10 more)

### Community 206 - "test_research_scripts.py"
Cohesion: 0.07
Nodes (44): assert_prompt_leak_free(), build_prompt(), main(), _mean(), recorded_ai_baseline(), render_markdown(), run_live(), run_offline() (+36 more)

### Community 207 - "test_regression_workflow.py"
Cohesion: 0.10
Nodes (22): last_problems(), load_model(), model_problems(), predict_weight(), _unavailable(), model_diagnostics(), estimate_weight(), test_model_diagnostics_report_the_missing_weight_model_without_secrets() (+14 more)

### Community 208 - "extract_roi"
Cohesion: 0.17
Nodes (11): _box_xyxy(), branches(), extract_roi(), from_stored(), InvalidROI, mask_bbox(), original_to_roi(), roi_to_original() (+3 more)

### Community 213 - "distance_features.py"
Cohesion: 0.16
Nodes (9): calibrated(), depth_block(), extract(), _largest_contour(), pixel_and_normalised(), test_calibrated_features_only_with_valid_calibration(), test_pixel_vs_normalised_under_uniform_scaling(), test_relative_depth_is_never_metric() (+1 more)

### Community 218 - "classify"
Cohesion: 0.22
Nodes (5): approved_models(), compatible_models(), _out(), test_side_views_never_reach_the_overhead_model(), test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists()

### Community 219 - "react"
Cohesion: 0.09
Nodes (20): NotificationAPI, MiniAvatar(), NotificationsMenu(), timeAgo(), SettingsMenu(), PoultryScanLoader(), SEVERITY_STYLES, useNotifications() (+12 more)

### Community 221 - "scale_reader.py"
Cohesion: 0.20
Nodes (7): client_ip(), enforce(), RateLimiter, parse(), read_scale(), _shrink(), _text()

### Community 227 - "fat_oil_training.py"
Cohesion: 0.10
Nodes (19): individual_yield_pct(), oil_volume_ml(), build_allometric_artifact(), build_artifact(), fit_allometric(), fit_interp(), fit_ols(), fit_origin() (+11 more)

### Community 228 - "scanPresentation.js"
Cohesion: 0.07
Nodes (52): ChickenDetails(), Row(), figuresOf(), NOT_AVAILABLE, weightNote(), ChickenTable(), CropThumb(), OilText() (+44 more)

### Community 229 - "test_distance_robust.py"
Cohesion: 0.13
Nodes (11): select_weight(), select_with_provenance(), test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted(), test_angle_geometry_and_unknown_state(), test_approved_angle_model_and_experimental_flag_ordering(), test_benchmark_loco_never_trains_on_the_held_out_chicken(), test_out_of_range_weight_is_not_extrapolated_into_fat_and_oil(), test_provenance_matches_the_authoritative_selector() (+3 more)

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AIPredictionService` connect `AIPredictionService` to `analyze`, `test_weight_selection.py`, `test_enhanced_scan.py`, `test_farm_scenes.py`, `sqlalchemy`, `gemini_client.py`, `test_measurement_status.py`, `test_scale_reading.py`, `test_fat_oil_engine.py`, `test_scan_cv.py`, `json`, `test_fat_oil_allometric.py`, `test_scan_validation_integration.py`, `test_pipeline_integration.py`, `test_scan_integrity.py`, `FastAPI`, `test_distance_robust.py`, `FastAPI`, `test_automatic_pipeline.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 63 inferred relationships involving `AIPredictionService` (e.g. with `AIPredictionController` and `get_measurements()`) actually correct?**
  _`AIPredictionService` has 63 INFERRED edges - model-reasoned connections that need verification._
- **Should `agents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11092436974789915 - nodes in this community are weakly interconnected._
- **Why does `Base` connect `sqlalchemy` to `collections`, `ScanSummaryController`, `test_scan_validation_integration.py`, `Provider`, `parse_response`, `test_individual_assessment.py`, `datetime`, `chicken_image_route.py`, `test_regression_workflow.py`, `journal_entry_route.py`, `activity_log_route.py`, `UserService`, `analyze`, `test_scan_integrity.py`, `json`, `test_enhanced_scan.py`, `test_research_collection.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `ScanSessionController` be split into smaller, more focused modules?**
  _Cohesion score 0.11627906976744186 - nodes in this community are weakly interconnected._
- **Why does `decide_market_readiness()` connect `decide_market_readiness` to `test_farm_scenes.py`, `gemini_client.py`, `Fake`, `test_plain_language.py`, `AIPredictionService`, `test_fat_oil_allometric.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `ScanSummaryController` be split into smaller, more focused modules?**
  _Cohesion score 0.0880503144654088 - nodes in this community are weakly interconnected._