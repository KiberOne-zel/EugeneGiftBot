# message_parser.py
import re
from typing import Dict, Optional

class MessageParser:
    """Парсер сообщений пользователя"""
    
    # Словари ключевых слов
    FAMILY_KEYWORDS = {
        'папа': ['папа', 'папе', 'папу', 'отец', 'отцу', 'папочка'],
        'мама': ['мама', 'маме', 'маму', 'мать', 'матери', 'мамочка'],
        'брат': ['брат', 'брату', 'брата', 'братик'],
        'сестра': ['сестра', 'сестре', 'сестру', 'сестричка'],
        'дедушка': ['дедушка', 'дедушке', 'дедушку', 'дед', 'деду'],
        'бабушка': ['бабушка', 'бабушке', 'бабушку', 'баба', 'бабуля'],
        'муж': ['муж', 'мужу', 'мужа', 'мужчина'],
        'жена': ['жена', 'жене', 'жену', 'женщина', 'супруга'],
        'сын': ['сын', 'сыну', 'сына', 'сыночек'],
        'дочь': ['дочь', 'дочери', 'дочку', 'дочка']
    }
    
    OCCASIONS = {
        'день рождения': ['день рождения', 'др', 'днюха', 'рождение'],
        '8 марта': ['8 марта', 'восьмое марта', 'женский день'],
        '23 февраля': ['23 февраля', 'день защитника', 'мужской день'],
        'Новый год': ['новый год', 'н год', 'рождество'],
        'юбилей': ['юбилей', 'годовщина'],
        'свадьба': ['свадьба', 'бракосочетание']
    }
    
    STOP_WORDS = [
        'подарок', 'для', 'на', 'что', 'какой', 'какая', 'какое',
        'подарить', 'нужен', 'ищу', 'хочу', 'купить', 'бюджет',
        'рублей', 'руб', 'р', 'папа', 'мама', 'брат', 'сестра',
        'дедушка', 'бабушка', 'муж', 'жена', 'сын', 'дочь',
        'день', 'рождения', 'марта', 'февраля', 'год'
    ]
    
    BUDGET_PATTERNS = [
        r'бюджет\s+(\d+[\s\d]*)\s*(руб|рублей|р|₽)',
        r'(\d+[\s\d]*)\s*(руб|рублей|р|₽)',
        r'до\s+(\d+[\s\d]*)\s*(руб|рублей|р|₽)',
        r'около\s+(\d+[\s\d]*)\s*(руб|рублей|р|₽)'
    ]
    
    @classmethod
    def parse(cls, text: str) -> Dict[str, Optional[str]]:
        """Парсинг сообщения пользователя"""
        text_lower = text.lower()
        
        return {
            'family_member': cls._extract_family_member(text_lower),
            'budget': cls._extract_budget(text_lower),
            'occasion': cls._extract_occasion(text_lower),
            'preferences': cls._extract_preferences(text_lower),
            'raw_text': text
        }
    
    @classmethod
    def _extract_family_member(cls, text: str) -> Optional[str]:
        """Извлечение члена семьи"""
        for member, keywords in cls.FAMILY_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                return member
        return None
    
    @classmethod
    def _extract_budget(cls, text: str) -> Optional[str]:
        """Извлечение бюджета"""
        for pattern in cls.BUDGET_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return f"{match.group(1)} рублей"
        return None
    
    @classmethod
    def _extract_occasion(cls, text: str) -> Optional[str]:
        """Извлечение повода"""
        for occasion, keywords in cls.OCCASIONS.items():
            if any(keyword in text for keyword in keywords):
                return occasion
        return None
    
    @classmethod
    def _extract_preferences(cls, text: str) -> Optional[str]:
        """Извлечение предпочтений"""
        words = text.split()
        filtered_words = [
            word for word in words 
            if word not in cls.STOP_WORDS 
            and len(word) > 2 
            and not word.isdigit()
        ]
        
        return ' '.join(filtered_words) if filtered_words else None