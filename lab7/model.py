import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("AI_API_KEY")
FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")
URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

def get_ai_response(user_message, history):
    history.append({"role": "user", "text": user_message})

    payload = {
        "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite/latest",
        "completionOptions": {"stream": False, "temperature": 0.6, "maxTokens": 1000},
        "messages": history,
    }
    headers = {"Authorization": f"Api-Key {API_KEY}"}

    try:
        response = requests.post(URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        bot_reply = response.json()["result"]["alternatives"][0]["message"]["text"]
        history.append({"role": "assistant", "text": bot_reply})
        return bot_reply
    except Exception as e:
        return f"Ошибка обращения к YandexGPT: {e}"
