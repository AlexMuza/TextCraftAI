# Главный файл Flask-приложения TextCraft AI

from datetime import date
from functools import wraps

from flask import Flask, request, jsonify, session, render_template

from config import SECRET_KEY, DAILY_AI_REQUEST_LIMIT
from text_processor import analyze_text
from ai_client import summarize, translate_ru_to_en

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = SECRET_KEY


def get_ai_usage() -> tuple:
    """Возвращает (текущее количество запросов за день, лимит). Сбрасывает счётчик при смене дня."""
    today = date.today().isoformat()
    if session.get("ai_requests_date") != today:
        session["ai_requests_date"] = today
        session["ai_requests_count"] = 0
    count = session.get("ai_requests_count", 0)
    return count, DAILY_AI_REQUEST_LIMIT


def check_limit():
    """
    Проверка дневного лимита AI-запросов.
    Возвращает (ok: bool, error_message: str | None).
    При ok=True счётчик уже увеличен.
    """
    count, limit = get_ai_usage()
    if count >= limit:
        return False, "Daily limit exceeded"
    session["ai_requests_count"] = count + 1
    session.modified = True
    return True, None


def require_ai_limit(f):
    """Декоратор: перед вызовом эндпоинта проверяет лимит. При превышении возвращает JSON с ошибкой."""

    @wraps(f)
    def wrapped(*args, **kwargs):
        ok, err = check_limit()
        if not ok:
            return jsonify(success=False, result=None, error=err), 429
        return f(*args, **kwargs)

    return wrapped


def json_response(success: bool, result=None, error: str = None):
    """Единый формат ответа API."""
    payload = {"success": success, "result": result, "error": error}
    return jsonify(payload)


# ——— Роуты ———

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """Базовый анализ текста (слова, символы, читаемость). Лимит не тратится."""
    data = request.get_json(silent=True) or {}
    text = data.get("text") or ""
    analysis = analyze_text(text)
    return json_response(True, result=analysis)


@app.route("/api/summarize", methods=["POST"])
@require_ai_limit
def api_summarize():
    """Суммаризация текста через Hugging Face. Тратит 1 запрос из дневного лимита."""
    data = request.get_json(silent=True) or {}
    text = data.get("text") or ""
    summary, err = summarize(text)
    if err:
        return json_response(False, result=None, error=err)
    return json_response(True, result=summary)


@app.route("/api/translate", methods=["POST"])
@require_ai_limit
def api_translate():
    """Перевод текста (ru -> en) через Hugging Face. Тратит 1 запрос из дневного лимита."""
    data = request.get_json(silent=True) or {}
    text = data.get("text") or ""
    translated, err = translate_ru_to_en(text)
    if err:
        return json_response(False, result=None, error=err)
    return json_response(True, result=translated)


@app.route("/api/limits", methods=["GET"])
def api_limits():
    """Возвращает текущее использование и лимит AI-запросов за день."""
    count, limit = get_ai_usage()
    return jsonify(success=True, result={"used": count, "limit": limit})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
