# Конфигурация TextCraft AI
# https://huggingface.co/docs/api-inference/quicktour

import os

# Секретный ключ для сессий Flask (установите в production через переменную окружения)
SECRET_KEY = os.environ.get("SECRET_KEY", "textcraft-dev-secret-key-change-in-production")

# Hugging Face Inference API
# Получить токен: https://huggingface.co/settings/tokens
HUGGINGFACE_API_TOKEN = os.environ.get("HUGGINGFACE_API_TOKEN", "")
HUGGINGFACE_API_URL = "https://api-inference.huggingface.co/models"

# Модели
SUMMARIZE_MODEL = "facebook/bart-large-cnn"
TRANSLATE_MODEL = "Helsinki-NLP/opus-mt-ru-en"

# Лимиты
DAILY_AI_REQUEST_LIMIT = 10
