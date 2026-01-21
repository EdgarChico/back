from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# =====================================================
# IMPORT ORDER IMPORTA (MUY IMPORTANTE)
# =====================================================
# 1️⃣ Tablas raíz (sin dependencias)
from .estado import Estado

# 2️⃣ Dependientes directos
from .municipio import Municipio
from .colonia import Colonia

# 3️⃣ Dirección / Personas
from .direccion import Direccion
from .persona import Persona
from .usuario import Usuario
from .embarazada import Embarazada

# 4️⃣ Catálogos y emergencias
from .sintoma import Sintoma
from .emergencia import Emergencia
from .emergencia_sintoma import EmergenciaSintoma
from .enfermedadcrocatalago import EnfermedadCroCatalogo
from .enfermedadcronica import EnfermedadCronica

# 5️⃣ Operación
from .unidadmedica import UnidadMedica
from .ambulancia import Ambulancia
from .medico import Medico
from .medicodisponi import MedicoDisponi
from .colatriaje import ColaTriage
from .notificacion import Notificacion
from models.rol import Rol

def init_models(app):
    db.init_app(app)
