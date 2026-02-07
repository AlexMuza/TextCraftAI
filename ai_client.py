# Клиент для Hugging Face Inference API
# Документация: https://huggingface.co/docs/api-inference/quicktour

import requests
from typing import Optional, Tuple

from config import (
    HUGGINGFACE_API_TOKEN,
    HUGGINGFACE_API_URL,
    SUMMARIZE_MODEL,
    TRANSLATE_MODEL,
)


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {HUGGINGFACE_API_TOKEN}",
        "Content-Type": "application/json",
    }


def _post_model(model_id: str, payload: dict) -> Tuple[Optional[str], Optional[str]]:
    """
    POST-запрос к Hugging Face Inference API.
    Возвращает (result_text, error_message). Один из них None.
    """
    if not HUGGINGFACE_API_TOKEN:
        return None, "Не задан HUGGINGFACE_API_TOKEN. Укажите токен в config или переменной окружения."
    url = f"{HUGGINGFACE_API_URL}/{model_id}"
    try:
        r = requests.post(url, headers=_headers(), json=payload, timeout=60)
        data = r.json()
        if r.status_code != 200:
            err = data.get("error") or data.get("error_type") or r.text or f"HTTP {r.status_code}"
            return None, str(err)
        # Ответ суммаризации: список с dict {"summary_text": "..."}
        if isinstance(data, list) and len(data) > 0:
            item = data[0]
            if isinstance(item, dict) and "summary_text" in item:
                return item["summary_text"].strip(), None
            if isinstance(item, dict) and "translation_text" in item:
                return item["translation_text"].strip(), None
            if isinstance(item, str):
                return item.strip(), None
        if isinstance(data, dict):
            if "summary_text" in data:
                return data["summary_text"].strip(), None
            if "translation_text" in data:
                return data["translation_text"].strip(), None
        return None, "Неожиданный формат ответа API."
    except requests.exceptions.Timeout:
        return None, "Превышено время ожидания ответа от API."
    except requests.exceptions.RequestException as e:
        return None, f"Ошибка сети: {str(e)}"
    except Exception as e:
        return None, str(e)


def summarize(text: str) -> Tuple[Optional[str], Optional[str]]:
    """Суммаризация текста через facebook/bart-large-cnn."""
    if not text or not text.strip():
        return None, "Введите текст для суммаризации."
    return _post_model(SUMMARIZE_MODEL, {"inputs": text.strip()})


def translate_ru_to_en(text: str) -> Tuple[Optional[str], Optional[str]]:
    """Перевод с русского на английский через Helsinki-NLP/opus-mt-ru-en."""
    if not text or not text.strip():
        return None, "Введите текст для перевода."
    return _post_model(TRANSLATE_MODEL, {"inputs": text.strip()})
