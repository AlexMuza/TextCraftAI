import requests
from typing import Tuple, Optional
from config import OLLAMA_BASE_URL, OLLAMA_MODEL


class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL):
        self.base_url = base_url
        self.model = OLLAMA_MODEL

    def generate_response(
        self, prompt: str, max_tokens: int = 500
    ) -> Tuple[Optional[str], Optional[str]]:
        """Отправляет запрос к локальному API Ollama"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "max_tokens": max_tokens,
                    },
                },
                timeout=60,
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip(), None
            else:
                return None, f"Ошибка API: {response.status_code}"

        except Exception as e:
            return None, f"Ошибка соединения: {str(e)}"

    def summarize_text(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Суммаризация текста через Ollama"""
        if not text or len(text.strip()) < 10:
            return None, "Слишком короткий текст для суммаризации"

        prompt = f"Суммаризируй следующий текст, выделив ключевые идеи:\n\n{text}"
        return self.generate_response(prompt, 300)

    def translate_ru_to_en(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Перевод с русского на английский через Ollama"""
        if not text or len(text.strip()) < 3:
            return None, "Слишком короткий текст для перевода"

        prompt = f"Переведи следующий текст с русского на английский: {text}"
        return self.generate_response(prompt, 200)


# Создаем экземпляр клиента для использования в функциях
_ollama_client = OllamaClient()


def summarize(text: str) -> Tuple[Optional[str], Optional[str]]:
    """Функция для обратной совместимости с app.py"""
    return _ollama_client.summarize_text(text)


def translate_ru_to_en(text: str) -> Tuple[Optional[str], Optional[str]]:
    """Функция для обратной совместимости с app.py"""
    return _ollama_client.translate_ru_to_en(text)
