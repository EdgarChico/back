from flask_socketio import SocketIO, emit, join_room

# instancia GLOBAL
socketio = SocketIO(
    cors_allowed_origins="*",
    async_mode="eventlet"
)

def init_socket(app):

    socketio.init_app(app)

    @socketio.on("connect")
    def on_connect():
        print("🔌 Cliente conectado")
        emit("connected", {"msg": "Conectado al servidor"})

    @socketio.on("disconnect")
    def on_disconnect():
        print("❌ Cliente desconectado")

    @socketio.on("join")
    def on_join(data):
        room = data.get("room")
        if room:
            join_room(room)
            emit("joined", {"room": room})
