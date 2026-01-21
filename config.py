import os
from dotenv import load_dotenv
from datetime import timedelta

# se cargan las variables de entorno definidas en el archivo .env
load_dotenv()

class Config:
    # configura la cadena de conexion a la base de datos postgresql usando variables de entorno
    SQLALCHEMY_DATABASE_URI = (
        f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )

    # desactiva el seguimiento de modificaciones de sqlalchemy para evitar consumo innecesario
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # clave secreta usada por flask para firmar sesiones internas
    SECRET_KEY = os.getenv("SECRET_KEY")

    # clave especifica usada por jwt para firmar tokens de acceso
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

    # tiempo de expiracion por defecto para los tokens jwt
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # clave usada para enviar correos mediante el servicio resend
    RESEND_API_KEY = os.getenv("RESEND_API_KEY")
