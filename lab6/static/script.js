document.addEventListener("DOMContentLoaded", () => {
    loadHistory();
});

function addMessage(role, text) {
    const chatBox = document.getElementById('chat-box');
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message ' + role;
    msgDiv.textContent = text;
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function loadHistory() {
    const response = await fetch('/history');
    const history = await response.json();
    history.forEach(msg => addMessage(msg.role, msg.content));
}

async function sendMessage() {
    const input = document.getElementById('message-input');
    const message = input.value.trim();
    if (!message) return;

    addMessage('user', message);
    input.value = '';

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        if (data.response) {
            addMessage('assistant', data.response);
        } else if (data.error) {
            addMessage('assistant', 'Ошибка: ' + data.error);
        }
    } catch (e) {
        addMessage('assistant', 'Ошибка сети.');
    }
}
