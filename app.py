import os

from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = "chat-shayan-secret"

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
    username = str(data.get("username", "Guest")).strip()

    if not username:
        username = "Guest"

    users[request.sid] = username

    emit(
        "system",
        {"text": f"{username} joined the chat."},
        broadcast=True
    )

    emit(
        "users",
        list(users.values()),
        broadcast=True
    )


@socketio.on("message")
def message(data):
    username = users.get(request.sid, "Guest")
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
            {"text": f"{username} left the chat."},
            broadcast=True
        )

        emit(
            "users",
            list(users.values()),
            broadcast=True
        )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    print("=" * 45)
    print("          Chat ShAyAn")
    print("=" * 45)
    print(f"Running on port: {port}")
    print("=" * 45)

    socketio.run(
        app,
        host="0.0.0.0",
        port=port
    )