import firebase_admin
from firebase_admin import credentials

# se carga el archivo de credenciales generado desde la consola de firebase
# este archivo permite autenticar el servidor para enviar notificaciones o usar servicios de firebase
cred = credentials.Certificate("firebase-key.json")

# se inicializa la aplicacion de firebase usando las credenciales cargadas
# esto habilita el uso de funciones como mensajeria fcm o acceso a otros servicios
firebase_admin.initialize_app(cred)
