# database.py
import json
from typing import Dict, Optional, Any
from dataclasses import dataclass, asdict, field

@dataclass
class UserData:
    """Класс для хранения данных пользователя"""
    user_id: int
    family_member: Optional[str] = None
    preferences: Optional[str] = None
    budget: Optional[str] = None
    occasion: Optional[str] = None
    last_query: Optional[str] = None  # Последний запрос
    waiting_for_input: Optional[str] = None  # Режим ожидания ввода (family_member, preferences, etc.)
    message_history: list = field(default_factory=list)  # История сообщений

class UserDatabase:
    """База данных пользователей в памяти"""
    
    def __init__(self):
        self._users: Dict[int, UserData] = {}
    
    def get_user(self, user_id: int) -> UserData:
        """Получить данные пользователя"""
        if user_id not in self._users:
            self._users[user_id] = UserData(user_id=user_id)
        return self._users[user_id]
    
    def update_user(self, user_id: int, **kwargs) -> UserData:
        """Обновить данные пользователя"""
        user = self.get_user(user_id)
        for key, value in kwargs.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)
        return user
    
    def set_waiting_for(self, user_id: int, input_type: Optional[str]):
        """Установить режим ожидания ввода"""
        user = self.get_user(user_id)
        user.waiting_for_input = input_type
    
    def get_waiting_for(self, user_id: int) -> Optional[str]:
        """Получить режим ожидания ввода"""
        user = self.get_user(user_id)
        return user.waiting_for_input
    
    def reset_user(self, user_id: int) -> UserData:
        """Сбросить данные пользователя"""
        self._users[user_id] = UserData(user_id=user_id)
        return self._users[user_id]
    
    def get_user_dict(self, user_id: int) -> dict:
        """Получить данные пользователя в виде словаря"""
        user = self.get_user(user_id)
        return {k: v for k, v in asdict(user).items() 
                if k not in ['user_id', 'waiting_for_input', 'message_history'] and v is not None}
    
    def user_exists(self, user_id: int) -> bool:
        """Проверить существование пользователя"""
        return user_id in self._users
    
    def add_to_history(self, user_id: int, message: str, role: str = "user"):
        """Добавить сообщение в историю"""
        user = self.get_user(user_id)
        user.message_history.append({"role": role, "content": message})
        # Ограничим историю последними 10 сообщениями
        if len(user.message_history) > 10:
            user.message_history = user.message_history[-10:]

# Создаем глобальный экземпляр БД
db = UserDatabase()