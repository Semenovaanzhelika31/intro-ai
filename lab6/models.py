import os
from datetime import datetime

import requests
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy

# Загружаем ключи из файла .env (в код ключи не вписываем)
load_dotenv()
API_KEY = os.getenv("AI_API_KEY")
FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")
YANDEX_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

db = SQLAlchemy()

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(10), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

def get_llm_response(history):
    """Отправляет историю чата в YandexGPT и возвращает текст ответа."""
    # YandexGPT ждёт сообщения в формате {"role": ..., "text": ...}
    messages = [{"role": m["role"], "text": m["content"]} for m in history]

    payload = {
        "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite/latest",
        "completionOptions": {"stream": False, "temperature": 0.6, "maxTokens": 1000},
        "messages": messages,
    }
    headers = {"Authorization": f"Api-Key {API_KEY}"}

    try:
        response = requests.post(YANDEX_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        return response.json()["result"]["alternatives"][0]["message"]["text"]
    except Exception as e:
        return f"Ошибка обращения к YandexGPT: {str(e)}"
