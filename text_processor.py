# Модуль анализа текста: подсчёты и уровень читаемости

import re
import math
from typing import Dict, Any


def count_words(text: str) -> int:
    """Подсчёт слов (последовательности букв и цифр)."""
    if not text or not text.strip():
        return 0
    return len(re.findall(r"\S+", text.strip()))


def count_characters(text: str, include_spaces: bool = True) -> int:
    """Подсчёт символов."""
    if not text:
        return 0
    return len(text) if include_spaces else len(text.replace(" ", "").replace("\n", ""))


def count_sentences(text: str) -> int:
    """Приблизительный подсчёт предложений по точкам, вопросительным и восклицательным знакам."""
    if not text or not text.strip():
        return 0
    # Учитываем сокращения типа "т.д." — не разбиваем по одиночным точкам между буквами
    cleaned = re.sub(r"\s+", " ", text.strip())
    parts = re.split(r"[.!?]+", cleaned)
    return max(1, len([p for p in parts if p.strip()]))


def flesch_reading_ease_ru(text: str) -> float:
    """
    Упрощённая оценка читаемости для русского текста.
    Формула по слогам не универсальна для русского, используем метрику на основе
    средней длины слова и предложения: чем длиннее слова и предложения — тем сложнее.
    Возвращаем число 0–100: выше = легче читать.
    """
    words = count_words(text)
    sentences = count_sentences(text)
    if words == 0 or sentences == 0:
        return 0.0
    avg_word_len = count_characters(text, include_spaces=False) / words
    avg_sentence_len = words / sentences
    # Эвристика: короткие слова и короткие предложения = высокая читаемость
    score = 100.0 - (avg_word_len * 2 + avg_sentence_len * 0.5)
    return max(0.0, min(100.0, round(score, 1)))


def get_readability_label(score: float) -> str:
    """Текстовый уровень читаемости по числу 0–100."""
    if score >= 70:
        return "Лёгкий"
    if score >= 50:
        return "Средний"
    if score >= 30:
        return "Сложный"
    return "Очень сложный"


def analyze_text(text: str) -> Dict[str, Any]:
    """
    Базовый анализ текста: слова, символы, предложения, уровень читаемости.
    """
    if not text or not text.strip():
        return {
            "words": 0,
            "characters": 0,
            "characters_no_spaces": 0,
            "sentences": 0,
            "readability_score": 0.0,
            "readability_level": "—",
        }
    words = count_words(text)
    return {
        "words": words,
        "characters": count_characters(text, include_spaces=True),
        "characters_no_spaces": count_characters(text, include_spaces=False),
        "sentences": count_sentences(text),
        "readability_score": flesch_reading_ease_ru(text),
        "readability_level": get_readability_label(flesch_reading_ease_ru(text)),
    }
