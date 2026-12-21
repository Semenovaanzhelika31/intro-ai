import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

# Ключи берём из файла .env, в код их не вписываем
load_dotenv()
API_KEY = os.getenv("AI_API_KEY")
FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")
YANDEX_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    """Принимает историю чата от страницы, отправляет в YandexGPT, возвращает ответ."""
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])
    if not messages:
        return jsonify({"error": "Пустой запрос"}), 400

    # Параметры модели из интерфейса, с ограничением допустимых значений
    try:
        temperature = min(max(float(data.get("temperature", 0.6)), 0.0), 1.0)
        max_tokens = min(max(int(data.get("max_tokens", 500)), 1), 2000)
    except (TypeError, ValueError):
        return jsonify({"error": "Неверные параметры модели"}), 400

    payload = {
        "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite/latest",
        "completionOptions": {
            "stream": False,
            "temperature": temperature,
            "maxTokens": max_tokens,
        },
        "messages": messages,  # формат: [{"role": "user", "text": "..."}]
    }
    headers = {"Authorization": f"Api-Key {API_KEY}"}

    try:
        response = requests.post(YANDEX_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        answer = response.json()["result"]["alternatives"][0]["message"]["text"]
        return jsonify({"answer": answer})
    except requests.exceptions.Timeout:
        return jsonify({"error": "YandexGPT не ответил вовремя"}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"API недоступен: {e}"}), 502
    except (KeyError, IndexError, ValueError):
        return jsonify({"error": "Неожиданный ответ от API"}), 502


if __name__ == "__main__":
    app.run(debug=True, port=5001)
