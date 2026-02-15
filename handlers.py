# handlers.py
import telebot
from telebot.types import CallbackQuery
from config import TOKEN, MAX_MESSAGE_LENGTH
from ai_client import AIClient
from database import db
from message_parser import MessageParser
from keyboards import GiftKeyboards, CallbackData
from utils import MessageUtils, TextTemplates

# Инициализация бота и клиента AI
bot = telebot.TeleBot(TOKEN)
ai_client = AIClient()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    """Обработчик команды /start"""
    welcome_text = TextTemplates.WELCOME + "\n\n👇 Выберите действие:"
    
    # Отправляем приветствие с клавиатурой
    bot.send_message(
        message.chat.id, 
        welcome_text, 
        parse_mode='Markdown',
        reply_markup=GiftKeyboards.get_main_menu_keyboard()
    )
    
    # Инициализируем данные пользователя
    user_id = message.chat.id
    if not db.user_exists(user_id):
        db.reset_user(user_id)

@bot.message_handler(commands=['help'])
def send_help(message):
    """Обработчик команды /help"""
    bot.send_message(
        message.chat.id, 
        TextTemplates.HELP, 
        parse_mode='Markdown',
        reply_markup=GiftKeyboards.get_main_menu_keyboard()
    )

@bot.message_handler(commands=['reset'])
def reset_preferences(message):
    """Обработчик команды /reset"""
    user_id = message.chat.id
    db.reset_user(user_id)
    bot.reply_to(
        message, 
        TextTemplates.RESET_CONFIRM,
        reply_markup=GiftKeyboards.get_main_menu_keyboard()
    )

@bot.message_handler(commands=['suggest'])
def random_suggestion(message):
    """Обработчик команды /suggest - случайная идея подарка"""
    user_id = message.chat.id
    bot.send_chat_action(user_id, 'typing')
    
    family_member, occasion = MessageUtils.get_random_suggestion_context()
    suggestion = ai_client.get_random_suggestion(family_member, occasion)
    
    response = TextTemplates.get_suggestion_response(family_member, occasion, suggestion)
    bot.send_message(
        message.chat.id, 
        response, 
        parse_mode='Markdown',
        reply_markup=GiftKeyboards.get_continue_keyboard()
    )

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call: CallbackQuery):
    """Обработчик нажатий на инлайн кнопки"""
    user_id = call.message.chat.id
    message_id = call.message.message_id
    
    # Убираем часы загрузки
    bot.answer_callback_query(call.id)
    
    # Обработка выбора бюджета
    if call.data.startswith('budget_'):
        handle_budget_callback(call, user_id)
    
    # Обработка меню
    elif call.data.startswith('menu_'):
        handle_menu_callback(call, user_id)
    
    # Обработка подтверждений
    elif call.data.startswith('confirm_'):
        handle_confirm_callback(call, user_id)
    
    # Обработка продолжения
    elif call.data.startswith('continue_'):
        handle_continue_callback(call, user_id)

def handle_budget_callback(call: CallbackQuery, user_id: int):
    """Обработка callback'ов бюджета"""
    if call.data == CallbackData.BUDGET_SKIP:
        db.update_user(user_id, budget=None)
        bot.edit_message_text(
            "✅ Бюджет не выбран. Продолжаем без учета бюджета.",
            user_id,
            call.message.message_id
        )
    else:
        budget_text = CallbackData.get_budget_from_callback(call.data)
        if budget_text:
            db.update_user(user_id, budget=budget_text)
            bot.edit_message_text(
                f"✅ Выбран бюджет: *{budget_text}*",
                user_id,
                call.message.message_id,
                parse_mode='Markdown'
            )
    
    # Спрашиваем, для кого подарок
    bot.send_message(
        user_id,
        "🎁 Для кого нужен подарок? (например: папа, мама, брат, сестра)",
        reply_markup=GiftKeyboards.get_main_menu_keyboard()
    )
    db.set_waiting_for(user_id, "family_member")

def handle_menu_callback(call: CallbackQuery, user_id: int):
    """Обработка callback'ов меню"""
    if call.data == CallbackData.MENU_IDEAS:
        user_data = db.get_user_dict(user_id)
        if not user_data.get('family_member'):
            bot.send_message(
                user_id,
                "🎁 Для кого нужен подарок?",
                reply_markup=GiftKeyboards.get_main_menu_keyboard()
            )
            db.set_waiting_for(user_id, "family_member")
        else:
            generate_recommendations(user_id, call.message)
    
    elif call.data == CallbackData.MENU_BUDGET:
        bot.send_message(
            user_id,
            "💰 Выберите бюджет:",
            reply_markup=GiftKeyboards.get_budget_keyboard()
        )
    
    elif call.data == CallbackData.MENU_RESET:
        db.reset_user(user_id)
        bot.send_message(
            user_id,
            "✅ Настройки сброшены!",
            reply_markup=GiftKeyboards.get_main_menu_keyboard()
        )
    
    elif call.data == CallbackData.MENU_HELP:
        bot.send_message(
            user_id,
            TextTemplates.HELP,
            parse_mode='Markdown',
            reply_markup=GiftKeyboards.get_main_menu_keyboard()
        )
    
    elif call.data == CallbackData.MENU_MAIN:
        bot.send_message(
            user_id,
            "🏠 Главное меню:",
            reply_markup=GiftKeyboards.get_main_menu_keyboard()
        )

def handle_confirm_callback(call: CallbackQuery, user_id: int):
    """Обработка подтверждений"""
    if call.data == CallbackData.CONFIRM_YES:
        bot.send_message(
            user_id,
            "Отлично! Продолжаем.",
            reply_markup=GiftKeyboards.get_main_menu_keyboard()
        )
    else:
        bot.send_message(
            user_id,
            "Хорошо, давайте попробуем еще раз.",
            reply_markup=GiftKeyboards.get_main_menu_keyboard()
        )
        db.reset_user(user_id)

