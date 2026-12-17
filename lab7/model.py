import requests

def get_ai_response(user_message, history):
    url = "http://localhost:11434/api/chat"
    history.append({"role": "user", "content": user_message})
    
    payload = {
        "model": "llama3.2:1b",
        "messages": history,
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        bot_reply = response.json()["message"]["content"]
        history.append({"role": "assistant", "content": bot_reply})
        return bot_reply
    except Exception as e:
        return f"Ошибка подключения к Ollama: {e}"
