from flask import Flask, render_template, request, jsonify
from models import db, Message, get_llm_response

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chat.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({'error': 'Пустое сообщение'}), 400

    user_msg = Message(role='user', content=user_message)
    db.session.add(user_msg)
    db.session.commit()

    messages = Message.query.order_by(Message.timestamp).all()
    history = [{"role": msg.role, "content": msg.content} for msg in messages]

    bot_response = get_llm_response(history)
    bot_msg = Message(role='assistant', content=bot_response)
    db.session.add(bot_msg)
    db.session.commit()

    return jsonify({'response': bot_response})

@app.route('/history', methods=['GET'])
def history():
    messages = Message.query.order_by(Message.timestamp).all()
    return jsonify([{"role": msg.role, "content": msg.content} for msg in messages])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
