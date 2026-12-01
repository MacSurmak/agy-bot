# ==============================================================================
# STRICT ARCHITECTURAL CONSTITUTION: UI LEXICON SINGLE SOURCE OF TRUTH (SSOT)
# ==============================================================================
# 1. ZERO HARDCODED UI STRINGS IN LOGIC: It is STRICTLY FORBIDDEN to hardcode
#    any user-facing messages, button labels, toast alerts, or Markdown card
#    templates inside presentation handlers, keyboards, or application services.
# 2. COMPLETE MULTILINGUAL PARITY: Every new UI string MUST first be declared as
#    a typed attribute in `UiLexicon` below, and then populated in both `ru.py`
#    and `en.py`.
# 3. DETERMINISTIC FORMATTING: Dynamic parameters MUST use explicit named
#    placeholders (e.g., `{topic_id}`, `{model_slug}`) formatted at render time.
# ==============================================================================

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UiLexicon:
    """Immutable schema for all user-facing strings, templates, and button captions."""

    language_self_name: str

    # Topic Header Card (formatters.py)
    topic_card_session_with_stats: str
    topic_card_session_uuid_only: str
    topic_card_session_clean: str
    topic_card_effort_suffix: str
    topic_card_mode_full_access: str
    topic_card_mode_read_only: str
    topic_card_worker_warm: str
    topic_card_worker_cold: str
    topic_card_template: str

    # New Session Divider (formatters.py)
    new_session_mode_full_access: str
    new_session_mode_read_only: str
    new_session_divider_template: str

    # Live Turn Progress & Permanent Execution Trace (formatters.py)
    live_progress_header: str
    trace_completed_header: str
    trace_page_continuation_header: str
    trace_active_page_suffix: str
    trace_tool_part_suffix: str
    trace_hidden_lines_marker: str
    trace_hidden_chars_marker: str
    live_progress_subagents_header: str
    live_progress_subagent_item: str
    live_progress_tools_header: str
    live_progress_tool_done_icon: str
    live_progress_tool_active_icon: str
    live_progress_tool_duration_suffix: str
    live_progress_tool_hint_suffix: str
    live_progress_tool_item: str
    trace_tool_params_label: str
    trace_tool_output_label: str
    trace_thinking_header: str
    live_progress_thinking: str
    live_progress_draft: str

    # Turn & Pagination Footers (formatters.py, workspace_topic_ui.py)
    turn_footer_stats: str
    turn_footer_failover: str
    turn_footer_error_status: str
    response_chunk_bar: str
    sched_footer_bar: str
    sensor_footer_bar: str
    wake_badge_timer: str
    wake_badge_sensor: str

    # Control Panel Dashboard (formatters.py)
    dashboard_header: str
    dashboard_worker_running_badge: str
    dashboard_worker_warm_badge: str
    dashboard_worker_item: str
    dashboard_accounts_header: str
    dashboard_accounts_empty: str
    dashboard_account_default_badge: str
    dashboard_account_enabled_icon: str
    dashboard_account_disabled_icon: str
    dashboard_account_quota_unprobed: str
    dashboard_account_quota_probed: str
    dashboard_account_backup_ok: str
    dashboard_account_backup_missing: str
    dashboard_account_item: str
    dashboard_hosts_header: str
    dashboard_hosts_empty: str
    dashboard_host_mounted_badge: str
    dashboard_host_unmounted_badge: str
    dashboard_host_item: str
    dashboard_tasks_header: str
    dashboard_task_item: str
    dashboard_sensors_header: str
    dashboard_sensor_item: str
    dashboard_settings_summary: str
    dashboard_accounts_table_header: str
    dashboard_hosts_table_header: str
    quota_5h_label: str
    quota_weekly_label: str
    quota_gemini_prefix: str
    quota_claude_prefix: str
    quota_reset_days_hours: str
    quota_reset_hours_mins: str
    quota_reset_mins: str

    # Workspace directory picker labels (formatters.py)
    workspace_dir_root_label: str
    workspace_dir_local_label: str
    workspace_dir_remote_label: str

    # Inline Keyboards (keyboards.py)
    btn_cp_refresh: str
    btn_cp_probe_quotas: str
    btn_cp_new_topic: str
    btn_cp_auth_menu: str
    btn_cp_switch_default_acc: str
    btn_cp_remount_hosts: str
    btn_cp_tasks_menu: str
    btn_cp_settings_menu: str
    btn_cp_show_ssh_key: str
    btn_cp_create_invite: str
    cp_ssh_key_card: str
    btn_cp_reauth_account: str
    btn_cp_open_oauth_url: str
    btn_cp_register_new_acc: str
    btn_cp_back_to_dashboard: str
    btn_cp_default_acc_item: str
    btn_cp_cancel_task_item: str
    btn_cp_cancel_sensor_item: str
    btn_cp_edit_setting_item: str
    btn_cp_set_language: str
    btn_cp_set_model: str
    btn_cp_set_mode: str
    setting_label_ui_language: str
    setting_label_default_model: str
    setting_label_default_mode: str
    cp_select_language_prompt: str
    cp_select_mode_prompt: str
    mode_option_full_access: str
    mode_option_read_only: str
    cp_toast_sensor_canceled: str
    btn_ws_new_session: str
    btn_ws_past_sessions: str
    btn_ws_mode_full_to_plan: str
    btn_ws_mode_plan_to_full: str
    btn_ws_models: str
    btn_ws_workspace: str
    btn_ws_switch_account: str
    btn_ws_archive_topic: str
    btn_ws_stop_turn: str
    btn_ws_fresh_session: str
    btn_ws_resp_to_plan: str
    btn_ws_resp_to_write: str
    btn_ws_effort_item: str
    btn_ws_close_submenu: str
    btn_ws_session_history_item: str
    btn_ws_account_picker_item: str

    # Control Panel Interactive Messages & Toasts (control_panel_ui.py)
    cp_reserved_notice: str
    cp_toast_probing_quotas: str
    cp_auth_menu_prompt: str
    cp_register_new_acc_prompt: str
    cp_toast_launching_oauth: str
    cp_oauth_start_failed: str
    cp_oauth_instructions: str
    cp_switch_default_acc_prompt: str
    cp_toast_default_acc_updated: str
    cp_toast_remounting_hosts: str
    cp_remount_failed: str
    cp_new_topic_prompt: str
    cp_tasks_menu_prompt: str
    cp_tasks_menu_updated: str
    cp_toast_task_canceled: str
    cp_settings_menu_header: str
    cp_settings_menu_item: str
    cp_edit_setting_prompt: str
    cp_invite_generated_msg: str
    cp_toast_invite_generated: str
    cp_new_acc_invalid_format: str
    cp_new_acc_created: str
    cp_oauth_success: str
    cp_oauth_failed: str
    cp_new_topic_default_title: str
    cp_new_topic_created: str
    cp_new_topic_failed: str
    cp_setting_updated: str
    cp_setting_update_failed: str

    # Workspace Topic Interactive Messages & Toasts (workspace_topic_ui.py)
    ws_auto_topic_title: str
    ws_folder_confirm_prompt: str
    ws_custom_dir_prompt: str
    ws_dir_confirmed_msg: str
    btn_ws_confirm_default_dir: str
    btn_ws_pick_existing_dir: str
    btn_ws_enter_custom_dir: str
    ws_turn_stopped_msg: str
    ws_no_running_turn_msg: str
    ws_starting_turn_msg: str
    ws_turn_error_msg: str
    ws_empty_response_fallback: str
    ws_toast_new_session: str
    ws_toast_mode_switched: str
    ws_toast_turn_canceled: str
    ws_toast_topic_archived: str
    ws_select_past_session_prompt: str
    ws_session_resumed_msg: str
    ws_select_model_prompt: str
    ws_model_updated_msg: str
    ws_model_unknown_msg: str
    ws_effort_updated_msg: str
    ws_select_account_prompt: str
    ws_account_switched_msg: str
    ws_select_workspace_prompt: str
    ws_workspace_updated_msg: str
    ws_quota_card_header: str
    ws_quota_fallback_body: str
    ws_quota_error_msg: str

    # Router Access & Invites (router.py)
    router_invite_redeemed: str
    router_invite_failed: str
    router_toast_owner_only: str
    router_toast_access_denied: str

    # Media Service Transfer Messages (mtproto_media.py)
    media_downloading_init: str
    media_downloading_progress: str
    media_download_failed: str
    media_uploading_init: str
    media_uploading_progress: str
    media_upload_failed: str

    # Batcher, Scheduler & Topic Lifecycle (batcher.py, scheduler_service.py, topic_lifecycle.py)
    batch_attached_files_header: str
    sched_report_header: str
    sched_report_empty_status: str
    sched_report_failed: str
    sensor_reflex_never_report: str
    sensor_reflex_action_line: str
    sensor_reflex_handled_report: str
    sensor_trigger_failed: str
    topic_archive_prefix: str

    # SSH Onboarding & Sudo Carte Blanche UI
    topic_card_sudo_cb_on: str
    topic_card_sudo_cb_off: str
    btn_ws_sudo_cb_on_to_off: str
    btn_ws_sudo_cb_off_to_on: str
    ws_toast_sudo_cb_on: str
    ws_toast_sudo_cb_off: str
    ssh_password_prompt_card: str
    ssh_password_accepted_card: str
    sudo_approval_prompt_card: str
    btn_sudo_approve_once: str
    btn_sudo_grant_carte_blanche: str
    btn_sudo_reject: str
    sudo_approved_status: str
    sudo_carte_blanche_status: str
    sudo_rejected_status: str

    # Previously hardcoded Control Panel & Account Hub strings
    cp_toast_oauth_canceled: str
    cp_toast_logging_out_account: str
    cp_toast_cred_reset: str
    cp_toast_host_deleted: str
    cp_oauth_preparing_card: str
    btn_cp_cancel_short: str
    btn_cp_cancel_oauth: str
    cp_oauth_failed_banner: str
    cp_oauth_success_banner: str
    cp_accounts_hub_title: str
    cp_accounts_hub_subtitle: str
    cp_accounts_hub_empty_hint: str
    btn_cp_add_account: str
    cp_acc_role_default: str
    cp_acc_role_secondary: str
    cp_acc_status_authed: str
    cp_acc_status_needs_login: str
    cp_acc_quota_line: str
    cp_acc_card_header: str
    cp_acc_card_profile_line: str
    cp_acc_card_status_line: str
    btn_cp_make_default_acc: str
    btn_cp_reauth_oauth: str
    btn_cp_delete_acc: str
    btn_cp_back_to_accounts: str
    cp_hosts_menu_title: str
    cp_hosts_menu_subtitle: str
    cp_hosts_menu_empty: str
    cp_host_key_ok_badge: str
    cp_host_key_authed_badge: str
    cp_host_key_missing_badge: str
    cp_host_sudo_saved_badge: str
    cp_host_sudo_missing_badge: str
    btn_cp_reset_host_pass: str
    btn_cp_delete_host: str
    btn_cp_host_tools: str
    cp_host_tools_title: str
    cp_host_tools_body: str
    btn_cp_host_inst_all: str
    btn_cp_host_inst_rtk: str
    btn_cp_host_inst_nav: str
    btn_cp_host_inst_crg: str
    btn_cp_host_sync_passport: str
    btn_cp_host_back_hosts: str
    btn_cp_host_done_onboarding: str
    cp_toast_host_probing: str
    cp_toast_host_installing: str
    cp_toast_host_sync_done: str
    cp_host_tools_install_ok: str
    cp_host_tools_install_fail: str
    cp_host_tools_onboarding_done: str
    btn_cp_open_topic: str
    cp_topic_created_link_msg: str
    btn_ws_ssh_key_only: str
    btn_ws_ssh_key_ready: str
    ws_ssh_key_only_card: str
    ws_ssh_key_ready_ack: str

    # Two-level Model Group Picker & In-Place Navigation
    ws_select_model_group_prompt: str
    ws_select_model_variant_prompt: str
    btn_ws_model_group_item: str
    btn_ws_back_to_model_groups: str
    btn_ws_back_to_topic_card: str

    # Staged Media Holding Buffer (files sent without text caption)
    ws_staged_media_card: str
    btn_ws_flush_staged_media: str
    btn_ws_clear_staged_media: str
    ws_toast_staged_media_cleared: str
    ws_staged_media_default_prompt: str

    # Control Panel & Formatter Footers / Table Headers
    cp_accounts_hub_footer: str
    cp_hosts_hub_footer: str
    trace_live_footer: str
    trace_final_footer: str
    dashboard_stats_table_header: str
    dashboard_stats_table_row: str

    # Host v2 Instant Card & Batch RTK Management
    cp_host_card_body: str
    cp_host_rtk_installed: str
    cp_host_rtk_disabled: str
    cp_host_rtk_missing: str
    cp_host_sudo_auto_badge: str
    cp_host_sudo_prompt_badge: str
    btn_cp_host_probe_rtk: str
    btn_cp_host_sudo_toggle: str
    btn_cp_host_rtk_toggle: str
    btn_cp_hosts_update_rtk_all: str
    cp_toast_rtk_batch_started: str
    cp_rtk_batch_summary: str

    # SSH Identities & Batch Host Import
    btn_cp_ssh_identities: str
    btn_cp_hosts_batch_add: str
    cp_id_menu_title: str
    cp_id_menu_empty: str
    cp_id_row_line: str
    cp_id_sudo_set: str
    cp_id_sudo_unset: str
    btn_cp_id_add: str
    btn_cp_id_delete: str
    cp_id_add_prompt: str
    cp_id_saved_ok: str
    cp_id_invalid_format: str
    cp_id_deleted: str
    cp_batch_pick_id_title: str
    cp_batch_no_identities: str
    cp_batch_input_prompt: str
    cp_batch_probing_status: str
    cp_batch_receipt_title: str
    cp_batch_row_ok: str
    cp_batch_row_auth_fail: str
    cp_batch_row_unreachable: str
    cp_batch_invalid_input: str
