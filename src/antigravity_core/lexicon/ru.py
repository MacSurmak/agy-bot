# ==============================================================================
# STRICT ARCHITECTURAL CONSTITUTION: UI LEXICON SINGLE SOURCE OF TRUTH (SSOT)
# All Russian user-facing strings, templates, and button captions live here.
# Hardcoding any user-visible string outside `lexicon/` is strictly prohibited.
# ==============================================================================

from typing import Final

from antigravity_core.lexicon.schema import UiLexicon

RU_LEXICON: Final[UiLexicon] = UiLexicon(
    language_self_name="🇷🇺 Русский",
    # Topic Header Card
    topic_card_session_with_stats="`{conv_short}...` ({turns_count} ход., {tok_k:.1f}k ток.)",
    topic_card_session_uuid_only="`{conv_short}...`",
    topic_card_session_clean="🆕 Чистая сессия (0 токенов)",
    topic_card_effort_suffix=" (Effort: `{effort}`)",
    topic_card_mode_full_access="⚡ Полный доступ (`accept-edits`)",
    topic_card_mode_read_only="🛡 Только чтение (`plan`)",
    topic_card_worker_warm="🟢 Прогрет в RAM (TTL: {ttl_min} мин)",
    topic_card_worker_cold="⚪ Холодный (старт по сообщению, TTL: {ttl_min} мин)",
    topic_card_template=(
        "### {title}\n\n"
        "| Параметр | Значение |\n"
        "| :--- | :--- |\n"
        "| Сессия | {session_str} |\n"
        "| Модель | `{model_slug}`{effort_str} |\n"
        "| Аккаунт | `{email_label}` |\n"
        "| Доступ | {mode_str} · {sudo_str} |\n"
        "| Воркер | {worker_str} |"
    ),
    # New Session Divider
    new_session_mode_full_access="Полный доступ (Запись)",
    new_session_mode_read_only="Только чтение (Plan)",
    new_session_divider_template=(
        "══════════════════════════════════════════\n"
        "🆕 **НОВАЯ ЧИСТАЯ СЕССИЯ (Контекст: 0 токенов)**\n"
        "📂 **Папка:** `{workspace_path}`\n"
        "🧠 **Модель:** `{model_slug}` | 🛡 **Режим:** `{mode_label}`\n"
        "══════════════════════════════════════════"
    ),
    # Live Turn Progress & Permanent Execution Trace
    live_progress_header=(
        "⚙️ **Выполнение хода** (`{model_slug}` | `{account_slug}` | `{elapsed_sec:.1f}с`)"
    ),
    trace_completed_header=(
        "🛠 **Журнал выполнения хода** (`{model_slug}` | `{account_slug}` | `{elapsed_sec:.1f}с` | шагов: `{steps_count}`)"
    ),
    trace_page_continuation_header="🛠 Журнал выполнения хода (стр. {page_num})",
    trace_active_page_suffix="{header} [стр. {page_num}]",
    trace_tool_part_suffix=" [часть {part}/{total}]",
    trace_hidden_lines_marker="... [+{count} стр.] ...",
    trace_hidden_chars_marker="... [+{count} симв.] ...",
    live_progress_subagents_header="🤖 **Субагенты:**",
    live_progress_subagent_item="• `{role}` (`{type_name}` — `{conv_short}`)",
    live_progress_tools_header="🔧 **Инструменты и действия:**",
    live_progress_tool_done_icon="✅",
    live_progress_tool_active_icon="⏳",
    live_progress_tool_duration_suffix=" ({duration:.2f}с)",
    live_progress_tool_hint_suffix=" → `{hint}`",
    live_progress_tool_item="{icon} **#{step_index}** `{tool_name}`{dur}{hint}",
    trace_tool_params_label="📥 Параметры:",
    trace_tool_output_label="📤 Вывод:",
    trace_thinking_header="💭 **Мысли агента (Thinking):**",
    live_progress_thinking="💭 **Мысли:**\n{snippet}",
    live_progress_draft="📝 **Черновик ответа:**\n{preview}",
    # Turn & Pagination Footers
    turn_footer_stats=(
        "⏱ {duration:.1f}с  │  📊 +{tok_k:.1f}k ток (сессия: {cum_k:.1f}k, кэш: {cache_k:.1f}k)  │  "
        "🧠 {model_slug}  │  👤 {account_slug}"
    ),
    turn_footer_failover=(
        "\n🔄 *Авто-переключение аккаунта:* `{from_slug}` ➔ `{to_slug}` (исчерпан порог квоты)"
    ),
    turn_footer_error_status="\n⚠️ **Статус `{status}`:** `{error}`",
    response_chunk_bar="📄 Часть {idx} из {total}",
    sched_footer_bar="⏰ Запланированная задача  │  🧠 {model_slug}  │  👤 {account_slug}",
    sensor_footer_bar="📡 Датчик: {sensor_name}  │  🧠 {model_slug}  │  👤 {account_slug}",
    wake_badge_timer="⏰ Таймер",
    wake_badge_sensor="📡 Датчик: {sensor_name}",
    # Control Panel Dashboard
    dashboard_header="### Панель управления Antigravity Core",
    dashboard_worker_running_badge="🔥 В РАБОТЕ",
    dashboard_worker_warm_badge="🟢 ПРОГРЕТ",
    dashboard_worker_item="- Топик `{topic_id}`: {state_badge} (`{model_slug}` на `{account_slug}`)",
    dashboard_accounts_header="\n### 👤 Аккаунты Google AI Pro и Квоты\n",
    dashboard_accounts_empty=(
        "- ⚠️ Нет зарегистрированных аккаунтов. Нажмите **🔑 Авторизовать / Добавить аккаунт**."
    ),
    dashboard_account_default_badge="⭐",
    dashboard_account_enabled_icon="🟢",
    dashboard_account_disabled_icon="🔴",
    dashboard_account_quota_unprobed="не проверено",
    dashboard_account_quota_probed="`{min_pct}%`",
    dashboard_account_backup_ok="🔒 OK",
    dashboard_account_backup_missing="⚠️ Нет",
    dashboard_account_item="- {status_badge} `{email_label}` {default_badge} — {quota_str} · {backup_badge}",
    dashboard_hosts_header="\n### 💻 Удалённые серверы и ключи SSH\n",
    dashboard_hosts_empty=(
        "- Пока нет сохранённых серверов (подключитесь к любому `user@host` в рабочем топике)."
    ),
    dashboard_host_mounted_badge="🟢 OK",
    dashboard_host_unmounted_badge="🔑 Вход",
    dashboard_host_item="- `{alias}` (`{ssh_user}@{hostname_or_ip}:{ssh_port}`) [{m_badge}]",
    dashboard_tasks_header="\n### ⏰ Активные задачи планировщика: `{count}`\n",
    dashboard_task_item="- `{short_id}` [Топик `{topic_id}`] `{schedule_kind}` `{trigger_spec}` ({notify_policy})",
    dashboard_sensors_header="\n### 📡 Активные датчики: `{count}`\n",
    dashboard_sensor_item="- `{short_id}` [Топик `{topic_id}`] **{name}** (`{sensor_kind}` · `{condition}` · {mode_tag})",
    dashboard_settings_summary="По умолчанию: язык {ui_language} · модель {default_model} · режим {default_execution_mode}",
    dashboard_accounts_table_header=(
        "| Группа | 5-часовой | Недельный |\n"
        "| :--- | :--- | :--- |"
    ),
    dashboard_hosts_table_header=(
        "| Сервер | SSH | Статус |\n"
        "| :--- | :--- | :---: |"
    ),
    quota_5h_label="**5ч:** {bar}",
    quota_weekly_label="**Нед:** {bar}",
    quota_gemini_prefix="    ├─ 🧠 **Gemini:** ",
    quota_claude_prefix="    └─ 🤖 **Claude/3P:** ",
    quota_reset_days_hours=" (↻ {days}д {hours}ч)",
    quota_reset_hours_mins=" (↻ {hours}ч {mins}м)",
    quota_reset_mins=" (↻ {mins}м)",
    # Workspace directory picker labels
    workspace_dir_root_label="📁 Корень рабочих папок",
    workspace_dir_local_label="📂 local/{name}",
    workspace_dir_remote_label="🌐 remote/{name}",
    # Inline Keyboards
    btn_cp_refresh="🔄 Обновить",
    btn_cp_probe_quotas="📊 Квоты",
    btn_cp_new_topic="➕ Новый топик",
    btn_cp_auth_menu="👤 Аккаунты",
    btn_cp_switch_default_acc="🔀 Основной аккаунт",
    btn_cp_remount_hosts="🖥 Серверы",
    btn_cp_tasks_menu="⏰ Задачи",
    btn_cp_settings_menu="⚙️ Настройки",
    btn_cp_show_ssh_key="🗝 SSH-ключ",
    btn_cp_create_invite="🎟 Инвайт",
    cp_ssh_key_card=(
        "🔑 **Публичный SSH-ключ контейнера Antigravity Core**\n\n"
        "Выполните эту команду на целевом сервере (например, на мастере `labcomp` или `work`), "
        "чтобы разрешить боту беспарольный вход:\n"
        "```bash\n"
        'mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo "{pub_key}" >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys\n'
        "```\n"
        "После добавления ключа на мастер-узел агент сможет сам раскатывать его на внутренние ноды кластера и подключать их через `ProxyJump`!"
    ),
    btn_cp_reauth_account="🔑 Авторизовать {slug} ({email_label})",
    btn_cp_open_oauth_url="🔗 Открыть страницу входа Google",
    btn_cp_register_new_acc="➕ Зарегистрировать новый профиль",
    btn_cp_back_to_dashboard="⬅️ Назад к дашборду",
    btn_cp_default_acc_item="{mark}{email_label}",
    btn_cp_cancel_task_item="🗑 Таймер {short_id} (Топик {topic_id}: {trigger_spec})",
    btn_cp_cancel_sensor_item="🗑 Датчик {short_id}: {name} (Топик {topic_id})",
    btn_cp_edit_setting_item="✏️ Изменить {key}",
    btn_cp_set_language="🌐 Язык интерфейса",
    btn_cp_set_model="🧠 Модель по умолчанию",
    btn_cp_set_mode="🛡 Режим прав по умолчанию",
    setting_label_ui_language="🌐 Язык интерфейса",
    setting_label_default_model="🧠 Модель по умолчанию",
    setting_label_default_mode="🛡 Режим прав по умолчанию",
    cp_select_language_prompt="🌐 Выберите язык интерфейса",
    cp_select_mode_prompt="🛡 Выберите режим прав по умолчанию",
    mode_option_full_access="⚡ Полный доступ (Чтение и Запись)",
    mode_option_read_only="🛡 Только чтение (Режим Plan)",
    cp_toast_sensor_canceled="Датчик отключен.",
    btn_ws_new_session="🔄 Новая сессия",
    btn_ws_past_sessions="📜 История",
    btn_ws_mode_full_to_plan="🛡 Запись → Plan",
    btn_ws_mode_plan_to_full="⚡ Plan → Запись",
    btn_ws_models="🧠 Модель",
    btn_ws_workspace="📂 Папка",
    btn_ws_switch_account="👤 Аккаунт",
    btn_ws_archive_topic="🗄 В архив",
    btn_ws_stop_turn="⏹ Остановить ход (/cancel)",
    btn_ws_fresh_session="🔄 С чистого листа",
    btn_ws_resp_to_plan="🛡 В режим Plan (Чтение)",
    btn_ws_resp_to_write="⚡ Разрешить запись",
    btn_ws_effort_item="Effort: {effort}",
    btn_ws_close_submenu="⬅️ Закрыть",
    btn_ws_session_history_item="{mark}{short_id}... ({turns_count} ход., {tok_k:.1f}k ток.)",
    btn_ws_account_picker_item="{mark}{email_label}",
    # Control Panel Interactive Messages & Toasts
    cp_reserved_notice=(
        "ℹ️ Топик **#Control-Panel** предназначен исключительно для управления системой.\n"
        "Используйте кнопки на закрепленном дашборде или отправьте `/panel` для обновления."
    ),
    cp_toast_probing_quotas="Запрашиваю актуальные квоты по всем аккаунтам...",
    cp_auth_menu_prompt=(
        "🔑 **Управление аккаунтами Google AI Pro**\n"
        "Выберите существующий профиль для повторной OAuth-авторизации (Remote SSH Flow) "
        "или создайте новый изолированный D-Bus/Keyring профиль:"
    ),
    cp_register_new_acc_prompt=(
        "➕ **Добавление Google-аккаунта**\n"
        "Нажмите **➕ Добавить аккаунт**, чтобы пройти OAuth-авторизацию по email."
    ),
    cp_toast_launching_oauth="Запускаю agy login (Remote SSH OAuth Flow)...",
    cp_oauth_start_failed="❌ Не удалось запустить OAuth-авторизацию для `{slug}`:\n`{error}`",
    cp_oauth_instructions=(
        "🔐 **OAuth-авторизация профиля `{slug}` ({email_label})**\n\n"
        "1. Нажмите кнопку ниже или скопируйте ссылку в браузер:\n`{auth_url}`\n\n"
        "2. Войдите в аккаунт `{email_label}`, скопируйте одноразовый код подтверждения "
        "и **отправьте его следующим сообщением в этот топик**."
    ),
    cp_switch_default_acc_prompt="🔀 **Выберите основной Google-аккаунт для новых топиков:**",
    cp_toast_default_acc_updated="Основной аккаунт обновлен.",
    cp_toast_remounting_hosts="Проверяю и монтирую удаленные хосты SSHFS...",
    cp_remount_failed="❌ Ошибка монтирования SSHFS для `{alias}`: `{error}`",
    cp_new_topic_prompt=(
        "➕ **Создание нового рабочего топика**\n"
        "Ответьте сообщением в формате:\n`<Название топика> | <Путь к папке> | <PERMANENT или TASK>`\n"
        "Пример:\n`🚀 Проект Альфа | {workspaces_root_dir}/alpha | TASK`"
    ),
    cp_tasks_menu_prompt="⏰ **Активные задачи планировщика ({count}):**\nНажмите на задачу для отмены:",
    cp_tasks_menu_updated="⏰ **Активные задачи планировщика ({count}):**",
    cp_toast_task_canceled="Задача отменена.",
    cp_settings_menu_header="⚙️ Настройки по умолчанию",
    cp_settings_menu_item="- **{description}:** `{value_json}`",
    cp_edit_setting_prompt=(
        "✏️ **Изменение параметра `{key}`**\n"
        'Отправьте новое значение (например: `"ru"`, `"en"`, `"gemini-4-argon-high"`, `900`, `1.8`).'
    ),
    cp_invite_generated_msg=(
        "🎟 **Одноразовый инвайт-токен создан (действует 24 часа):**\n"
        "Попросите пользователя отправить в супергруппу команду:\n"
        "`/redeem {token}`"
    ),
    cp_toast_invite_generated="Инвайт-токен создан.",
    cp_new_acc_invalid_format="❌ Укажите корректный email Google-аккаунта.",
    cp_new_acc_created=(
        "✅ Изолированный профиль D-Bus/Keyring `{slug}` создан и разблокирован.\n"
        "Теперь откройте **[🔑 Авторизовать / Добавить аккаунт]** для входа в Google."
    ),
    cp_oauth_success=(
        "✅ **OAuth-авторизация профиля `{slug}` успешно завершена!**\n"
        "Токен сохранен в изолированный `gnome-keyring` и зашифрован в PostgreSQL 18 ключом `Fernet`."
    ),
    cp_oauth_failed="❌ **Ошибка верификации OAuth-кода:**\n`{error}`",
    cp_new_topic_default_title="Новый топик",
    cp_new_topic_created="✅ Создан топик форума **{title}** (`topic_id={topic_id}`).",
    cp_new_topic_failed="❌ Не удалось создать топик: `{error}`",
    cp_setting_updated="✅ Параметр `{key}` обновлен: `{value_json}`.",
    cp_setting_update_failed="❌ Ошибка валидации параметра `{key}`:\n`{error}`",
    # Workspace Topic Interactive Messages & Toasts
    ws_auto_topic_title="Новый диалог #{topic_id}",
    ws_folder_confirm_prompt=(
        "📂 **Выбор рабочей папки для топика**\n"
        "По умолчанию назначена папка:\n`{workspace_path}`\n"
        "*(папка будет создана только при подтверждении или первом запросе к агенту)*"
    ),
    ws_custom_dir_prompt=(
        "✏️ **Отправьте следующим сообщением в этот топик полный путь к нужной папке** "
        "(например: `/home/macsurmak/my-project`):"
    ),
    ws_dir_confirmed_msg="✅ Рабочая папка подтверждена и готова: `{workspace_path}`",
    btn_ws_confirm_default_dir="✅ Оставить по умолчанию",
    btn_ws_pick_existing_dir="📂 Выбрать из списка папок",
    btn_ws_enter_custom_dir="✏️ Ввести свой путь",
    ws_turn_stopped_msg="⏹ Выполнение текущего хода остановлено.",
    ws_no_running_turn_msg="ℹ️ В этом топике сейчас нет активного хода.",
    ws_starting_turn_msg="⏳ **Запускаю ход** (`{model_slug}` на `{account_slug}`)...",
    ws_turn_error_msg="❌ **Ошибка выполнения хода:**\n`{error}`",
    ws_empty_response_fallback="*(Ход завершен со статусом `{status}`)*",
    ws_toast_new_session="Начата чистая сессия (0 токенов).",
    ws_toast_mode_switched="Режим переключен: {mode}.",
    ws_toast_turn_canceled="Ход остановлен.",
    ws_toast_topic_archived="Топик отправлен в архив, воркер выгружен.",
    ws_select_past_session_prompt="🕰 **Выберите прошлую сессию для возврата:**",
    ws_session_resumed_msg="✅ Возобновлена сессия `{conversation_id}`.",
    ws_select_model_prompt="🧠 **Выберите модель для топика:**",
    ws_model_updated_msg="✅ Модель изменена на `{model_slug}`.",
    ws_model_unknown_msg=(
        "❌ Модель `{model_slug}` не найдена в `agy models`.\n"
        "Доступные модели: {available_models}"
    ),
    ws_effort_updated_msg="✅ Глубина рассуждений (Effort) изменена на `{effort}`.",
    ws_select_account_prompt="👤 **Выберите Google-аккаунт для этого топика:**",
    ws_account_switched_msg="✅ Google-аккаунт для топика переключен.",
    ws_select_workspace_prompt="📂 **Выберите рабочую директорию топика:**",
    ws_workspace_updated_msg="✅ Рабочая папка изменена на `{workspace_path}`.",
    ws_quota_card_header="📊 Квоты аккаунта {slug} ({email_label})",
    ws_quota_fallback_body="Остаток: `{min_pct}%`",
    ws_quota_error_msg="❌ Ошибка запроса квот: `{error}`",
    # Router Access & Invites
    router_invite_redeemed="✅ Инвайт-токен активирован! Доступ открыт.",
    router_invite_failed="❌ Ошибка активации инвайта: `{error}`",
    router_toast_owner_only="Доступ запрещен: только для владельца.",
    router_toast_access_denied="Доступ запрещен.",
    # Media Service Transfer Messages
    media_downloading_init="📥 Скачиваю `{file_name}` в `{dest_path}`...",
    media_downloading_progress="📥 Скачивание `{file_name}`: **{pct:.1f}%** ({mb_cur:.1f} / {mb_tot:.1f} МБ)",
    media_download_failed="❌ Ошибка скачивания `{file_name}`: `{error}`",
    media_uploading_init="📤 Отправляю `{file_name}` ({size_mb:.2f} МБ)...",
    media_uploading_progress="📤 Отправка `{file_name}`: **{pct:.1f}%** ({mb_cur:.1f} / {mb_tot:.1f} МБ)",
    media_upload_failed="❌ Ошибка отправки `{file_name}`: `{error}`",
    # Batcher, Scheduler & Topic Lifecycle
    batch_attached_files_header="[Прикрепленные файлы сохранены в локальный inbox]:",
    sched_report_header="⏰ **Отчет по запланированной задаче** (`{trigger_spec}`)\n━━━━━━━━━━━━━━━━━━\n",
    sched_report_empty_status="Статус: `{status}`",
    sched_report_failed="❌ **Сбой запланированной задачи** (`{task_id}`):\n`{error}`",
    sensor_reflex_never_report=(
        "⚡ **Сработал авто-рефлекс датчика `{name}`**\n"
        "• **Событие:** `{event_output}`"
    ),
    sensor_reflex_action_line="• **Команда рефлекса (`exit {rc}`):** `{action_command}`",
    sensor_reflex_handled_report=(
        "⚡ **Авто-рефлекс датчика `{name}` успешно отработал (`exit 0`)**\n"
        "• **Выполнено:** `{action_command}`"
    ),
    sensor_trigger_failed="❌ **Ошибка при срабатывании датчика `{name}`:**\n`{error}`",
    topic_archive_prefix="🗄 [Архив] ",
    topic_card_sudo_cb_on="🔓 Полный карт-бланш (автономно 24/7)",
    topic_card_sudo_cb_off="🔒 По запросу (с кнопкой подтверждения)",
    btn_ws_sudo_cb_on_to_off="🔓 Sudo: Карт-бланш → По запросу",
    btn_ws_sudo_cb_off_to_on="🔐 Sudo: По запросу → Карт-бланш",
    ws_toast_sudo_cb_on="Включен полный карт-бланш Sudo для этого топика.",
    ws_toast_sudo_cb_off="Карт-бланш Sudo выключен (подтверждение по кнопке).",
    ssh_password_prompt_card=(
        "🔑 **Первый вход на сервер `{target}`**\n"
        "Отправьте пароль для `{target}` следующим сообщением в этот топик.\n"
        "• Сообщение будет **мгновенно удалено** из чата (в обход ИИ).\n"
        "• Пароль зашифруется в БД (`Fernet`), а на сервер автоматически пропишется SSH-ключ."
    ),
    ssh_password_accepted_card=(
        "✅ **Пароль для `{target}` получен и зашифрован!**\n"
        "Сообщение удалено из чата, прописываю SSH-ключ и продолжаю выполнение..."
    ),
    sudo_approval_prompt_card=(
        "🛡 **Запрос привилегий `sudo` на `{target}`**\n"
        "• **Действие:** {action_summary}\n"
        "```\n{preview}\n```"
    ),
    btn_sudo_approve_once="✅ Разрешить (sudo)",
    btn_sudo_grant_carte_blanche="🔓 Дать полный карт-бланш",
    btn_sudo_reject="❌ Отклонить",
    sudo_approved_status="✅ **Одобрено разово:** `{action_summary}` на `{target}`.",
    sudo_carte_blanche_status=(
        "🔓 **Одобрено + включен полный карт-бланш Sudo** для этого топика (`{target}`)."
    ),
    sudo_rejected_status="❌ **Отклонено пользователем:** `{action_summary}` на `{target}`.",
    cp_toast_oauth_canceled="Авторизация отменена.",
    cp_toast_logging_out_account="Выполняю выход из аккаунта и удаление профиля...",
    cp_toast_cred_reset="Пароль для {cred_key} сброшен.",
    cp_toast_host_deleted="Хост {alias} удалён из картотеки.",
    cp_oauth_preparing_card=(
        "⏳ **Подготовка сессии Google OAuth (`{slug}`)**...\n"
        "Запускаю изолированный процесс `agy` и получаю ссылку авторизации..."
    ),
    btn_cp_cancel_short="❌ Отмена",
    btn_cp_cancel_oauth="❌ Отменить вход",
    cp_oauth_failed_banner="❌ **Ошибка авторизации:**\n`{error}`\n\n",
    cp_oauth_success_banner="✅ **Аккаунт `{email_label}` успешно авторизован!**\n\n",
    cp_accounts_hub_title="🔑 Управление аккаунтами Google AI Pro",
    cp_accounts_hub_subtitle="Выберите аккаунт для управления или добавьте новый:",
    cp_accounts_hub_empty_hint="\n⚠️ Нет подключенных аккаунтов. Нажмите **➕ Добавить аккаунт**.",
    btn_cp_add_account="➕ Добавить аккаунт",
    cp_acc_role_default="⭐ **Основной аккаунт**",
    cp_acc_role_secondary="👤 Дополнительный аккаунт",
    cp_acc_status_authed="🟢 Авторизован (Fernet Backup OK)",
    cp_acc_status_needs_login="⚠️ Требуется вход",
    cp_acc_quota_line="\n📊 **Остаток квоты:** `{min_pct}%`",
    cp_acc_card_header="👤 Аккаунт: {email_label}",
    cp_acc_card_profile_line="- **Профиль:** `{slug}` ({role_label})",
    cp_acc_card_status_line="- **Статус:** {status_label}{quota_line}",
    btn_cp_make_default_acc="⭐ Сделать основным",
    btn_cp_reauth_oauth="🔄 Переавторизовать (OAuth)",
    btn_cp_delete_acc="🗑 Удалить аккаунт",
    btn_cp_back_to_accounts="⬅️ Назад к аккаунтам",
    cp_hosts_menu_title="🖥 Серверы инфраструктуры",
    cp_hosts_menu_subtitle="Выберите сервер для управления ключами, паролем и предустановкой софта:",
    cp_hosts_menu_empty="- Серверов пока нет. Зарегистрируйте хост или обратитесь к `user@host`.",
    cp_host_key_ok_badge="🟢 Ключ OK",
    cp_host_key_authed_badge="🔑 Авторизован",
    cp_host_key_missing_badge="⚠️ Нет ключа",
    cp_host_sudo_saved_badge="🔒 Sudo сохранён",
    cp_host_sudo_missing_badge="⚠️ Без sudo",
    btn_cp_reset_host_pass="🔑 Сбросить пароль",
    btn_cp_delete_host="🗑 Удалить сервер",
    btn_cp_host_tools="🛠 Софт: {alias}",
    cp_host_tools_title="🖥 Сервер: {alias}",
    cp_host_tools_body=(
        "- **Адрес:** `{target}`\n\n"
        "| Инструмент | Назначение | Статус |\n"
        "| :--- | :--- | :---: |\n"
        "| `rtk` | Сжатие вывода CLI | {rtk} |\n"
        "| `rg` | Поиск по коду (ripgrep) | {rg} |\n"
        "| `fd` | Поиск файлов (fd-find) | {fd} |\n"
        "| `tree` | Дерево каталогов | {tree} |\n"
        "| `code-review-graph` | Граф зависимостей | {crg} |"
        "{status_line}"
    ),
    btn_cp_host_inst_all="⚡ Установить весь софт",
    btn_cp_host_inst_rtk="📦 rtk",
    btn_cp_host_inst_nav="🌳 rg + fd + tree",
    btn_cp_host_inst_crg="🕸 code-review-graph",
    btn_cp_host_sync_passport="🔄 Паспорт",
    btn_cp_host_back_hosts="⬅️ Назад к серверам",
    btn_cp_host_done_onboarding="✅ Завершить онбординг",
    cp_toast_host_probing="Проверяю установленный софт...",
    cp_toast_host_installing="Устанавливаю софт на сервер...",
    cp_toast_host_sync_done="Паспорт хоста обновлён.",
    cp_host_tools_install_ok="\n✅ **Готово:** {detail}",
    cp_host_tools_install_fail="\n⚠️ **Ошибка установки:** {detail}",
    cp_host_tools_onboarding_done="✅ **Онбординг хоста `{alias}` завершён.** Паспорт синхронизирован и готов для агента.",
    btn_cp_open_topic="💬 Открыть топик",
    cp_topic_created_link_msg="✅ Создан новый диалог: **{title}**",
    btn_ws_ssh_key_only="🔑 Только по ключу (показать SSH-ключ)",
    btn_ws_ssh_key_ready="✅ Ключ добавлен, продолжить",
    ws_ssh_key_only_card=(
        "🔑 **Добавьте публичный SSH-ключ на `{target}`:**\n\n"
        "```bash\n"
        'mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo "{pub_key}" >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys\n'
        "```\n\n"
        "После добавления нажмите кнопку ниже:"
    ),
    ws_ssh_key_ready_ack="🔑 Проверяю подключение по SSH-ключу к `{target}`...",
    ws_select_model_group_prompt="🧠 **Выберите семейство моделей** (активна: `{current_model}`):",
    ws_select_model_variant_prompt="🧠 **Выберите вариант модели `{family}`:**",
    btn_ws_model_group_item="{mark}🧠 {family} ({count})",
    btn_ws_back_to_model_groups="⬅️ К семействам моделей",
    btn_ws_back_to_topic_card="⬅️ Назад к паспорту топика",
    ws_staged_media_card=(
        "📎 **Прикреплено файлов к следующему запросу: `{count}`**\n"
        "{files_list}\n\n"
        "✍️ *Отправьте текстовое сообщение (оно автоматически объединится с файлами) или выберите действие:*"
    ),
    btn_ws_flush_staged_media="▶️ Запустить без текста",
    btn_ws_clear_staged_media="🗑 Отменить файлы",
    ws_toast_staged_media_cleared="Прикрепленные файлы отменены.",
    ws_staged_media_default_prompt="Проанализируй прикрепленные файлы.",
    cp_accounts_hub_footer="👤 Аккаунтов: {count} | Google AI Pro",
    cp_hosts_hub_footer="🖥 Серверов: {total} | 📄 {page}/{total_pages}",
    trace_live_footer="⏱ {elapsed_sec:.1f}с | {static_footer}",
    trace_final_footer="⏱ {duration_sec:.1f}с | ⚙ шагов: {steps_count} | {static_footer}",
    dashboard_stats_table_header="| Воркеры | Серверы | Задачи | Сенсоры |",
    dashboard_stats_table_row="| `{warm_count}` RAM · `{running_count}` раб. | 🟢 `{online_hosts}/{total_hosts}` | `{tasks_count}` | `{sensors_count}` |",
    cp_host_card_body=(
        "- **Адрес:** `{target}`\n"
        "- **Права:** `{privilege_mode}` | **Sudo:** {sudo_badge}\n"
        "- **Архитектура:** `{arch}` | **RTK ({rtk_policy}):** {rtk_badge}"
        "{status_line}"
    ),
    cp_host_rtk_installed="✅ v{version}",
    cp_host_rtk_disabled="⏸ отключён",
    cp_host_rtk_missing="❌ не установлен",
    cp_host_sudo_auto_badge="✅ авто",
    cp_host_sudo_prompt_badge="🛡 по кнопке",
    btn_cp_host_probe_rtk="🔄 Проверить и обновить RTK",
    btn_cp_host_sudo_toggle="🛡 Sudo: {sudo_badge}",
    btn_cp_host_rtk_toggle="📦 RTK: {rtk_policy}",
    btn_cp_hosts_update_rtk_all="🔄 Обновить RTK на всех хостах",
    cp_toast_rtk_batch_started="⏳ Проверяю и обновляю RTK на всех хостах...",
    cp_rtk_batch_summary="✅ **Пакетное обновление RTK завершено:** проверено `{checked}`, обновлено `{updated}`.",
    btn_cp_ssh_identities="👤 Профили SSH",
    btn_cp_hosts_batch_add="➕ Добавить хосты",
    cp_id_menu_title="👤 Профили SSH (Identities)",
    cp_id_menu_empty="Нет сохранённых SSH-профилей. Создайте профиль, чтобы массово подключать серверы.",
    cp_id_row_line="- `{slug}` → `{username}` | sudo: {sudo_state}",
    cp_id_sudo_set="🔐 задан",
    cp_id_sudo_unset="—",
    btn_cp_id_add="➕ Новый профиль SSH",
    btn_cp_id_delete="🗑 {slug}",
    cp_id_add_prompt=(
        "Отправьте одной строкой: `slug username [sudo_password]`\n\n"
        "Пример: `homelab macsurmak` или `homelab macsurmak MySecretPass`\n"
        "🔒 *Ваше сообщение будет автоматически удалено из чата сразу после обработки.*"
    ),
    cp_id_saved_ok="✅ SSH-профиль `{slug}` (`{username}`) сохранён.",
    cp_id_invalid_format="❌ Неверный формат. Укажите минимум 2 слова: `slug username [sudo_password]`.",
    cp_id_deleted="🗑 Профиль `{slug}` удалён.",
    cp_batch_pick_id_title="➕ Массовое добавление хостов",
    cp_batch_no_identities="Сначала создайте хотя бы один профиль SSH, затем добавляйте серверы.",
    cp_batch_input_prompt=(
        "Выбран профиль: `{slug}` (`{username}`).\n\n"
        "Отправьте список серверов (по одному на строку):\n"
        "`alias hostname [port] [jump_host]`\n\n"
        "Пример:\n"
        "`pve-media 192.168.10.50`\n"
        "`bigcomp 192.168.1.100 22 b650mt`"
    ),
    cp_batch_probing_status="⏳ Параллельно проверяю SSH-доступность, права и RTK для `{count}` хостов...",
    cp_batch_receipt_title="📋 Квитанция импорта хостов",
    cp_batch_row_ok="- ✅ `{alias}` (`{target}`) — `{priv}` · `{arch}` · RTK: {rtk}",
    cp_batch_row_auth_fail="- 🔑 `{alias}` (`{target}`) — ключ не авторизован (`ssh-copy-id -i ~/.ssh/id_ed25519.pub -p {port} {user}@{host}`)",
    cp_batch_row_unreachable="- ❌ `{alias}` (`{target}`) — `{detail}`",
    cp_batch_invalid_input="❌ Не найдено корректных строк. Формат: `alias hostname [port] [jump_host]`.",
)
