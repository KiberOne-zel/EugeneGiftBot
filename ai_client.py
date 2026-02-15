# ai_client.py
from openai import OpenAI
from config import API_CONFIG

class AIClient:
    """Клиент для работы с AI API"""
    
    def __init__(self):
        self.client = OpenAI(
            api_key=API_CONFIG["api_key"],
            base_url=API_CONFIG["base_url"],
        )
        self.model = API_CONFIG["model"]
    
    def get_gift_recommendations(self, family_member, preferences=None, budget=None, occasion=None):
        """
        Получение рекомендаций по подаркам от DeepSeek
        """
        # Формируем промпт
        prompt = self._build_prompt(family_member, preferences, budget, occasion)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Ты эксперт по подбору подарков. Ты даешь креативные, персонализированные и практичные идеи подарков для разных членов семьи. Отвечай на русском языке."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Ошибка при обращении к AI: {str(e)}\n\nПопробуйте еще раз или упростите запрос."
    
    def get_random_suggestion(self, family_member, occasion):
        """Получение случайной идеи подарка"""
        prompt = f"Предложи 3 необычные идеи подарка для {family_member} на {occasion}. Будь креативным!"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Ты креативный помощник по подбору подарков. Отвечай кратко и интересно."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.9
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Не удалось получить идею: {str(e)}"
    
    def _build_prompt(self, family_member, preferences, budget, occasion):
        """Построение промпта на основе параметров"""
        prompt = f"Предложи 5-7 конкретных идей подарков для {family_member}."
        
        if preferences:
            prompt += f" Учитывай следующие предпочтения: {preferences}."
        if budget:
            prompt += f" Бюджет: {budget}."
        if occasion:
            prompt += f" Повод: {occasion}."
        
        prompt += """
        Формат ответа:
        1. 🎁 [Название подарка] - [краткое описание, почему подходит]
        2. 🎁 [Название подарка] - [краткое описание, почему подходит]
        ...
        
        Добавь краткий общий совет в конце.
        Будь креативным, практичным и учитывай личные предпочтения.
        """
        
        return prompt