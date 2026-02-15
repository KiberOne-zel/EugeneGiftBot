# utils.py
import random
from typing import List, Tuple

class MessageUtils:
    """Вспомогательные функции для работы с сообщениями"""
    
    @staticmethod
    def split_long_message(text: str, max_length: int = 4000) -> List[str]:
        """Разбивает длинное сообщение на части"""
        if len(text) <= max_length:
            return [text]
        
        parts = []
        current_part = ""
        
        for line in text.split('\n'):
            if len(current_part) + len(line) + 1 > max_length:
                if current_part:
                    parts.append(current_part)
                current_part = line
            else:
                if current_part:
                    current_part += '\n'
                current_part += line
        
        if current_part:
            parts.append(current_part)
        
        return parts
    
    @staticmethod
    def format_response_header(user_data: dict) -> str:
        """Форматирует заголовок ответа"""
        header = "🎁 *Идеи подарков*\n\n"
        
        if user_data.get('family_member'):
            header += f"*Для:* {user_data['family_member'].title()}\n"
        if user_data.get('occasion'):
            header += f"*Повод:* {user_data['occasion'].title()}\n"
        if user_data.get('budget'):
            header += f"*Бюджет:* {user_data['budget']}\n"
        if user_data.get('preferences'):
            header += f"*Учитывая:* {user_data['preferences']}\n"
        
        header += "\n" + "="*30 + "\n\n"
        return header
    
    @staticmethod
    def get_random_suggestion_context() -> Tuple[str, str]:
        """Возвращает случайные контекст для подарка"""
        family_members = ['папы', 'мамы', 'брата', 'сестры', 'дедушки', 'бабушки', 'друга', 'подруги']
        occasions = ['день рождения', 'Новый год', '8 марта', '23 февраля', 'просто так']
        
        return random.choice(family_members), random.choice(occasions)

class TextTemplates:
    """Шаблоны текстовых сообщений"""
    
    WELCOME = (
        "🎁 *Бот-помощник по подбору подарков для семьи*\n\n"
        "Я помогу выбрать идеальный подарок для ваших близких с помощью AI!\n\n"
        "*Как пользоваться:*\n"
        "• Используйте кнопки меню для навигации\n"
        "• Выберите бюджет из предложенных вариантов\n"
        "• Опишите предпочтения в свободной форме\n\n"
        "*Примеры запросов:*\n"
        "• Подарок для папы, увлекается рыбалкой\n"
        "• Что подарить маме на 8 марта\n"
        "• Идеи для сестры, любит косметику"
    )
    
    HELP = (
        "🎁 *Помощь по использованию бота*\n\n"
        "*Основные команды:*\n"
        "/start - начать работу с ботом\n"
        "/help - показать это сообщение\n"
        "/reset - сбросить сохраненные предпочтения\n"
        "/suggest - случайная идея подарка\n\n"
        "*Кнопки меню:*\n"
        "• 🎁 Идеи подарков - получить рекомендации\n"
        "• 💰 Выбрать бюджет - установить бюджет\n"
        "• 🔄 Сбросить - начать заново\n"
        "• ❓ Помощь - показать это сообщение\n\n"
        "*Советы:*\n"
        "• Чем больше деталей, тем лучше рекомендации\n"
        "• Можно использовать кнопки для быстрого выбора бюджета"
    )
    
    RESET_CONFIRM = "✅ Ваши предпочтения сброшены! Можете начать заново."
    
    NEED_FAMILY_MEMBER = "🤔 Для кого нужен подарок? Укажите, например: папа, мама, брат и т.д."
    
    @staticmethod
    def get_suggestion_response(family_member: str, occasion: str, suggestion: str) -> str:
        """Формирует ответ для случайного предложения"""
        return f"🎲 *Случайная идея подарка:*\n\nДля *{family_member}* на *{occasion}*\n\n{suggestion}"
    
    @staticmethod
    def get_footer() -> str:
        """Возвращает подвал сообщения с подсказками"""
        return (
            "\n\n💡 *Хотите еще идей?*\n"
            "• Нажмите '🎁 Еще идеи' для новых вариантов\n"
            "• '💰 Изменить бюджет' чтобы скорректировать цену\n"
            "• Или просто напишите уточнение в чат"
        )