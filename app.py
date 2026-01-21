from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from models import db, init_models
from jwt_blacklist import jwt_blacklist

from scheduler.scheduler import iniciar_scheduler


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(
        app,
        resources={r"/*": {"origins": "*"}},
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    )

    jwt = JWTManager(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        return jwt_payload["jti"] in jwt_blacklist

    init_models(app)

    # ============================
    # 🔹 BLUEPRINTS
    # ============================
    from routes.auth_routes import auth_bp
    from routes.logout_routes import logout_bp
    from routes.datos_routes import datos_bp
    from routes.direccion_routes import direccion_bp
    from routes.sintomas_routes import sintomas_bp
    from routes.emergencia_routes import emergencia_bp
    from routes.notificacion_routes import notificacion_bp
    from routes.geo_bp import geo_bp
    from routes.ambulancia_routes import ambulancia_bp
    from routes.catalogo_routes import catalogo_bp
    from routes.triage_routes import triage_bp
    from routes.colonias_routes import colonias_bp
    from routes.medico_routes import medico_bp
    from routes.recepcionista_routes import recepcion_bp
    from routes.embarazada_routes import embarazada_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(logout_bp)
    app.register_blueprint(datos_bp)
    app.register_blueprint(direccion_bp)
    app.register_blueprint(sintomas_bp)
    app.register_blueprint(emergencia_bp)
    app.register_blueprint(notificacion_bp)
    app.register_blueprint(geo_bp)
    app.register_blueprint(ambulancia_bp)
    app.register_blueprint(catalogo_bp)
    app.register_blueprint(triage_bp)
    app.register_blueprint(colonias_bp)
    app.register_blueprint(medico_bp)
    app.register_blueprint(recepcion_bp)
    app.register_blueprint(embarazada_bp)

    # ============================
    # ⏱️ SCHEDULER
    # ============================
    iniciar_scheduler(app)

    @app.route("/")
    def home():
        return jsonify({
            "status": "Servidor activo",
            "sistema": "Emergencias Obstétricas"
        })

    return app


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()

    # 🔥 Flask normal (SIN socketio)
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )