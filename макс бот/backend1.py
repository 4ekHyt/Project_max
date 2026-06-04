# backend1.py
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

import database as db
import frontend as fe

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    welcome_text = (
        "👋 <b>Приветствуем в учебном центре «Майнд-Про»!</b>\n\n"
        "Я ваш виртуальный помощник Макс. Помогу выбрать IT-направление, "
        "узнать цены и записаться на занятия.\n\n"
        "Воспользуйтесь меню внизу, чтобы начать навигацию. 👇"
    )
    await message.answer(text=welcome_text, parse_mode="HTML", reply_markup=fe.get_main_menu())

@router.message(F.text == "📚 Наши курсы")
async def show_categories(message: Message):
    categories = db.get_categories()
    await message.answer(
        text="📂 <b>Выберите интересующее направление обучения:</b>",
        parse_mode="HTML",
        reply_markup=fe.get_categories_markup(categories)
    )

@router.callback_query(F.data.startswith("cat_"))
async def show_courses(callback: CallbackQuery):
    category_id = int(callback.data.split("_")[1])
    courses = db.get_courses_by_category(category_id)
    if not courses:
        await callback.answer("🚧 Скоро добавим!")
        return
    await callback.message.edit_text(
        text="🎓 <b>Наши программы по выбранному направлению:</b>",
        parse_mode="HTML",
        reply_markup=fe.get_courses_markup(courses, category_id)
    )
    await callback.answer()

@router.callback_query(F.data == "back_categories")
async def back_to_categories(callback: CallbackQuery):
    categories = db.get_categories()
    await callback.message.edit_text(
        text="📂 <b>Выберите интересующее направление обучения:</b>",
        parse_mode="HTML",
        reply_markup=fe.get_categories_markup(categories)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("course_"))
async def show_course_details(callback: CallbackQuery):
    course_id = int(callback.data.split("_")[1])
    course = db.get_course_details(course_id)
    name, full_desc, price, age, course_format, schedule, category_id = course
    
    # Расширенное описание курса строго по ТЗ
    detail_text = (
        f"📘 <b>Название курса:</b> {name}\n\n"
        f"📋 <b>Расширенная программа и формат:</b>\n<i>{full_desc}</i>\n\n"
        f"👶 <b>Рекомендуемый возраст:</b> {age}\n"
        f"💻 <b>Формат занятий:</b> {course_format}\n"
        f"📅 <b>Расписание:</b> {schedule}\n"
        f"💰 <b>Стоимость:</b> <code>{price}</code>"
    )
    await callback.message.edit_text(
        text=detail_text,
        parse_mode="HTML",
        reply_markup=fe.get_course_detail_markup(course_id, category_id)
    )
    await callback.answer()

@router.message(F.text == "💰 Цены и акции")
async def show_prices(message: Message):
    prices_text = db.get_static_content('prices_and_promos')
    await message.answer(text=prices_text, parse_mode="HTML")

@router.message(F.text == "❓ Частые вопросы (FAQ)")
async def show_faq(message: Message):
    faqs = db.get_faq_list()
    await message.answer(
        text="💡 <b>Частые вопросы и ответы:</b>\nНажмите на интересующий вопрос ниже.",
        parse_mode="HTML",
        reply_markup=fe.get_faq_markup(faqs)
    )

@router.callback_query(F.data.startswith("faq_"))
async def show_faq_answer(callback: CallbackQuery):
    faq_id = int(callback.data.split("_")[1])
    faq_item = db.get_faq_answer(faq_id)
    if faq_item:
        question, answer = faq_item
        await callback.message.edit_text(
            text=f"❓ <b>{question}</b>\n\n💬 {answer}",
            parse_mode="HTML",
            reply_markup=fe.get_back_faq_markup()
        )
    await callback.answer()

@router.callback_query(F.data == "back_faq")
async def back_to_faq(callback: CallbackQuery):
    faqs = db.get_faq_list()
    await callback.message.edit_text(
        text="💡 <b>Частые вопросы и ответы:</b>",
        parse_mode="HTML",
        reply_markup=fe.get_faq_markup(faqs)
    )
    await callback.answer()

@router.message(F.text == "📞 Связаться с менеджером")
async def contact_manager(message: Message):
    contacts_text = db.get_static_content('contacts')
    await message.answer(text=contacts_text, parse_mode="HTML")

@router.message(F.text == "🌐 Наш сайт")
async def show_site(message: Message):
    await message.answer(
        text="🔗 Нажмите на кнопку ниже, чтобы перейти на официальный сайт нашего учебного центра:",
        reply_markup=fe.get_site_link_markup()
    )