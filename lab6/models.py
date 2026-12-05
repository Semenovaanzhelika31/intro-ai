from flask_sqlalchemy import SQLAlchemy
import requests
from datetime import datetime

db = SQLAlchemy()

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(10), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

def get_llm_response(history):
    url = "http://localhost:11434/api/chat"
    payload = {
        "model": "llama3.2",
        "messages": history,
        "stream": False
    }
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()["message"]["content"]
    except Exception as e:
        return f"Ошибка подключения к Ollama: {str(e)}. Проверьте, запущен ли сервер."