def handle_continue_callback(call: CallbackQuery, user_id: int):
    """Обработка продолжения"""
    if call.data == CallbackData.CONTINUE_MORE:
        generate_recommendations(user_id, call.message)

def generate_recommendations(user_id: int, message=None):
    """Генерация рекомендаций"""
    bot.send_chat_action(user_id, 'typing')
    
    user_data = db.get_user_dict(user_id)
    
    # Получаем рекомендации от AI
    recommendations = ai_client.get_gift_recommendations(
        family_member=user_data['family_member'],
        preferences=user_data.get('preferences'),
        budget=user_data.get('budget'),
        occasion=user_data.get('occasion')
    )
    
    # Формируем полный ответ
    header = MessageUtils.format_response_header(user_data)
    full_response = header + recommendations + TextTemplates.get_footer()
    
    # Отправляем ответ
    parts = MessageUtils.split_long_message(full_response, MAX_MESSAGE_LENGTH)
    
    for i, part in enumerate(parts):
        parse_mode = 'Markdown' if i == 0 else None
        if i == len(parts) - 1:  # Последняя часть с клавиатурой
            bot.send_message(
                user_id, 
                part, 
                parse_mode=parse_mode,
                reply_markup=GiftKeyboards.get_continue_keyboard()
            )
        else:
            bot.send_message(user_id, part, parse_mode=parse_mode)

@bot.message_handler(func=lambda message: True)
def handle_gift_request(message):
    """
    Основной обработчик запросов на подбор подарков
    """
    user_id = message.chat.id
    
    # Показываем статус "печатает"
    bot.send_chat_action(user_id, 'typing')
    
    # Инициализируем данные пользователя, если их нет
    if not db.user_exists(user_id):
        db.reset_user(user_id)
    
    # Проверяем, ждем ли мы какой-то конкретный ввод
    waiting_for = db.get_waiting_for(user_id)
    
    if waiting_for == "family_member":
        # Сохраняем члена семьи
        db.update_user(user_id, family_member=message.text.lower())
        db.set_waiting_for(user_id, None)
        
        # Спрашиваем про предпочтения
        bot.send_message(
            user_id,
            f"Отлично! Есть ли у {message.text} какие-то особые предпочтения или хобби? "
            f"(можно пропустить, написав 'нет' или '-')\n\n"
            f"Или выберите бюджет:",
            reply_markup=GiftKeyboards.get_budget_keyboard()
        )
        db.set_waiting_for(user_id, "preferences_or_budget")
        
    elif waiting_for == "preferences_or_budget":
        # Проверяем, не бюджет ли это
        if any(word in message.text.lower() for word in ['руб', '₽', 'тыс', '1000', '2000', '3000', '5000']):
            # Похоже на бюджет
            parsed = MessageParser.parse(message.text)
            if parsed['budget']:
                db.update_user(user_id, budget=parsed['budget'])
                bot.send_message(
                    user_id,
                    f"💰 Бюджет сохранен: {parsed['budget']}"
                )
            else:
                # Если не смогли распарсить, предлагаем выбрать из клавиатуры
                bot.send_message(
                    user_id,
                    "Пожалуйста, выберите бюджет из предложенных вариантов:",
                    reply_markup=GiftKeyboards.get_budget_keyboard()
                )
                return
        else:
            # Сохраняем как предпочтения
            if message.text.lower() not in ['нет', '-', 'skip', 'пропустить']:
                db.update_user(user_id, preferences=message.text)
                bot.send_message(
                    user_id,
                    f"✅ Предпочтения сохранены: {message.text}"
                )
        
        db.set_waiting_for(user_id, None)
        
        # Показываем сводку и предлагаем получить рекомендации
        user_data = db.get_user_dict(user_id)
        summary = "📋 *Текущие данные:*\n"
        if user_data.get('family_member'):
            summary += f"• Для: {user_data['family_member']}\n"
        if user_data.get('preferences'):
            summary += f"• Предпочтения: {user_data['preferences']}\n"
        if user_data.get('budget'):
            summary += f"• Бюджет: {user_data['budget']}\n"
        
        summary += "\n🎁 Получить рекомендации?"
        
        bot.send_message(
            user_id,
            summary,
            parse_mode='Markdown',
            reply_markup=GiftKeyboards.get_confirmation_keyboard()
        )
        
    else:
        # Обычный запрос - парсим сообщение
        parsed = MessageParser.parse(message.text)
        
        # Обновляем данные пользователя
        db.update_user(
            user_id,
            family_member=parsed['family_member'],
            preferences=parsed['preferences'],
            budget=parsed['budget'],
            occasion=parsed['occasion'],
            last_query=message.text
        )
        
        # Добавляем в историю
        db.add_to_history(user_id, message.text)
        
        # Получаем актуальные данные пользователя
        user_data = db.get_user_dict(user_id)
        
        # Если не указан член семьи, запрашиваем уточнение
        if not user_data.get('family_member'):
            bot.send_message(
                user_id,
                "🤔 Для кого нужен подарок?",
                reply_markup=GiftKeyboards.get_main_menu_keyboard()
            )
            db.set_waiting_for(user_id, "family_member")
            return
        
        # Если есть член семьи, но нет бюджета, предлагаем выбрать
        if not user_data.get('budget'):
            bot.send_message(
                user_id,
                f"💰 Выберите бюджет для подарка {user_data['family_member']}:",
                reply_markup=GiftKeyboards.get_budget_keyboard()
            )
            db.set_waiting_for(user_id, "budget_selection")
            return
        
        # Если все данные есть, генерируем рекомендации
        generate_recommendations(user_id, message)