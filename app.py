from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = "shayan-chat-secret"

socketio = SocketIO(
    app,
    cors_allowed_origins="*"
)

users = {}


@app.route("/")
def index():
    return render_template("index.html")


@socketio.on("join")
def join(data):
    username = str(data.get("username", "کاربر")).strip()

    if not username:
        username = "کاربر"

    users[request.sid] = username

    emit(
        "system",
        {
            "text": f"🟢 {username} وارد چت شد."
        },
        broadcast=True
    )

    emit(
        "users",
        list(users.values()),
        broadcast=True
    )


@socketio.on("message")
def message(data):
    username = users.get(request.sid, "کاربر")
    text = str(data.get("text", "")).strip()

    if not text:
        return

    emit(
        "message",
        {
            "username": username,
            "text": text
        },
        broadcast=True
    )


@socketio.on("disconnect")
def disconnect():
    username = users.pop(request.sid, None)

    if username:
        emit(
            "system",
            {
                "text": f"🔴 {username} از چت خارج شد."
            },
            broadcast=True
        )

        emit(
            "users",
            list(users.values()),
            broadcast=True
        )


if __name__ == "__main__":
    print("=" * 45)
    print("       WEB CHAT SERVER")
    print("=" * 45)
    print("Open: http://127.0.0.1:5000")
    print("=" * 45)

    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        allow_unsafe_werkzeug=True
    )