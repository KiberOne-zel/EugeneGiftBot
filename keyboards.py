# keyboards.py
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

class GiftKeyboards:
    """Класс для создания клавиатур"""
    
    @staticmethod
    def get_budget_keyboard():
        """Создает инлайн клавиатуру для выбора бюджета"""
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        buttons = [
            InlineKeyboardButton("💰 до 1000 ₽", callback_data="budget_less_1000"),
            InlineKeyboardButton("💰 1000-3000 ₽", callback_data="budget_1000_3000"),
            InlineKeyboardButton("💰 3000-5000 ₽", callback_data="budget_3000_5000"),
            InlineKeyboardButton("💰 5000-10000 ₽", callback_data="budget_5000_10000"),
            InlineKeyboardButton("💰 больше 10000 ₽", callback_data="budget_more_10000"),
            InlineKeyboardButton("❌ Пропустить", callback_data="budget_skip")
        ]
        
        keyboard.add(*buttons)
        return keyboard
    
    @staticmethod
    def get_main_menu_keyboard():
        """Создает главное меню"""
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        buttons = [
            InlineKeyboardButton("🎁 Идеи подарков", callback_data="menu_ideas"),
            InlineKeyboardButton("💰 Выбрать бюджет", callback_data="menu_budget"),
            InlineKeyboardButton("🔄 Сбросить", callback_data="menu_reset"),
            InlineKeyboardButton("❓ Помощь", callback_data="menu_help")
        ]
        
        keyboard.add(*buttons)
        return keyboard
    
    @staticmethod
    def get_confirmation_keyboard():
        """Клавиатура подтверждения"""
        keyboard = InlineKeyboardMarkup(row_width=2)
        
        buttons = [
            InlineKeyboardButton("✅ Да", callback_data="confirm_yes"),
            InlineKeyboardButton("❌ Нет", callback_data="confirm_no")
        ]
        
        keyboard.add(*buttons)
        return keyboard
    
    @staticmethod
    def get_continue_keyboard():
        """Клавиатура для продолжения"""
        keyboard = InlineKeyboardMarkup(row_width=1)
        
        buttons = [
            InlineKeyboardButton("🎁 Еще идеи", callback_data="continue_more"),
            InlineKeyboardButton("💰 Изменить бюджет", callback_data="menu_budget"),
            InlineKeyboardButton("🏠 Главное меню", callback_data="menu_main")
        ]
        
        keyboard.add(*buttons)
        return keyboard

class CallbackData:
    """Константы для callback данных"""
    
    # Бюджет
    BUDGET_LESS_1000 = "budget_less_1000"
    BUDGET_1000_3000 = "budget_1000_3000"
    BUDGET_3000_5000 = "budget_3000_5000"
    BUDGET_5000_10000 = "budget_5000_10000"
    BUDGET_MORE_10000 = "budget_more_10000"
    BUDGET_SKIP = "budget_skip"
    
    # Меню
    MENU_IDEAS = "menu_ideas"
    MENU_BUDGET = "menu_budget"
    MENU_RESET = "menu_reset"
    MENU_HELP = "menu_help"
    MENU_MAIN = "menu_main"
    
    # Подтверждения
    CONFIRM_YES = "confirm_yes"
    CONFIRM_NO = "confirm_no"
    
    # Продолжение
    CONTINUE_MORE = "continue_more"
    
    @classmethod
    def get_budget_from_callback(cls, callback_data: str) -> str:
        """Преобразует callback данные в текстовое представление бюджета"""
        budget_map = {
            cls.BUDGET_LESS_1000: "до 1000 рублей",
            cls.BUDGET_1000_3000: "1000-3000 рублей",
            cls.BUDGET_3000_5000: "3000-5000 рублей",
            cls.BUDGET_5000_10000: "5000-10000 рублей",
            cls.BUDGET_MORE_10000: "более 10000 рублей",
        }
        return budget_map.get(callback_data, "")