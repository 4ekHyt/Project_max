# database.py
import sqlite3
from config import DATABASE_PATH

def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Категории
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Курсы
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            name TEXT NOT NULL,
            short_description TEXT NOT NULL,
            full_description TEXT NOT NULL,
            price TEXT NOT NULL,
            age_limit TEXT NOT NULL,
            format TEXT NOT NULL,
            schedule TEXT NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    ''')
    
    # FAQ (Вопросы по ТЗ)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS faq (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL
        )
    ''')
    
    # Настройки и статический контент
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS content (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    ''')
    
    # Заявки по ТЗ (добавлены имя ребенка, имя родителя)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            child_info TEXT NOT NULL,
            parent_info TEXT NOT NULL,
            call_time TEXT NOT NULL,
            course_id INTEGER,
            status TEXT DEFAULT 'Новая',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    ''')
    conn.commit()
    conn.close()

def seed_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Направления по ТЗ
    categories = [
        ('Программирование в Python',), 
        ('БПЛА',), 
        ('Figma',), 
        ('ФизХим',), 
        ('3D моделирование в Blender',)
    ]
    cursor.executemany("INSERT OR IGNORE INTO categories (name) VALUES (?)", categories)
    
    cursor.execute("SELECT id, name FROM categories")
    cat_map = {name: id for id, name in cursor.fetchall()}
    
    # Пример заполнения курсов
    courses = [
        (cat_map['Программирование в Python'], 'Python Junior', 'Основы кода для школьников.',
         'Программа: базовый синтаксис, создание чат-ботов, мини-игры.\nДлительность: 9 месяцев.\nВозраст: 10-14 лет.\nФормат: Онлайн / Офлайн.\nРасписание: 2 раза в неделю по 60 мин.',
         '12 500 руб./месяц', '10-14 лет', 'Онлайн / Офлайн', 'Сб, Вс 14:00'),
        (cat_map['БПЛА'], 'Пилотирование квадрокоптеров', 'Управление и программирование дронов.',
         'Программа: устройство дронов, симуляторы полетов, программирование автономных маршрутов.\nДлительность: 6 месяцев.\nВозраст: 11-16 лет.\nФормат: Офлайн.\nРасписание: 1 раз в неделю по 120 мин.',
         '14 000 руб./месяц', '11-16 лет', 'Офлайн', 'Суббота 11:00')
    ]
    cursor.executemany("""
        INSERT OR IGNORE INTO courses (category_id, name, short_description, full_description, price, age_limit, format, schedule) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, courses)
    
    # FAQ по ТЗ
    faqs = [
        ('Если ребенку не понравится?', 
         'Для этого и нужен бесплатный пробный урок. Это не экзамен, а тест-драйв. Ребенок сам попробует, создаст первый мини-проект и поймет, нравится ли эта тема.'),
        ('Какие группы по количеству человек?', 
         'В наших группах занимается от 6 до 8 человек. Преподаватель успевает уделить время каждому ребенку.'),
        ('Кто ваши преподаватели?', 
         'Наши преподаватели — практикующие специалисты из IT-индустрии, прошедшие строгий педагогический отбор.'),
        ('Можно ли поменять группу?', 
         'Да, если изменилось расписание школы или кружков, мы подберем другую группу при наличии мест.'),
        ('Что нужно для онлайн-занятий?', 
         'Понадобится компьютер или ноутбук, стабильный интернет, веб-камера и наушники с микрофоном.'),
        ('Есть ли домашние задания?', 
         'Да, мы предлагаем небольшие практические ДЗ для закрепления материала, но за их невыполнение не ругаем.')
    ]
    cursor.executemany("INSERT OR IGNORE INTO faq (question, answer) VALUES (?, ?)", faqs)
    
    # Цены и статус бота по умолчанию
    content = [
        ('prices_and_promos', '<b>💰 Стоимость обучения и спецпредложения:</b>\n\n• Базовая стоимость курсов: от 12 000 руб./месяц.\n\n<b>🔥 Действующие акции:</b>\n• <i>"Приведи друга"</i> — получите скидку 10% на следующий месяц обучения.\n• <i>Скидка при покупке полного курса</i> (семестра) — 15%.\n\n<b>💳 Форматы оплаты:</b> разово, помесячно, за семестр.'),
        ('contacts', '📞 <b>Связь с менеджером Майнд-Про:</b>\n\nВы можете позвонить нам по телефону: <code>+7 (999) 123-45-67</code>\nИли написать напрямую нашему менеджеру в Telegram: @mindpro_manager\n\n<i>Отвечаем с понедельника по пятницу с 9:00 до 18:00.</i>'),
        ('bot_status', 'ON') # ON - активен, OFF - отключен для пользователей
    ]
    cursor.executemany("INSERT OR IGNORE INTO content (key, value) VALUES (?, ?)", content)
    conn.commit()
    conn.close()

# Запросы к БД
def get_categories():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM categories")
    data = cursor.fetchall()
    conn.close()
    return data

def get_courses_by_category(category_id):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, short_description FROM courses WHERE category_id = ?", (category_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_course_details(course_id):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name, full_description, price, age_limit, format, schedule, category_id FROM courses WHERE id = ?", (course_id,))
    data = cursor.fetchone()
    conn.close()
    return data

def get_faq_list():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, question, answer FROM faq")
    data = cursor.fetchall()
    conn.close()
    return data

def get_faq_answer(faq_id):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT question, answer FROM faq WHERE id = ?", (faq_id,))
    data = cursor.fetchone()
    conn.close()
    return data

def update_faq_answer(faq_id, new_answer):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE faq SET answer = ? WHERE id = ?", (new_answer, faq_id))
    conn.commit()
    conn.close()

def get_static_content(key):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM content WHERE key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else ""

def update_static_content(key, value):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE content SET value = ? WHERE key = ?", (value, key))
    conn.commit()
    conn.close()

def get_bot_status():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM content WHERE key = 'bot_status'")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else "ON"

def toggle_bot_status():
    current = get_bot_status()
    new_status = "OFF" if current == "ON" else "ON"
    update_static_content('bot_status', new_status)
    return new_status

def save_application(user_id, username, child_info, parent_info, call_time, course_id=None):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO applications (user_id, username, child_info, parent_info, call_time, course_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, username, child_info, parent_info, call_time, course_id))
    app_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return app_id

def get_all_applications():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.id, a.child_info, a.parent_info, a.status, c.name 
        FROM applications a LEFT JOIN courses c ON a.course_id = c.id ORDER BY a.id DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data

def get_app_details(app_id):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.id, a.user_id, a.username, a.child_info, a.parent_info, a.call_time, a.status, c.name, a.created_at
        FROM applications a LEFT JOIN courses c ON a.course_id = c.id WHERE a.id = ?
    """, (app_id,))
    data = cursor.fetchone()
    conn.close()
    return data

def update_app_status(app_id, new_status):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE applications SET status = ? WHERE id = ?", (new_status, app_id))
    conn.commit()
    conn.close()

def delete_application(app_id):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()