# backend2.py
import re
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
import database as db
import frontend as fe

router = Router()
logger = logging.getLogger(__name__)


# Состояния записи (разветвленные под Ребенка и Себя)
class RegistrationStates(StatesGroup):
    waiting_for_target = State()  # Выбор: Ребенок или Подросток
    # Сценарий Ребенок:
    waiting_for_child_info = State()# backend2.py
import re
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
import database as db
import frontend as fe

router = Router()
logger = logging.getLogger(__name__)

# Состояния записи (разветвленные под Ребенка и Себя, добавлены состояния редактирования)
class RegistrationStates(StatesGroup):
    waiting_for_target = State() # Выбор: Ребенок или Подросток
    # Сценарий Ребенок:
    waiting_for_child_info = State()
    waiting_for_parent_info = State()
    # Сценарий Себя:
    waiting_for_self_info = State()
    waiting_for_self_phone = State()
    # Общие шаги:
    waiting_for_course_selection = State()
    waiting_for_call_time = State()
    # Подтверждение и редактирование:
    waiting_for_confirmation = State()
    waiting_for_edit_student = State()
    waiting_for_edit_contacts = State()
    waiting_for_edit_time = State()

# Состояния админа
class AdminStates(StatesGroup):
    waiting_for_edit_prices = State()
    waiting_for_faq_text = State()

def validate_phone(text: str) -> bool:
    cleaned = re.sub(r"[ \-\(\)]", "", text)
    pattern = r"^\+?[78]\d{10}$"
    return bool(re.match(pattern, cleaned))

def is_admin(user_id: int) -> bool:
    return user_id in config.ADMIN_IDS

# --- СЦЕНАРИЙ ЗАПИСИ ---
@router.callback_query(F.data == "cancel_reg")
async def cancel_registration(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Запись отменена. Вы можете записаться заново в любое удобное время.")
    await callback.answer()

# Нажатие кнопки в меню
@router.message(F.text == "🗓 Записаться на пробный урок")
async def start_registration_menu(message: Message, state: FSMContext):
    await state.clear()
    await state.update_data(course_id=None)
    await message.answer(
        "🗓 <b>Запись на пробный урок</b>\n\n"
        "Шаг 1 из 5: Кого вы хотите записать на обучение?",
        parse_mode="HTML",
        reply_markup=fe.get_reg_target_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_target)

# Запись с конкретной карточки курса
@router.callback_query(F.data.startswith("apply_course_"))
async def start_registration_course(callback: CallbackQuery, state: FSMContext):
    course_id = int(callback.data.split("_")[2])
    await state.clear()
    await state.update_data(course_id=course_id)

    course_data = db.get_course_details(course_id)
    course_name = course_data[0] if course_data else "выбранный курс"

    await callback.message.answer(
        f"🗓 <b>Запись на курс: {course_name}</b>\n\n"
        "Шаг 1 из 5: Кого вы хотите записать на обучение?",
        parse_mode="HTML",
        reply_markup=fe.get_reg_target_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_target)
    await callback.answer()

# --- ОБРАБОТКА ВЫБОРА КОГО ЗАПИСАТЬ ---
@router.callback_query(RegistrationStates.waiting_for_target, F.data == "reg_target_child")
async def process_target_child(callback: CallbackQuery, state: FSMContext):
    await state.update_data(target="child")
    await callback.message.edit_text(
        "Шаг 2 из 5 (Запись ребенка):\nПожалуйста, введите <b>имя и возраст вашего ребенка</b>\n(например: <i>Александр, 10 лет</i>):",
        parse_mode="HTML",
        reply_markup=fe.get_cancel_registration_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_child_info)
    await callback.answer()

@router.callback_query(RegistrationStates.waiting_for_target, F.data == "reg_target_self")
async def process_target_self(callback: CallbackQuery, state: FSMContext):
    await state.update_data(target="self")
    await callback.message.edit_text(
        "Шаг 2 из 5 (Запись подростка):\nПожалуйста, введите <b>ваше имя и возраст</b>\n(например: <i>Максим, 15 лет</i>):",
        parse_mode="HTML",
        reply_markup=fe.get_cancel_registration_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_self_info)
    await callback.answer()


# --- ВВОД ДАННЫХ УЧЕНИКА ---

# Сценарий: Ребенок
@router.message(RegistrationStates.waiting_for_child_info)
async def process_child_info(message: Message, state: FSMContext):
    text = message.text.strip()
    if len(text) < 3:
        await message.answer("⚠️ Пожалуйста, введите более подробную информацию о ребенке.")
        return
    await state.update_data(child_info=text)
    user_data = await state.get_data()

    if user_data.get('course_id') is None:
        await ask_course_selection(message, state)
    else:
        await ask_parent_info(message, state)

# Сценарий: Подросток (себя)
@router.message(RegistrationStates.waiting_for_self_info)
async def process_self_info(message: Message, state: FSMContext):
    text = message.text.strip()
    if len(text) < 3:
        await message.answer("⚠️ Пожалуйста, введите ваше имя и возраст.")
        return
    await state.update_data(self_info=text)
    user_data = await state.get_data()

    if user_data.get('course_id') is None:
        await ask_course_selection(message, state)
    else:
        await ask_self_phone(message, state)


# --- ОБЩИЙ ВЫБОР КУРСА ---
async def ask_course_selection(message: Message, state: FSMContext):
    categories = db.get_categories()
    builder = InlineKeyboardBuilder()
    for cat_id, cat_name in categories:
        builder.add(InlineKeyboardButton(text=cat_name, callback_data=f"reg_choose_cat_{cat_id}"))
    builder.add(InlineKeyboardButton(text="Без конкретного курса", callback_data="reg_choose_none"))
    builder.add(InlineKeyboardButton(text="❌ Отменить запись", callback_data="cancel_reg"))
    builder.adjust(1)

    await message.answer(
        "Шаг 3 из 5: Выберите <b>желаемое направление обучения</b>:",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_course_selection)

@router.callback_query(RegistrationStates.waiting_for_course_selection, F.data.startswith("reg_choose_cat_"))
async def process_reg_cat_select(callback: CallbackQuery, state: FSMContext):
    cat_id = int(callback.data.split("_")[3])
    courses = db.get_courses_by_category(cat_id)
    if not courses:
        await callback.answer("В этой категории пока нет курсов. Выберите другой вариант.", show_alert=True)
        return

    builder = InlineKeyboardBuilder()
    for course_id, name, _ in courses:
        builder.add(InlineKeyboardButton(text=name, callback_data=f"reg_choose_course_{course_id}"))
    builder.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="reg_back_to_cats"))
    builder.adjust(1)

    await callback.message.edit_text(
        "Шаг 3 из 5: Выберите конкретную <b>учебную программу</b>:",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()

@router.callback_query(RegistrationStates.waiting_for_course_selection, F.data == "reg_back_to_cats")
async def process_reg_back_to_cats(callback: CallbackQuery, state: FSMContext):
    categories = db.get_categories()
    builder = InlineKeyboardBuilder()
    for cat_id, cat_name in categories:
        builder.add(InlineKeyboardButton(text=cat_name, callback_data=f"reg_choose_cat_{cat_id}"))
    builder.add(InlineKeyboardButton(text="Без конкретного курса", callback_data="reg_choose_none"))
    builder.add(InlineKeyboardButton(text="❌ Отменить запись", callback_data="cancel_reg"))
    builder.adjust(1)

    await callback.message.edit_text(
        "Шаг 3 из 5: Выберите <b>желаемое направление обучения</b>:",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()

@router.callback_query(RegistrationStates.waiting_for_course_selection, F.data.startswith("reg_choose_course_"))
async def process_reg_course_select(callback: CallbackQuery, state: FSMContext):
    course_id = int(callback.data.split("_")[3])
    await state.update_data(course_id=course_id)
    await proceed_after_course(callback.message, state)
    await callback.answer()

@router.callback_query(RegistrationStates.waiting_for_course_selection, F.data == "reg_choose_none")
async def process_reg_course_none(callback: CallbackQuery, state: FSMContext):
    await state.update_data(course_id=None)
    await proceed_after_course(callback.message, state)
    await callback.answer()

async def proceed_after_course(message: Message, state: FSMContext):
    user_data = await state.get_data()
    target = user_data.get('target')
    if target == 'child':
        await ask_parent_info(message, state)
    else:
        await ask_self_phone(message, state)


# --- ЗАПРОС КОНТАКТОВ ---

# Для ребенка
async def ask_parent_info(message: Message, state: FSMContext):
    await message.answer(
        "Шаг 4 из 5: Введите <b>имя родителя и контактный телефон</b>\n(например: <i>Ирина, +79991234567</i>):",
        parse_mode="HTML",
        reply_markup=fe.get_cancel_registration_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_parent_info)

# Для себя
async def ask_self_phone(message: Message, state: FSMContext):
    await message.answer(
        "Шаг 4 из 5: Введите <b>ваш контактный номер телефона</b>\n(например: <i>+79991234567</i>):",
        parse_mode="HTML",
        reply_markup=fe.get_cancel_registration_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_self_phone)


# --- ПОЛУЧЕНИЕ И ВАЛИДАЦИЯ КОНТАКТОВ ---

@router.message(RegistrationStates.waiting_for_parent_info)
async def process_parent_info(message: Message, state: FSMContext):
    text = message.text.strip()
    numbers = re.findall(r"\+?[78][\s\-\(\)]?\d{3}[\s\-\(\)]?\d{3}[\s\-\(\)]?\d{2}[\s\-\(\)]?\d{2}", text)
    if not numbers or not validate_phone(numbers[0]):
        await message.answer(
            "⚠️ Пожалуйста, введите ваше имя и телефон в корректном формате.\n"
            "Пример: <code>Ирина, +7 (999) 123-45-67</code>",
            parse_mode="HTML",
            reply_markup=fe.get_cancel_registration_markup()
        )
        return
    await state.update_data(parent_info=text)
    await ask_call_time(message, state)

@router.message(RegistrationStates.waiting_for_self_phone)
async def process_self_phone(message: Message, state: FSMContext):
    text = message.text.strip()
    if not validate_phone(text):
        await message.answer(
            "⚠️ Пожалуйста, введите контактный телефон в корректном формате.\n"
            "Пример: <code>+79991234567</code>",
            parse_mode="HTML",
            reply_markup=fe.get_cancel_registration_markup()
        )
        return
    await state.update_data(self_phone=text)
    await ask_call_time(message, state)


# --- ВЫБОР ВРЕМЕНИ ---
async def ask_call_time(message: Message, state: FSMContext):
    time_builder = InlineKeyboardBuilder()
    time_builder.add(InlineKeyboardButton(text="Утро (9:00-12:00)", callback_data="time_morning"))
    time_builder.add(InlineKeyboardButton(text="Обед (12:00-15:00)", callback_data="time_afternoon"))
    time_builder.add(InlineKeyboardButton(text="Вечер (15:00-18:00)", callback_data="time_evening"))
    time_builder.add(InlineKeyboardButton(text="В любое время", callback_data="time_any"))
    time_builder.adjust(2)

    await message.answer(
        "Шаг 5 из 5: Выберите или напишите текстом <b>удобное время для звонка</b> нашего менеджера (опционально):",
        parse_mode="HTML",
        reply_markup=time_builder.as_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_call_time)

# Обработка кнопок времени звонка
@router.callback_query(RegistrationStates.waiting_for_call_time, F.data.startswith("time_"))
async def process_call_time_button(callback: CallbackQuery, state: FSMContext):
    time_map = {
        "time_morning": "Утро (9:00 - 12:00)",
        "time_afternoon": "Обед (12:00 - 15:00)",
        "time_evening": "Вечер (15:00 - 18:00)",
        "time_any": "В любое рабочее время"
    }
    selected_time = time_map.get(callback.data, "Не указано")
    await state.update_data(call_time=selected_time)
    await show_registration_confirmation(callback, state)
    await callback.answer()

# Ручной ввод времени звонка текстом
@router.message(RegistrationStates.waiting_for_call_time)
async def process_call_time_text(message: Message, state: FSMContext):
    await state.update_data(call_time=message.text.strip())
    await show_registration_confirmation(message, state)


# --- СЦЕНАРИЙ ПРОВЕРКИ И ПОДТВЕРЖДЕНИЯ ДАННЫХ ПЕРЕД ОТПРАВКОЙ ---

async def show_registration_confirmation(message_or_callback, state: FSMContext):
    user_data = await state.get_data()
    target = user_data.get('target')
    course_id = user_data.get('course_id')
    call_time = user_data.get('call_time', 'Не указано')

    course_name = "Пробный урок (без конкретного курса)"
    if course_id:
        course_data = db.get_course_details(course_id)
        if course_data:
            course_name = course_data[0]

    if target == "child":
        child_info = user_data.get('child_info', '')
        parent_info = user_data.get('parent_info', '')
        label_target = "👶 Запись ребенка"
        label_name_age = child_info
        label_contact = parent_info
    else:
        self_info = user_data.get('self_info', '')
        self_phone = user_data.get('self_phone', '')
        label_target = "🙋 Подросток (для себя)"
        label_name_age = self_info
        label_contact = f"Телефон: {self_phone}"

    summary_text = (
        "🔎 <b>Проверьте ваши данные перед отправкой заявки:</b>\n\n"
        f"📌 <b>Тип записи:</b> {label_target}\n"
        f"👤 <b>Имя, возраст:</b> {label_name_age}\n"
        f"📞 <b>Контакты:</b> {label_contact}\n"
        f"⏰ <b>Время звонка:</b> {call_time}\n"
        f"🎓 <b>Выбранный курс:</b> {course_name}\n\n"
        "Если всё заполнено верно, нажмите кнопку <b>«✅ Всё верно, отправить заявку!»</b> ниже.\n"
        "Если хотите что-то изменить, нажмите соответствующую кнопку редактирования."
    )

    await state.set_state(RegistrationStates.waiting_for_confirmation)

    if isinstance(message_or_callback, Message):
        await message_or_callback.answer(text=summary_text, parse_mode="HTML", reply_markup=fe.get_reg_confirm_markup())
    else:
        await message_or_callback.message.answer(text=summary_text, parse_mode="HTML", reply_markup=fe.get_reg_confirm_markup())

# Кнопка подтверждения "Отправить!"
@router.callback_query(RegistrationStates.waiting_for_confirmation, F.data == "reg_confirm_send")
async def process_reg_confirm_send(callback: CallbackQuery, state: FSMContext, bot: Bot):
    user_data = await state.get_data()
    call_time = user_data.get('call_time', 'Не указано')
    await finish_registration(callback.message, state, call_time, bot, callback.from_user.username)
    await callback.answer()

# Кнопка "Изменить имя/возраст"
@router.callback_query(RegistrationStates.waiting_for_confirmation, F.data == "reg_edit_student")
async def process_reg_edit_student(callback: CallbackQuery, state: FSMContext):
    user_data = await state.get_data()
    target = user_data.get('target')

    if target == 'child':
        await callback.message.answer(
            "✏️ Введите новые <b>имя и возраст ребенка</b> (например: <i>Дмитрий, 11 лет</i>):",
            parse_mode="HTML"
        )
    else:
        await callback.message.answer(
            "✏️ Введите ваши новые <b>имя и возраст</b> (например: <i>Никита, 16 лет</i>):",
            parse_mode="HTML"
        )
    await state.set_state(RegistrationStates.waiting_for_edit_student)
    await callback.answer()

@router.message(RegistrationStates.waiting_for_edit_student)
async def save_edited_student(message: Message, state: FSMContext):
    text = message.text.strip()
    if len(text) < 3:
        await message.answer("⚠️ Текст слишком короткий. Попробуйте еще раз.")
        return

    user_data = await state.get_data()
    target = user_data.get('target')

    if target == 'child':
        await state.update_data(child_info=text)
    else:
        await state.update_data(self_info=text)

    await message.answer("✅ Данные ученика изменены!")
    await show_registration_confirmation(message, state)

# Кнопка "Изменить контакты"
@router.callback_query(RegistrationStates.waiting_for_confirmation, F.data == "reg_edit_contacts")
async def process_reg_edit_contacts(callback: CallbackQuery, state: FSMContext):
    user_data = await state.get_data()
    target = user_data.get('target')

    if target == 'child':
        await callback.message.answer(
            "✏️ Введите новые <b>имя родителя и телефон</b>\n(например: <i>Олег, +79997654321</i>):",
            parse_mode="HTML"
        )
    else:
        await callback.message.answer(
            "✏️ Введите ваш новый <b>номер телефона</b>\n(например: <i>+79997654321</i>):",
            parse_mode="HTML"
        )
    await state.set_state(RegistrationStates.waiting_for_edit_contacts)
    await callback.answer()

@router.message(RegistrationStates.waiting_for_edit_contacts)
async def save_edited_contacts(message: Message, state: FSMContext):
    text = message.text.strip()
    user_data = await state.get_data()
    target = user_data.get('target')

    if target == 'child':
        numbers = re.findall(r"\+?[78][\s\-\(\)]?\d{3}[\s\-\(\)]?\d{3}[\s\-\(\)]?\d{2}[\s\-\(\)]?\d{2}", text)
        if not numbers or not validate_phone(numbers[0]):
            await message.answer(
                "⚠️ Пожалуйста, введите имя родителя и телефон корректно.\n"
                "Пример: <code>Олег, +7 (999) 765-43-21</code>",
                parse_mode="HTML"
            )
            return
        await state.update_data(parent_info=text)
    else:
        if not validate_phone(text):
            await message.answer(
                "⚠️ Пожалуйста, введите телефон корректно.\n"
                "Пример: <code>+79997654321</code>",
                parse_mode="HTML"
            )
            return
        await state.update_data(self_phone=text)

    await message.answer("✅ Контактные данные изменены!")
    await show_registration_confirmation(message, state)

# Кнопка "Изменить время звонка"
@router.callback_query(RegistrationStates.waiting_for_confirmation, F.data == "reg_edit_time")
async def process_reg_edit_time(callback: CallbackQuery, state: FSMContext):
    time_builder = InlineKeyboardBuilder()
    time_builder.add(InlineKeyboardButton(text="Утро (9:00-12:00)", callback_data="edit_time_morning"))
    time_builder.add(InlineKeyboardButton(text="Обед (12:00-15:00)", callback_data="edit_time_afternoon"))
    time_builder.add(InlineKeyboardButton(text="Вечер (15:00-18:00)", callback_data="edit_time_evening"))
    time_builder.add(InlineKeyboardButton(text="В любое время", callback_data="edit_time_any"))
    time_builder.adjust(2)

    await callback.message.answer(
        "✏️ Выберите новое удобное <b>время для звонка</b> (или напишите текстом):",
        parse_mode="HTML",
        reply_markup=time_builder.as_markup()
    )
    await state.set_state(RegistrationStates.waiting_for_edit_time)
    await callback.answer()

@router.callback_query(RegistrationStates.waiting_for_edit_time, F.data.startswith("edit_time_"))
async def save_edited_time_button(callback: CallbackQuery, state: FSMContext):
    time_map = {
        "edit_time_morning": "Утро (9:00 - 12:00)",
        "edit_time_afternoon": "Обед (12:00 - 15:00)",
        "edit_time_evening": "Вечер (15:00 - 18:00)",
        "edit_time_any": "В любое рабочее время"
    }
    selected_time = time_map.get(callback.data, "Не указано")
    await state.update_data(call_time=selected_time)
    await callback.message.answer("✅ Время звонка изменено!")
    await show_registration_confirmation(callback.message, state)
    await callback.answer()

@router.message(RegistrationStates.waiting_for_edit_time)
async def save_edited_time_text(message: Message, state: FSMContext):
    await state.update_data(call_time=message.text.strip())
    await message.answer("✅ Время звонка изменено!")
    await show_registration_confirmation(message, state)


# --- ФИНИШНАЯ ОТПРАВКА ---
async def finish_registration(message: Message, state: FSMContext, call_time: str, bot: Bot, username: str):
    user_data = await state.get_data()
    target = user_data.get('target')
    course_id = user_data.get('course_id')

    course_name = "Пробный урок (без конкретного курса)"
    if course_id:
        course_data = db.get_course_details(course_id)
        if course_data:
            course_name = course_data[0]

    tg_user = f"@{username}" if username else "Не указан"

    if target == "child":
        child_info = user_data['child_info']
        parent_info = user_data['parent_info']
        label_target = "👶 Запись ребенка"
        label_name_age = child_info
        label_contact = parent_info
    else:
        self_info = user_data['self_info']
        self_phone = user_data['self_phone']
        label_target = "🙋 Подросток (для себя)"
        label_name_age = self_info
        label_contact = f"Телефон: {self_phone}"

    db_child_info = f"[{label_target}] {label_name_age}"
    db_parent_info = label_contact

    app_id = db.save_application(
        user_id=message.chat.id,
        username=tg_user,
        child_info=db_child_info,
        parent_info=db_parent_info,
        call_time=call_time,
        course_id=course_id
    )
    await state.clear()

    success_text = (
        "<b>Спасибо! Ваша заявка принята.</b>\n"
        "Наш менеджер свяжется с вами в течение 15 минут в рабочее время (Пн-Пт, 9:00-18:00).\n\n"
        f"📝 <b>Номер заявки:</b> #{app_id}\n"
        f"📌 <b>Тип записи:</b> {label_target}\n"
        f"👤 <b>Имя, возраст:</b> {label_name_age}\n"
        f"📞 <b>Контакты:</b> {label_contact}\n"
        f"⏰ <b>Время звонка:</b> {call_time}\n"
        f"🎓 <b>Программа:</b> {course_name}"
    )
    await message.answer(text=success_text, parse_mode="HTML", reply_markup=fe.get_main_menu())

    spec_message = (
        f"🚨 <b>Новая заявка #{app_id}!</b>\n\n"
        f"📌 Тип записи: <b>{label_target}</b>\n"
        f"🎓 Курс: <b>{course_name}</b>\n"
        f"👤 Ученик: <b>{label_name_age}</b>\n"
        f"📞 Контакты: <b>{label_contact}</b>\n"
        f"⏰ Удобное время звонка: <i>{call_time}</i>\n"
        f"📱 Контакт в Telegram: {tg_user}"
    )
    try:
        await bot.send_message(chat_id=config.SPECIALIST_CHAT_ID, text=spec_message, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Не удалось отправить уведомление менеджерам: {e}")


# --- АДМИН-ПАНЕЛЬ (Раздел 4) ---
@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("🛑 Доступ заблокирован.")
        return
    status = db.get_bot_status()
    await message.answer(
        "🛠 <b>Админ-панель УЦ «Майнд-Про»</b>\n\n"
        "Здесь вы можете управлять заявками клиентов и редактировать контент "
        "без участия разработчиков.",
        parse_mode="HTML",
        reply_markup=fe.get_admin_main_menu(status)
    )

@router.callback_query(F.data == "admin_home")
async def admin_home(callback: CallbackQuery, state: FSMContext = None):
    if not is_admin(callback.from_user.id): return
    if state is not None:
        await state.clear()
    status = db.get_bot_status()
    await callback.message.edit_text(
        "🛠 <b>Админ-панель УЦ «Майнд-Про»</b>\n\nВыберите раздел:",
        parse_mode="HTML",
        reply_markup=fe.get_admin_main_menu(status)
    )
    await callback.answer()

# Включение/Выключение бота (ВЫКЛЮЧАТЕЛЬ)
@router.callback_query(F.data == "admin_toggle_status")
async def admin_toggle_status(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    new_status = db.toggle_bot_status()
    await callback.answer(f"Статус бота изменен на: {new_status}", show_alert=True)
    await admin_home(callback, state)

# Просмотр заявок (ТЗ 4.2)
@router.callback_query(F.data == "admin_apps")
async def admin_view_apps(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    apps = db.get_all_applications()
    if not apps:
        await callback.message.edit_text(
            "📦 Список заявок пуст.",
            reply_markup=fe.get_admin_main_menu(db.get_bot_status())
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "📦 <b>Список всех входящих заявок:</b>",
        parse_mode="HTML",
        reply_markup=fe.get_admin_apps_markup(apps)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("admin_view_app_"))
async def admin_app_detail(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    app_id = int(callback.data.split("_")[3])
    app = db.get_app_details(app_id)
    if not app:
        await callback.answer("Заявка не найдена.")
        return

    _, user_id, username, child, parent, call_time, status, course, date = app
    course_name = course if course else "Общий пробный урок"

    details = (
        f"📋 <b>Детали заявки #{app_id}</b>\n\n"
        f"<b>Статус:</b> <code>{status}</code>\n"
        f"<b>Дата поступления:</b> {date}\n"
        f"<b>Ученик:</b> {child}\n"
        f"<b>Контакты:</b> {parent}\n"
        f"<b>Удобное время звонка:</b> {call_time}\n"
        f"<b>Выбранный курс:</b> {course_name}\n"
        f"<b>Telegram аккаунт:</b> {username} (ID: {user_id})"
    )
    await callback.message.edit_text(
        text=details,
        parse_mode="HTML",
        reply_markup=fe.get_admin_app_detail_markup(app_id)
    )
    await callback.answer()

# Смена статуса заявки
@router.callback_query(F.data.startswith("admin_status_"))
async def admin_change_status(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    parts = callback.data.split("_")
    app_id = int(parts[-1])
    action = parts[2]

    new_status = "В работе" if action == "work" else "Обработано"
    db.update_app_status(app_id, new_status)
    await callback.answer(f"Статус заявки изменен")
    await admin_app_detail(callback)

# Удаление заявки (ТЗ 4.2)
@router.callback_query(F.data.startswith("admin_app_delete_"))
async def admin_delete_app(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    app_id = int(callback.data.split("_")[3])
    db.delete_application(app_id)
    await callback.answer("🗑 Заявка безвозвратно удалена", show_alert=True)
    await admin_view_apps(callback)

# Изменение раздела "Цены и акции"
@router.callback_query(F.data == "admin_edit_prices")
async def admin_edit_prices_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    current_text = db.get_static_content('prices_and_promos')
    await callback.message.answer(
        "📝 <b>Редактирование раздела 'Цены и акции'</b>\n\n"
        "Отправьте боту НОВЫЙ текст для этого раздела (вы можете использовать HTML-разметку, списки и жирный шрифт):"
    )
    await state.set_state(AdminStates.waiting_for_edit_prices)
    await callback.answer()

@router.message(AdminStates.waiting_for_edit_prices)
async def admin_edit_prices_save(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    db.update_static_content('prices_and_promos', message.text.strip())
    await state.clear()
    status = db.get_bot_status()
    await message.answer("✅ Раздел 'Цены и акции' успешно отредактирован!", reply_markup=fe.get_admin_main_menu(status))

# Редактирование ответов на FAQ (ТЗ 2.5)
@router.callback_query(F.data == "admin_edit_faq")
async def admin_edit_faq_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    faqs = db.get_faq_list()
    await callback.message.edit_text(
        "✏️ <b>Выберите вопрос, ответ на который хотите изменить:</b>",
        parse_mode="HTML",
        reply_markup=fe.get_admin_faq_edit_list(faqs)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("admin_faq_select_"))
async def admin_edit_faq_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    faq_id = int(callback.data.split("_")[3])
    faq_item = db.get_faq_answer(faq_id)
    question, answer = faq_item

    await state.update_data(faq_id=faq_id)
    await callback.message.answer(
        f"❓ <b>Вопрос:</b> {question}\n\n"
        f"📝 <b>Текущий ответ:</b>\n{answer}\n\n"
        "Отправьте боту НОВЫЙ текст ответа:"
    )
    await state.set_state(AdminStates.waiting_for_faq_text)
    await callback.answer()

@router.message(AdminStates.waiting_for_faq_text)
async def admin_edit_faq_save(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    user_data = await state.get_data()
    faq_id = user_data['faq_id']

    db.update_faq_answer(faq_id, message.text.strip())
    await state.clear()
    status = db.get_bot_status()
    await message.answer("✅ Ответ на частый вопрос успешно изменен!", reply_markup=fe.get_admin_main_menu(status))