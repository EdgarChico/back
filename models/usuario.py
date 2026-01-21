from models import db


class Usuario(db.Model):
    __tablename__ = "usuario"

    # ==========================
    # 🔑 CLAVE PRIMARIA
    # ==========================
    curp = db.Column(
        db.String(18),
        db.ForeignKey("persona.curp"),
        primary_key=True
    )

    username = db.Column(
        db.String(18),
        nullable=False,
        unique=True
    )

    contrasena = db.Column(
        db.String(255),
        nullable=False
    )

    etdusuario = db.Column(
        db.Enum(
            "Pendiente",
            "Validado",
            "Suspendido",
            "Rechazado",
            name="estado_usuario"
        ),
        nullable=False,
        server_default="Pendiente"
    )

    fecvalidacion = db.Column(db.DateTime)
    ultimoacceso = db.Column(db.DateTime)

    # 👤 QUIÉN VALIDÓ AL USUARIO
    validadopor = db.Column(
        db.String(18),
        db.ForeignKey("persona.curp"),
        nullable=True
    )

    fcm_token = db.Column(db.Text)

    # ==========================
    # 🔗 RELACIONES (CLAVE)
    # ==========================

    # Relación PRINCIPAL usuario ↔ persona
    persona = db.relationship(
        "Persona",
        foreign_keys=[curp],
        back_populates="usuario",
        uselist=False
    )

    # Relación secundaria (quién validó)
    persona_validador = db.relationship(
        "Persona",
        foreign_keys=[validadopor],
        backref="usuarios_validados"
    )

    def __repr__(self):
        return f"<Usuario {self.username} ({self.etdusuario})>"