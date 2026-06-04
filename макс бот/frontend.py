# frontend.py
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Главное меню (строго по ТЗ)
def get_main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Наши курсы"), KeyboardButton(text="💰 Цены и акции")],
            [KeyboardButton(text="📞 Связаться с менеджером"), KeyboardButton(text="🌐 Наш сайт")],
            [KeyboardButton(text="🗓 Записаться на пробный урок"), KeyboardButton(text="❓ Частые вопросы (FAQ)")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите интересующий раздел"
    )

def get_reg_target_markup():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="👶 Записать ребенка", callback_data="reg_target_child"))
    builder.add(InlineKeyboardButton(text="🙋 Записать себя (от 14 лет)", callback_data="reg_target_self"))
    builder.add(InlineKeyboardButton(text="❌ Отменить запись", callback_data="cancel_reg"))
    builder.adjust(1)
    return builder.as_markup()

def get_categories_markup(categories):
    builder = InlineKeyboardBuilder()
    for cat_id, cat_name in categories:
        builder.add(InlineKeyboardButton(text=f"▪️ {cat_name}", callback_data=f"cat_{cat_id}"))
    builder.adjust(1)
    return builder.as_markup()

def get_courses_markup(courses, category_id):
    builder = InlineKeyboardBuilder()
    for course_id, course_name, _ in courses:
        builder.add(InlineKeyboardButton(text=f"🎓 {course_name}", callback_data=f"course_{course_id}"))
    builder.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="back_categories"))
    builder.adjust(1)
    return builder.as_markup()

def get_course_detail_markup(course_id, category_id):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🗓 Записаться на этот курс", callback_data=f"apply_course_{course_id}"))
    builder.add(InlineKeyboardButton(text="⬅️ К списку курсов", callback_data=f"cat_{category_id}"))
    builder.adjust(1)
    return builder.as_markup()

def get_faq_markup(faq_list):
    builder = InlineKeyboardBuilder()
    for faq_id, question, _ in faq_list:
        builder.add(InlineKeyboardButton(text=f"❓ {question}", callback_data=f"faq_{faq_id}"))
    builder.adjust(1)
    return builder.as_markup()

def get_back_faq_markup():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="⬅️ К списку вопросов", callback_data="back_faq"))
    return builder.as_markup()

def get_site_link_markup():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🌐 Перейти на сайт Майнд Про", url="https://mindpro-school.ru"))
    return builder.as_markup()

def get_cancel_registration_markup():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="❌ Отменить запись", callback_data="cancel_reg"))
    return builder.as_markup()

# Меню проверки и редактирования перед отправкой
def get_reg_confirm_markup():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="✅ Всё верно, отправить заявку!", callback_data="reg_confirm_send"))
    builder.add(InlineKeyboardButton(text="✏️ Изменить имя / возраст", callback_data="reg_edit_student"))
    builder.add(InlineKeyboardButton(text="✏️ Изменить контакты", callback_data="reg_edit_contacts"))
    builder.add(InlineKeyboardButton(text="✏️ Изменить время звонка", callback_data="reg_edit_time"))
    builder.add(InlineKeyboardButton(text="❌ Отменить запись", callback_data="cancel_reg"))
    builder.adjust(1)
    return builder.as_markup()

# --- КЛАВИАТУРЫ АДМИНА ---
def get_admin_main_menu(bot_status):
    builder = InlineKeyboardBuilder()
    status_indicator = "🟢 Активен" if bot_status == "ON" else "🔴 ВЫКЛЮЧЕН"
    builder.add(InlineKeyboardButton(text=f"Бот сейчас: {status_indicator}", callback_data="admin_toggle_status"))
    builder.add(InlineKeyboardButton(text="📦 Управление заявками", callback_data="admin_apps"))
    builder.add(InlineKeyboardButton(text="✏️ Редактировать Цены и Акции", callback_data="admin_edit_prices"))
    builder.add(InlineKeyboardButton(text="✏️ Редактировать FAQ", callback_data="admin_edit_faq"))
    builder.adjust(1)
    return builder.as_markup()

def get_admin_apps_markup(apps):
    builder = InlineKeyboardBuilder()
    for app_id, child_info, parent_info, status, course_name in apps:
        course_label = course_name if course_name else "Пробный урок"
        text = f"#{app_id} | {child_info} | {course_label} [{status}]"
        builder.add(InlineKeyboardButton(text=text, callback_data=f"admin_view_app_{app_id}"))
    builder.add(InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_home"))
    builder.adjust(1)
    return builder.as_markup()

def get_admin_app_detail_markup(app_id):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🟡 В работу", callback_data=f"admin_status_work_{app_id}"))
    builder.add(InlineKeyboardButton(text="🟢 Обработано", callback_data=f"admin_status_done_{app_id}"))
    builder.add(InlineKeyboardButton(text="❌ Удалить заявку", callback_data=f"admin_app_delete_{app_id}"))
    builder.add(InlineKeyboardButton(text="⬅️ К списку заявок", callback_data="admin_apps"))
    builder.adjust(2)
    return builder.as_markup()

def get_admin_faq_edit_list(faq_list):
    builder = InlineKeyboardBuilder()
    for faq_id, question, _ in faq_list:
        builder.add(InlineKeyboardButton(text=f"✏️ {question}", callback_data=f"admin_faq_select_{faq_id}"))
    builder.add(InlineKeyboardButton(text="⬅️ В админку", callback_data="admin_home"))
    builder.adjust(1)
    return builder.as_markup()