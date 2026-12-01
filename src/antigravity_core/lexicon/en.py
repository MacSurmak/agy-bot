# ==============================================================================
# STRICT ARCHITECTURAL CONSTITUTION: UI LEXICON SINGLE SOURCE OF TRUTH (SSOT)
# All English user-facing strings, templates, and button captions live here.
# Hardcoding any user-visible string outside `lexicon/` is strictly prohibited.
# ==============================================================================

from typing import Final

from antigravity_core.lexicon.schema import UiLexicon

EN_LEXICON: Final[UiLexicon] = UiLexicon(
    language_self_name="🇬🇧 English",
    # Topic Header Card
    topic_card_session_with_stats="`{conv_short}...` ({turns_count} turns, {tok_k:.1f}k tok.)",
    topic_card_session_uuid_only="`{conv_short}...`",
    topic_card_session_clean="🆕 Clean Session (0 tokens)",
    topic_card_effort_suffix=" (Effort: `{effort}`)",
    topic_card_mode_full_access="⚡ Full Write (`accept-edits`)",
    topic_card_mode_read_only="🛡 Read-Only (`plan`)",
    topic_card_worker_warm="🟢 Warm in RAM (TTL: {ttl_min}m)",
    topic_card_worker_cold="⚪ Cold (spawns on message, TTL: {ttl_min}m)",
    topic_card_template=(
        "### {title}\n\n"
        "| Field | Value |\n"
        "| :--- | :--- |\n"
        "| Session | {session_str} |\n"
        "| Model | `{model_slug}`{effort_str} |\n"
        "| Account | `{email_label}` |\n"
        "| Access | {mode_str} · {sudo_str} |\n"
        "| Worker | {worker_str} |"
    ),
    # New Session Divider
    new_session_mode_full_access="Full Write",
    new_session_mode_read_only="Read-Only (Plan)",
    new_session_divider_template=(
        "══════════════════════════════════════════\n"
        "🆕 **NEW CLEAN SESSION (Context: 0 tokens)**\n"
        "📂 **Workspace:** `{workspace_path}`\n"
        "🧠 **Model:** `{model_slug}` | 🛡 **Mode:** `{mode_label}`\n"
        "══════════════════════════════════════════"
    ),
    # Live Turn Progress & Permanent Execution Trace
    live_progress_header=(
        "⚙️ **Executing Turn** (`{model_slug}` | `{account_slug}` | `{elapsed_sec:.1f}s`)"
    ),
    trace_completed_header=(
        "🛠 **Execution Trace** (`{model_slug}` | `{account_slug}` | `{elapsed_sec:.1f}s` | steps: `{steps_count}`)"
    ),
    trace_page_continuation_header="🛠 Execution Trace (page {page_num})",
    trace_active_page_suffix="{header} [page {page_num}]",
    trace_tool_part_suffix=" [part {part}/{total}]",
    trace_hidden_lines_marker="... [+{count} lines] ...",
    trace_hidden_chars_marker="... [+{count} chars] ...",
    live_progress_subagents_header="🤖 **Subagents:**",
    live_progress_subagent_item="• `{role}` (`{type_name}` — `{conv_short}`)",
    live_progress_tools_header="🔧 **Tools & Actions:**",
    live_progress_tool_done_icon="✅",
    live_progress_tool_active_icon="⏳",
    live_progress_tool_duration_suffix=" ({duration:.2f}s)",
    live_progress_tool_hint_suffix=" → `{hint}`",
    live_progress_tool_item="{icon} **#{step_index}** `{tool_name}`{dur}{hint}",
    trace_tool_params_label="📥 Parameters:",
    trace_tool_output_label="📤 Output:",
    trace_thinking_header="💭 **Agent Thinking:**",
    live_progress_thinking="💭 **Thinking:**\n{snippet}",
    live_progress_draft="📝 **Draft:**\n{preview}",
    # Turn & Pagination Footers
    turn_footer_stats=(
        "⏱ {duration:.1f}s  │  📊 +{tok_k:.1f}k tok (session: {cum_k:.1f}k, cache: {cache_k:.1f}k)  │  "
        "🧠 {model_slug}  │  👤 {account_slug}"
    ),
    turn_footer_failover="\n🔄 *Auto-Failover:* `{from_slug}` ➔ `{to_slug}` (quota threshold)",
    turn_footer_error_status="\n⚠️ **Status `{status}`:** `{error}`",
    response_chunk_bar="📄 Part {idx} of {total}",
    sched_footer_bar="⏰ Scheduled Task  │  🧠 {model_slug}  │  👤 {account_slug}",
    sensor_footer_bar="📡 Sensor: {sensor_name}  │  🧠 {model_slug}  │  👤 {account_slug}",
    wake_badge_timer="⏰ Scheduled Timer",
    wake_badge_sensor="📡 Sensor: {sensor_name}",
    # Control Panel Dashboard
    dashboard_header="### Antigravity Core — Control Panel",
    dashboard_worker_running_badge="🔥 RUNNING",
    dashboard_worker_warm_badge="🟢 WARM",
    dashboard_worker_item="- Topic `{topic_id}`: {state_badge} (`{model_slug}` on `{account_slug}`)",
    dashboard_accounts_header="\n### 👤 Google AI Pro Accounts & Quotas\n",
    dashboard_accounts_empty="- ⚠️ No Google accounts registered yet. Click **🔑 Add / Auth Account**.",
    dashboard_account_default_badge="⭐",
    dashboard_account_enabled_icon="🟢",
    dashboard_account_disabled_icon="🔴",
    dashboard_account_quota_unprobed="not probed yet",
    dashboard_account_quota_probed="`{min_pct}%`",
    dashboard_account_backup_ok="🔒 OK",
    dashboard_account_backup_missing="⚠️ No",
    dashboard_account_item="- {status_badge} `{email_label}` {default_badge} — {quota_str} · {backup_badge}",
    dashboard_hosts_header="\n### 💻 Remote Servers & SSH Keys\n",
    dashboard_hosts_empty="- None saved yet (connect to any `user@host` in a workspace topic).",
    dashboard_host_mounted_badge="🟢 OK",
    dashboard_host_unmounted_badge="🔑 Auth",
    dashboard_host_item="- `{alias}` (`{ssh_user}@{hostname_or_ip}:{ssh_port}`) [{m_badge}]",
    dashboard_tasks_header="\n### ⏰ Active Scheduled Tasks: `{count}`\n",
    dashboard_task_item="- `{short_id}` [Topic `{topic_id}`] `{schedule_kind}` `{trigger_spec}` ({notify_policy})",
    dashboard_sensors_header="\n### 📡 Active Event Sensors: `{count}`\n",
    dashboard_sensor_item="- `{short_id}` [Topic `{topic_id}`] **{name}** (`{sensor_kind}` · `{condition}` · {mode_tag})",
    dashboard_settings_summary="Defaults: lang {ui_language} · model {default_model} · mode {default_execution_mode}",
    dashboard_accounts_table_header=(
        "| Group | 5-Hour | Weekly |\n"
        "| :--- | :--- | :--- |"
    ),
    dashboard_hosts_table_header=(
        "| Server | SSH | Status |\n"
        "| :--- | :--- | :---: |"
    ),
    quota_5h_label="**5h:** {bar}",
    quota_weekly_label="**Wk:** {bar}",
    quota_gemini_prefix="    ├─ 🧠 **Gemini:** ",
    quota_claude_prefix="    └─ 🤖 **Claude/3P:** ",
    quota_reset_days_hours=" (↻ {days}d {hours}h)",
    quota_reset_hours_mins=" (↻ {hours}h {mins}m)",
    quota_reset_mins=" (↻ {mins}m)",
    # Workspace directory picker labels
    workspace_dir_root_label="📁 Root Workspaces",
    workspace_dir_local_label="📂 local/{name}",
    workspace_dir_remote_label="🌐 remote/{name}",
    # Inline Keyboards
    btn_cp_refresh="🔄 Refresh",
    btn_cp_probe_quotas="📊 Quotas",
    btn_cp_new_topic="➕ New Topic",
    btn_cp_auth_menu="👤 Accounts",
    btn_cp_switch_default_acc="🔀 Default Account",
    btn_cp_remount_hosts="🖥 Servers",
    btn_cp_tasks_menu="⏰ Tasks",
    btn_cp_settings_menu="⚙️ Settings",
    btn_cp_show_ssh_key="🗝 SSH Key",
    btn_cp_create_invite="🎟 Invite",
    cp_ssh_key_card=(
        "🔑 **Antigravity Core Public SSH Key**\n\n"
        "Run this one-liner on your target server to grant passwordless SSH access to the bot:\n"
        "```bash\n"
        'mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo "{pub_key}" >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys\n'
        "```\n"
        "Once authorized on a master/bastion node, the agent can propagate its key to internal cluster nodes and mount them via `ProxyJump`!"
    ),
    btn_cp_reauth_account="🔑 Re-Authenticate {slug} ({email_label})",
    btn_cp_open_oauth_url="🔗 Open Google Sign-In Page",
    btn_cp_register_new_acc="➕ Register New Account Profile",
    btn_cp_back_to_dashboard="⬅️ Back to Dashboard",
    btn_cp_default_acc_item="{mark}{email_label}",
    btn_cp_cancel_task_item="🗑 Timer {short_id} (Topic {topic_id}: {trigger_spec})",
    btn_cp_cancel_sensor_item="🗑 Sensor {short_id}: {name} (Topic {topic_id})",
    btn_cp_edit_setting_item="✏️ Edit {key}",
    btn_cp_set_language="🌐 UI Language",
    btn_cp_set_model="🧠 Default Model",
    btn_cp_set_mode="🛡 Default Permissions",
    setting_label_ui_language="🌐 UI Language",
    setting_label_default_model="🧠 Default Model",
    setting_label_default_mode="🛡 Default Permissions",
    cp_select_language_prompt="🌐 Select UI Language",
    cp_select_mode_prompt="🛡 Select Default Permissions",
    mode_option_full_access="⚡ Full Access (Read & Write)",
    mode_option_read_only="🛡 Read-Only (Plan Mode)",
    cp_toast_sensor_canceled="Sensor canceled.",
    btn_ws_new_session="🔄 New Session",
    btn_ws_past_sessions="📜 History",
    btn_ws_mode_full_to_plan="🛡 Write → Plan",
    btn_ws_mode_plan_to_full="⚡ Plan → Write",
    btn_ws_models="🧠 Model",
    btn_ws_workspace="📂 Folder",
    btn_ws_switch_account="👤 Account",
    btn_ws_archive_topic="🗄 Archive",
    btn_ws_stop_turn="⏹ Stop Turn (/cancel)",
    btn_ws_fresh_session="🔄 Fresh Session",
    btn_ws_resp_to_plan="🛡 Switch to Plan (Read-Only)",
    btn_ws_resp_to_write="⚡ Enable Full Write",
    btn_ws_effort_item="Effort: {effort}",
    btn_ws_close_submenu="⬅️ Close",
    btn_ws_session_history_item="{mark}{short_id}... ({turns_count} turns, {tok_k:.1f}k tok)",
    btn_ws_account_picker_item="{mark}{email_label}",
    # Control Panel Interactive Messages & Toasts
    cp_reserved_notice=(
        "ℹ️ **#Control-Panel** is reserved for system administration.\n"
        "Use the dashboard buttons above or send `/panel` to refresh."
    ),
    cp_toast_probing_quotas="Probing quotas across all accounts...",
    cp_auth_menu_prompt=(
        "🔑 **Google AI Pro Account Management**\n"
        "Select an existing account to re-authenticate via Remote SSH OAuth flow, "
        "or register a new isolated D-Bus/Keyring profile:"
    ),
    cp_register_new_acc_prompt=(
        "➕ **Add Google Account**\n"
        "Click **➕ Add Account** to sign in via Google OAuth."
    ),
    cp_toast_launching_oauth="Launching agy login (Remote SSH OAuth Flow)...",
    cp_oauth_start_failed="❌ Failed to start OAuth flow for `{slug}`:\n`{error}`",
    cp_oauth_instructions=(
        "🔐 **OAuth Login for `{slug}` ({email_label})**\n\n"
        "1. Click the button below or copy this URL into your browser:\n`{auth_url}`\n\n"
        "2. Sign into `{email_label}`, copy the single-use verification code, "
        "and **send it as your next message in this topic**."
    ),
    cp_switch_default_acc_prompt="🔀 **Select Default Google Account for New Topics:**",
    cp_toast_default_acc_updated="Default account updated.",
    cp_toast_remounting_hosts="Verifying and mounting SSHFS hosts...",
    cp_remount_failed="❌ SSHFS mount failed for `{alias}`: `{error}`",
    cp_new_topic_prompt=(
        "➕ **Create New Workspace Topic**\n"
        "Reply with `<Topic Title> | <Workspace Path> | <PERMANENT or TASK>`\n"
        "Example:\n`🚀 Project Alpha | {workspaces_root_dir}/alpha | TASK`"
    ),
    cp_tasks_menu_prompt="⏰ **Active Scheduled Tasks ({count}):**\nClick a task below to cancel it:",
    cp_tasks_menu_updated="⏰ **Active Scheduled Tasks ({count}):**",
    cp_toast_task_canceled="Task canceled.",
    cp_settings_menu_header="⚙️ Default Settings",
    cp_settings_menu_item="- **{description}:** `{value_json}`",
    cp_edit_setting_prompt=(
        "✏️ **Update Setting `{key}`**\n"
        'Reply with the new JSON value (e.g. `"ru"`, `"en"`, `"gemini-4-argon-high"`, `900`, `1.8`).'
    ),
    cp_invite_generated_msg=(
        "🎟 **Single-Use Member Invite Generated (valid 24h):**\n"
        "Ask the user to send the following command in the forum:\n"
        "`/redeem {token}`"
    ),
    cp_toast_invite_generated="Invite generated.",
    cp_new_acc_invalid_format="❌ Provide a valid Google account email.",
    cp_new_acc_created=(
        "✅ Registered and unlocked isolated D-Bus/Keyring profile `{slug}`.\n"
        "Now open **[🔑 Add / Auth Account]** to complete Google OAuth sign-in."
    ),
    cp_oauth_success=(
        "✅ **OAuth Sign-In Complete for `{slug}`!**\n"
        "Token stored in isolated `gnome-keyring` and backed up to PostgreSQL 18 via `Fernet`."
    ),
    cp_oauth_failed="❌ **OAuth Verification Failed:**\n`{error}`",
    cp_new_topic_default_title="New Workspace",
    cp_new_topic_created="✅ Created Forum Topic **{title}** (`topic_id={topic_id}`).",
    cp_new_topic_failed="❌ Failed to create topic: `{error}`",
    cp_setting_updated="✅ Updated setting `{key}` = `{value_json}`.",
    cp_setting_update_failed="❌ Validation failed for `{key}`:\n`{error}`",
    # Workspace Topic Interactive Messages & Toasts
    ws_auto_topic_title="New Chat #{topic_id}",
    ws_folder_confirm_prompt=(
        "📂 **Select Workspace Folder for Topic**\n"
        "Default assigned path:\n`{workspace_path}`\n"
        "*(folder is only created on disk when confirmed or on first prompt)*"
    ),
    ws_custom_dir_prompt=(
        "✏️ **Send the full absolute path to your project folder as your next message in this topic** "
        "(for example: `/home/macsurmak/my-project`):"
    ),
    ws_dir_confirmed_msg="✅ Workspace folder confirmed and ready: `{workspace_path}`",
    btn_ws_confirm_default_dir="✅ Keep Default Folder",
    btn_ws_pick_existing_dir="📂 Choose from Existing",
    btn_ws_enter_custom_dir="✏️ Enter Custom Path",
    ws_turn_stopped_msg="⏹ Active turn stopped.",
    ws_no_running_turn_msg="ℹ️ No running turn in this topic.",
    ws_starting_turn_msg="⏳ **Starting turn** (`{model_slug}` on `{account_slug}`)...",
    ws_turn_error_msg="❌ **Turn Error:**\n`{error}`",
    ws_empty_response_fallback="*(Completed with status `{status}`)*",
    ws_toast_new_session="Started a clean session (0 tokens).",
    ws_toast_mode_switched="Switched mode to {mode}.",
    ws_toast_turn_canceled="Turn canceled.",
    ws_toast_topic_archived="Topic archived and worker stopped.",
    ws_select_past_session_prompt="🕰 **Select a Past Session to Resume:**",
    ws_session_resumed_msg="✅ Resumed session `{conversation_id}`.",
    ws_select_model_prompt="🧠 **Select Model for Topic:**",
    ws_model_updated_msg="✅ Model updated to `{model_slug}`.",
    ws_model_unknown_msg=(
        "❌ Model `{model_slug}` is not found in `agy models`.\n"
        "Available models: {available_models}"
    ),
    ws_effort_updated_msg="✅ Thinking effort updated to `{effort}`.",
    ws_select_account_prompt="👤 **Select Google Account for this Topic:**",
    ws_account_switched_msg="✅ Switched Google Account for this topic.",
    ws_select_workspace_prompt="📂 **Select Workspace Directory:**",
    ws_workspace_updated_msg="✅ Workspace updated to `{workspace_path}`.",
    ws_quota_card_header="📊 Quotas for {slug} ({email_label})",
    ws_quota_fallback_body="Remaining: `{min_pct}%`",
    ws_quota_error_msg="❌ Quota query failed: `{error}`",
    # Router Access & Invites
    router_invite_redeemed="✅ Invite token redeemed! You now have access.",
    router_invite_failed="❌ Invite redemption failed: `{error}`",
    router_toast_owner_only="Access denied: Owner only.",
    router_toast_access_denied="Access denied.",
    # Media Service Transfer Messages
    media_downloading_init="📥 Downloading `{file_name}` into `{dest_path}`...",
    media_downloading_progress="📥 Downloading `{file_name}`: **{pct:.1f}%** ({mb_cur:.1f} / {mb_tot:.1f} MB)",
    media_download_failed="❌ Failed to download `{file_name}`: `{error}`",
    media_uploading_init="📤 Uploading `{file_name}` ({size_mb:.2f} MB)...",
    media_uploading_progress="📤 Uploading `{file_name}`: **{pct:.1f}%** ({mb_cur:.1f} / {mb_tot:.1f} MB)",
    media_upload_failed="❌ Upload failed for `{file_name}`: `{error}`",
    # Batcher, Scheduler & Topic Lifecycle
    batch_attached_files_header="[Attached files saved in local inbox for inspection]:",
    sched_report_header="⏰ **Scheduled Task Report** (`{trigger_spec}`)\n━━━━━━━━━━━━━━━━━━\n",
    sched_report_empty_status="Status: `{status}`",
    sched_report_failed="❌ **Scheduled Task Failed** (`{task_id}`):\n`{error}`",
    sensor_reflex_never_report=(
        "⚡ **Sensor Auto-Reflex Triggered: `{name}`**\n"
        "• **Event:** `{event_output}`"
    ),
    sensor_reflex_action_line="• **Reflex Command (`exit {rc}`):** `{action_command}`",
    sensor_reflex_handled_report=(
        "⚡ **Sensor Auto-Reflex `{name}` Resolved Event (`exit 0`)**\n"
        "• **Executed:** `{action_command}`"
    ),
    sensor_trigger_failed="❌ **Sensor Trigger Failed (`{name}`):**\n`{error}`",
    topic_archive_prefix="🗄 [Archive] ",
    topic_card_sudo_cb_on="🔓 Full Carte Blanche (autonomous 24/7)",
    topic_card_sudo_cb_off="🔒 On-Demand (button confirmation)",
    btn_ws_sudo_cb_on_to_off="🔓 Sudo: Carte Blanche ON ⇄ On-Demand",
    btn_ws_sudo_cb_off_to_on="🔒 Sudo: On-Demand ⇄ Grant Carte Blanche",
    ws_toast_sudo_cb_on="Full Sudo Carte Blanche enabled for this topic.",
    ws_toast_sudo_cb_off="Sudo Carte Blanche disabled (button confirmation active).",
    ssh_password_prompt_card=(
        "🔑 **First-Time Access to `{target}`**\n"
        "Send the password for `{target}` as your next message in this topic.\n"
        "• Your message will be **immediately deleted** from chat (bypassing AI).\n"
        "• Password will be encrypted in PostgreSQL (`Fernet`) and the SSH key will be installed automatically."
    ),
    ssh_password_accepted_card=(
        "✅ **Password for `{target}` received and encrypted!**\n"
        "Message deleted from chat, installing SSH key and resuming operation..."
    ),
    sudo_approval_prompt_card=(
        "🛡 **`sudo` Privilege Request on `{target}`**\n"
        "• **Action:** {action_summary}\n"
        "```\n{preview}\n```"
    ),
    btn_sudo_approve_once="✅ Approve Once (sudo)",
    btn_sudo_grant_carte_blanche="🔓 Grant Full Carte Blanche",
    btn_sudo_reject="❌ Reject",
    sudo_approved_status="✅ **Approved once:** `{action_summary}` on `{target}`.",
    sudo_carte_blanche_status=(
        "🔓 **Approved + Full Sudo Carte Blanche enabled** for this topic (`{target}`)."
    ),
    sudo_rejected_status="❌ **Rejected by owner:** `{action_summary}` on `{target}`.",
    cp_toast_oauth_canceled="Authentication canceled.",
    cp_toast_logging_out_account="Logging out and removing account profile...",
    cp_toast_cred_reset="Password for {cred_key} reset.",
    cp_toast_host_deleted="Host {alias} removed.",
    cp_oauth_preparing_card=(
        "⏳ **Preparing Google OAuth session (`{slug}`)**...\n"
        "Spawning isolated `agy` process and capturing authorization URL..."
    ),
    btn_cp_cancel_short="❌ Cancel",
    btn_cp_cancel_oauth="❌ Cancel Sign-In",
    cp_oauth_failed_banner="❌ **Authentication Failed:**\n`{error}`\n\n",
    cp_oauth_success_banner="✅ **Account `{email_label}` authenticated!**\n\n",
    cp_accounts_hub_title="🔑 Google AI Pro Account Management",
    cp_accounts_hub_subtitle="Select an account to manage or add a new profile:",
    cp_accounts_hub_empty_hint="\n⚠️ No accounts connected yet. Click **➕ Add Account**.",
    btn_cp_add_account="➕ Add Account",
    cp_acc_role_default="⭐ **Default Account**",
    cp_acc_role_secondary="👤 Secondary Account",
    cp_acc_status_authed="🟢 Authenticated (Fernet Backup OK)",
    cp_acc_status_needs_login="⚠️ Sign-In Required",
    cp_acc_quota_line="\n📊 **Remaining Quota:** `{min_pct}%`",
    cp_acc_card_header="👤 Account: {email_label}",
    cp_acc_card_profile_line="- **Profile:** `{slug}` ({role_label})",
    cp_acc_card_status_line="- **Status:** {status_label}{quota_line}",
    btn_cp_make_default_acc="⭐ Set as Default",
    btn_cp_reauth_oauth="🔄 Re-Authenticate (OAuth)",
    btn_cp_delete_acc="🗑 Delete Account",
    btn_cp_back_to_accounts="⬅️ Back to Accounts",
    cp_hosts_menu_title="🖥 Infrastructure Servers",
    cp_hosts_menu_subtitle="Select a server to manage SSH credentials and install tooling:",
    cp_hosts_menu_empty="- No servers registered yet. Onboard a host or connect to `user@host`.",
    cp_host_key_ok_badge="🟢 Key OK",
    cp_host_key_authed_badge="🔑 Authorized",
    cp_host_key_missing_badge="⚠️ No Key",
    cp_host_sudo_saved_badge="🔒 Sudo Saved",
    cp_host_sudo_missing_badge="⚠️ No Sudo",
    btn_cp_reset_host_pass="🔑 Reset Password",
    btn_cp_delete_host="🗑 Delete Server",
    btn_cp_host_tools="🛠 Tools: {alias}",
    cp_host_tools_title="🖥 Server: {alias}",
    cp_host_tools_body=(
        "- **Target:** `{target}`\n\n"
        "| Tool | Purpose | Status |\n"
        "| :--- | :--- | :---: |\n"
        "| `rtk` | CLI output compression | {rtk} |\n"
        "| `rg` | Code search (ripgrep) | {rg} |\n"
        "| `fd` | File search (fd-find) | {fd} |\n"
        "| `tree` | Directory tree | {tree} |\n"
        "| `code-review-graph` | Dependency graph | {crg} |"
        "{status_line}"
    ),
    btn_cp_host_inst_all="⚡ Install All Tools",
    btn_cp_host_inst_rtk="📦 rtk",
    btn_cp_host_inst_nav="🌳 rg + fd + tree",
    btn_cp_host_inst_crg="🕸 code-review-graph",
    btn_cp_host_sync_passport="🔄 Sync Passport",
    btn_cp_host_back_hosts="⬅️ Back to Servers",
    btn_cp_host_done_onboarding="✅ Finish Onboarding",
    cp_toast_host_probing="Probing installed tools...",
    cp_toast_host_installing="Installing tooling on remote host...",
    cp_toast_host_sync_done="Host passport synced.",
    cp_host_tools_install_ok="\n✅ **Installed:** {detail}",
    cp_host_tools_install_fail="\n⚠️ **Install failed:** {detail}",
    cp_host_tools_onboarding_done="✅ **Host `{alias}` onboarding complete.** Passport synced for the agent.",
    btn_cp_open_topic="💬 Open Topic",
    cp_topic_created_link_msg="✅ Created new topic: **{title}**",
    btn_ws_ssh_key_only="🔑 Key-Only Host (Show SSH Key)",
    btn_ws_ssh_key_ready="✅ Key Added, Continue",
    ws_ssh_key_only_card=(
        "🔑 **Authorize this bot SSH public key on `{target}`:**\n\n"
        "```bash\n"
        'mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo "{pub_key}" >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys\n'
        "```\n\n"
        "Click below once authorized:"
    ),
    ws_ssh_key_ready_ack="🔑 Verifying key-based SSH login to `{target}`...",
    ws_select_model_group_prompt="🧠 **Select Model Family** (active: `{current_model}`):",
    ws_select_model_variant_prompt="🧠 **Select Variant for `{family}`:**",
    btn_ws_model_group_item="{mark}🧠 {family} ({count})",
    btn_ws_back_to_model_groups="⬅️ Back to Model Families",
    btn_ws_back_to_topic_card="⬅️ Back to Topic Passport",
    ws_staged_media_card=(
        "📎 **Files attached for your next prompt: `{count}`**\n"
        "{files_list}\n\n"
        "✍️ *Send a text message (it will automatically combine with these files) or choose an action:*"
    ),
    btn_ws_flush_staged_media="▶️ Run Without Text",
    btn_ws_clear_staged_media="🗑 Discard Files",
    ws_toast_staged_media_cleared="Attached files discarded.",
    ws_staged_media_default_prompt="Analyze the attached files.",
    cp_accounts_hub_footer="👤 Accounts: {count} | Google AI Pro",
    cp_hosts_hub_footer="🖥 Servers: {total} | 📄 {page}/{total_pages}",
    trace_live_footer="⏱ {elapsed_sec:.1f}s | {static_footer}",
    trace_final_footer="⏱ {duration_sec:.1f}s | ⚙ steps: {steps_count} | {static_footer}",
    dashboard_stats_table_header="| Workers | Servers | Tasks | Sensors |",
    dashboard_stats_table_row="| `{warm_count}` RAM · `{running_count}` busy | 🟢 `{online_hosts}/{total_hosts}` | `{tasks_count}` | `{sensors_count}` |",
    cp_host_card_body=(
        "- **Target:** `{target}`\n"
        "- **Privileges:** `{privilege_mode}` | **Sudo:** {sudo_badge}\n"
        "- **Arch:** `{arch}` | **RTK ({rtk_policy}):** {rtk_badge}"
        "{status_line}"
    ),
    cp_host_rtk_installed="✅ v{version}",
    cp_host_rtk_disabled="⏸ disabled",
    cp_host_rtk_missing="❌ not installed",
    cp_host_sudo_auto_badge="✅ auto",
    cp_host_sudo_prompt_badge="🛡 prompt",
    btn_cp_host_probe_rtk="🔄 Probe & Update RTK",
    btn_cp_host_sudo_toggle="🛡 Sudo: {sudo_badge}",
    btn_cp_host_rtk_toggle="📦 RTK: {rtk_policy}",
    btn_cp_hosts_update_rtk_all="🔄 Update RTK on All Hosts",
    cp_toast_rtk_batch_started="⏳ Checking and updating RTK across all hosts...",
    cp_rtk_batch_summary="✅ **Batch RTK update complete:** checked `{checked}`, updated `{updated}`.",
    btn_cp_ssh_identities="👤 SSH Profiles",
    btn_cp_hosts_batch_add="➕ Batch Add Hosts",
    cp_id_menu_title="👤 SSH Profiles (Identities)",
    cp_id_menu_empty="No saved SSH profiles yet. Create a profile to batch-import servers.",
    cp_id_row_line="- `{slug}` → `{username}` | sudo: {sudo_state}",
    cp_id_sudo_set="🔐 saved",
    cp_id_sudo_unset="—",
    btn_cp_id_add="➕ New SSH Profile",
    btn_cp_id_delete="🗑 {slug}",
    cp_id_add_prompt=(
        "Send a single line: `slug username [sudo_password]`\n\n"
        "Example: `homelab macsurmak` or `homelab macsurmak MySecretPass`\n"
        "🔒 *Your message will be automatically deleted from chat right after processing.*"
    ),
    cp_id_saved_ok="✅ SSH profile `{slug}` (`{username}`) saved.",
    cp_id_invalid_format="❌ Invalid format. Provide at least 2 tokens: `slug username [sudo_password]`.",
    cp_id_deleted="🗑 Profile `{slug}` deleted.",
    cp_batch_pick_id_title="➕ Batch Import Hosts",
    cp_batch_no_identities="Create at least one SSH profile first, then import servers.",
    cp_batch_input_prompt=(
        "Selected profile: `{slug}` (`{username}`).\n\n"
        "Send servers (one per line):\n"
        "`alias hostname [port] [jump_host]`\n\n"
        "Example:\n"
        "`pve-media 192.168.10.50`\n"
        "`bigcomp 192.168.1.100 22 b650mt`"
    ),
    cp_batch_probing_status="⏳ Concurrently probing SSH reachability, privileges, and RTK for `{count}` hosts...",
    cp_batch_receipt_title="📋 Host Import Receipt",
    cp_batch_row_ok="- ✅ `{alias}` (`{target}`) — `{priv}` · `{arch}` · RTK: {rtk}",
    cp_batch_row_auth_fail="- 🔑 `{alias}` (`{target}`) — key not authorized (`ssh-copy-id -i ~/.ssh/id_ed25519.pub -p {port} {user}@{host}`)",
    cp_batch_row_unreachable="- ❌ `{alias}` (`{target}`) — `{detail}`",
    cp_batch_invalid_input="❌ No valid host lines found. Format: `alias hostname [port] [jump_host]`.",
)
