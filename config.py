# Конфигурация TextCraft AI (Ollama)

import os

# Секретный ключ для сессий Flask (установите в production через переменную окружения)
SECRET_KEY = os.environ.get("SECRET_KEY", "textcraft-dev-secret-key-change-in-production")

# Ollama — локальный сервер
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")

# Лимиты
DAILY_AI_REQUEST_LIMIT = 10
