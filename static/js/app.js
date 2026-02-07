/**
 * TextCraft AI — фронтенд: запросы к API и отображение результатов
 */

(function () {
  const textInput = document.getElementById("text-input");
  const resultBox = document.getElementById("result-box");
  const resultPlaceholder = document.getElementById("result-placeholder");
  const resultContent = document.getElementById("result-content");
  const resultError = document.getElementById("result-error");
  const spinner = document.getElementById("spinner");
  const limitsValue = document.getElementById("limits-value");

  const btnAnalyze = document.getElementById("btn-analyze");
  const btnSummarize = document.getElementById("btn-summarize");
  const btnTranslate = document.getElementById("btn-translate");

  /** Показать спиннер загрузки */
  function setLoading(loading) {
    if (loading) {
      spinner.classList.remove("hidden");
      resultPlaceholder.classList.add("hidden");
      resultContent.classList.add("hidden");
      resultError.classList.add("hidden");
    } else {
      spinner.classList.add("hidden");
    }
  }

  /** Показать успешный результат (текст или объект для анализа) */
  function showResult(data) {
    setLoading(false);
    resultError.classList.add("hidden");
    resultPlaceholder.classList.add("hidden");
    resultContent.classList.remove("hidden");
    resultContent.textContent =
      typeof data === "string" ? data : formatAnalysis(data);
  }

  /** Показать ошибку */
  function showError(message) {
    setLoading(false);
    resultPlaceholder.classList.add("hidden");
    resultContent.classList.add("hidden");
    resultError.classList.remove("hidden");
    resultError.textContent = message;
  }

  /** Сброс к плейсхолдеру */
  function showPlaceholder() {
    resultError.classList.add("hidden");
    resultContent.classList.add("hidden");
    resultPlaceholder.classList.remove("hidden");
    resultPlaceholder.textContent = "Выберите действие и нажмите кнопку.";
  }

  /** Форматирование объекта анализа для вывода */
  function formatAnalysis(obj) {
    const lines = [
      `Слов: ${obj.words}`,
      `Символов: ${obj.characters} (без пробелов: ${obj.characters_no_spaces})`,
      `Предложений: ${obj.sentences}`,
      `Читаемость: ${obj.readability_score} — ${obj.readability_level}`,
    ];
    return lines.join("\n");
  }

  /** Обновить отображение лимитов */
  function refreshLimits() {
    fetch("/api/limits", { method: "GET" })
      .then((r) => r.json())
      .then((data) => {
        if (data.success && data.result) {
          const { used, limit } = data.result;
          const left = Math.max(0, limit - used);
          limitsValue.textContent = `${left}/${limit}`;
        } else {
          limitsValue.textContent = "—/—";
        }
      })
      .catch(() => {
        limitsValue.textContent = "—/—";
      });
  }

  /** Базовый запрос к API */
  function apiPost(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }).then((r) => r.json());
  }

  /** Обработка ответа API (success/error) */
  function handleResponse(data, successMessage) {
    if (data.success && data.result !== undefined) {
      showResult(data.result);
      refreshLimits();
    } else {
      const msg =
        data.error ||
        "Произошла ошибка. Проверьте сеть или попробуйте позже.";
      showError(msg);
      refreshLimits();
    }
  }

  /** Анализ */
  function onAnalyze() {
    const text = textInput.value;
    setLoading(true);
    apiPost("/api/analyze", { text })
      .then((data) => handleResponse(data))
      .catch(() => showError("Ошибка сети. Проверьте подключение."));
  }

  /** Суммаризация */
  function onSummarize() {
    const text = textInput.value;
    setLoading(true);
    apiPost("/api/summarize", { text })
      .then((data) => {
        if (data.error && data.error.includes("Daily limit exceeded")) {
          showError("Дневной лимит AI-запросов исчерпан. Попробуйте завтра.");
        } else {
          handleResponse(data);
        }
      })
      .catch(() => showError("Ошибка сети. Проверьте подключение."));
  }

  /** Перевод */
  function onTranslate() {
    const text = textInput.value;
    setLoading(true);
    apiPost("/api/translate", { text })
      .then((data) => {
        if (data.error && data.error.includes("Daily limit exceeded")) {
          showError("Дневной лимит AI-запросов исчерпан. Попробуйте завтра.");
        } else {
          handleResponse(data);
        }
      })
      .catch(() => showError("Ошибка сети. Проверьте подключение."));
  }

  /** Подписка на кнопки */
  btnAnalyze.addEventListener("click", onAnalyze);
  btnSummarize.addEventListener("click", onSummarize);
  btnTranslate.addEventListener("click", onTranslate);

  /** При загрузке страницы запросить лимиты */
  refreshLimits();
})();
