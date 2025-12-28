import telebot
from telebot import types
import random
import os

# Вставьте ваш токен от @BotFather
BOT_TOKEN = '8567098498:AAF3-dU3A6jB05BbItvDfB-gzUGSK-sUzJs'
bot = telebot.TeleBot(BOT_TOKEN)

# Структура заданий ОГЭ (16 типов задач)
# Формат: текст задания, варианты ответов, правильный ответ, путь к изображению (опционально)
tasks_oge = {
    1: {
        "name": "Задание 1: Информация и информационные процессы",
        "tasks": [
            {
                "text": "Переведите число 2510 в двоичную систему счисления.",
                "answers": ["11001", "10011", "11010", "10101"],
                "correct": 0,
                "image": None
            }
        ]
    },
    2: {
        "name": "Задание 2: Кодирование информации",
        "tasks": [
            {
                "text": "Сколько байт информации содержит слово 'ИНФОРМАТИКА'?",
                "answers": ["11", "22", "88", "44"],
                "correct": 0,
                "image": None
            }
        ]
    },
    # Добавьте все 16 типов заданий по аналогии
}

# Словарь для хранения прогресса пользователей
user_data = {}

# Команда /start
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    user_data[user_id] = {'score': 0, 'completed': []}
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton('📝 Выбрать задание')
    btn2 = types.KeyboardButton('🎲 Случайное задание')
    btn3 = types.KeyboardButton('📊 Мой прогресс')
    btn4 = types.KeyboardButton('ℹ️ О боте')
    markup.add(btn1, btn2, btn3, btn4)
    
    bot.send_message(
        user_id,
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Я бот для подготовки к ОГЭ по информатике.\n"
        "Здесь ты можешь решать задания всех 16 типов.\n\n"
        "Выбери действие:",
        reply_markup=markup
    )

# Обработка кнопок главного меню
@bot.message_handler(func=lambda message: message.text in ['📝 Выбрать задание', '🎲 Случайное задание', '📊 Мой прогресс', 'ℹ️ О боте'])
def main_menu(message):
    user_id = message.chat.id
    
    if message.text == '📝 Выбрать задание':
        show_task_menu(user_id)
    elif message.text == '🎲 Случайное задание':
        send_random_task(user_id)
    elif message.text == '📊 Мой прогресс':
        show_progress(user_id)
    elif message.text == 'ℹ️ О боте':
        bot.send_message(
            user_id,
            "ℹ️ *О боте*\n\n"
            "Этот бот создан для подготовки к ОГЭ по информатике.\n"
            "Всего 16 типов заданий.\n\n"
            "Решай задания, получай баллы и отслеживай свой прогресс!",
            parse_mode='Markdown'
        )

# Показать меню выбора заданий
def show_task_menu(user_id):
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = []
    for task_num in range(1, 17):
        btn = types.InlineKeyboardButton(
            f"Задание {task_num}",
            callback_data=f"task_{task_num}"
        )
        buttons.append(btn)
    
    # Добавляем кнопки по 2 в ряд
    for i in range(0, len(buttons), 2):
        if i + 1 < len(buttons):
            markup.add(buttons[i], buttons[i+1])
        else:
            markup.add(buttons[i])
    
    bot.send_message(
        user_id,
        "📝 Выберите номер задания (1-16):",
        reply_markup=markup
    )

# Отправить случайное задание
def send_random_task(user_id):
    task_num = random.randint(1, 16)
    send_task(user_id, task_num)

# Отправить конкретное задание
def send_task(user_id, task_num):
    if task_num not in tasks_oge or not tasks_oge[task_num]["tasks"]:
        bot.send_message(user_id, "⚠️ Задание пока недоступно.")
        return
    
    task = random.choice(tasks_oge[task_num]["tasks"])
    
    # Отправляем изображение, если оно есть
    if task.get("image") and os.path.exists(task["image"]):
        with open(task["image"], 'rb') as photo:
            bot.send_photo(user_id, photo)
    
    # Создаем клавиатуру с вариантами ответов
    markup = types.InlineKeyboardMarkup(row_width=1)
    for idx, answer in enumerate(task["answers"]):
        btn = types.InlineKeyboardButton(
            answer,
            callback_data=f"answer_{task_num}_{idx}_{task['correct']}"
        )
        markup.add(btn)
    
    bot.send_message(
        user_id,
        f"*{tasks_oge[task_num]['name']}*\n\n{task['text']}",
        parse_mode='Markdown',
        reply_markup=markup
    )

# Обработка выбора задания
@bot.callback_query_handler(func=lambda call: call.data.startswith('task_'))
def task_selection(call):
    user_id = call.message.chat.id
    task_num = int(call.data.split('_')[1])
    
    bot.answer_callback_query(call.id)
    send_task(user_id, task_num)

# Обработка ответов
@bot.callback_query_handler(func=lambda call: call.data.startswith('answer_'))
def check_answer(call):
    user_id = call.message.chat.id
    data = call.data.split('_')
    task_num = int(data[1])
    selected = int(data[2])
    correct = int(data[3])
    
    if user_id not in user_data:
        user_data[user_id] = {'score': 0, 'completed': []}
    
    if selected == correct:
        user_data[user_id]['score'] += 1
        if task_num not in user_data[user_id]['completed']:
            user_data[user_id]['completed'].append(task_num)
        
        bot.answer_callback_query(call.id, "✅ Правильно!")
        bot.send_message(
            user_id,
            f"✅ *Верно!*\n\nТвой счет: {user_data[user_id]['score']}",
            parse_mode='Markdown'
        )
    else:
        bot.answer_callback_query(call.id, "❌ Неверно!")
        bot.send_message(
            user_id,
            f"❌ *Неправильно!*\n\nПравильный ответ: {tasks_oge[task_num]['tasks'][0]['answers'][correct]}",
            parse_mode='Markdown'
        )

# Показать прогресс
def show_progress(user_id):
    if user_id not in user_data:
        user_data[user_id] = {'score': 0, 'completed': []}
    
    score = user_data[user_id]['score']
    completed = len(user_data[user_id]['completed'])
    
    bot.send_message(
        user_id,
        f"📊 *Твой прогресс*\n\n"
        f"🏆 Решено задач: {score}\n"
        f"📝 Пройдено типов заданий: {completed}/16\n\n"
        f"Продолжай в том же духе!",
        parse_mode='Markdown'
    )

# Обработка неизвестных команд
@bot.message_handler(func=lambda message: True)
def unknown(message):
    bot.send_message(
        message.chat.id,
        "❓ Не понимаю эту команду. Используй меню ниже."
    )

# Запуск бота
if __name__ == '__main__':
    print("Бот запущен...")
    bot.infinity_polling()
