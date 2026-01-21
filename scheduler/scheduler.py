# scheduler.py
import time
import threading

from sqlalchemy.orm import scoped_session, sessionmaker

from models import db
from models.colatriaje import ColaTriage
from models.emergencia import Emergencia
from models.sintoma import Sintoma
from models.emergencia_sintoma import EmergenciaSintoma

from services.asignador_recursos import asignar_recursos
from push_service import enviar_notificacion_a_roles


# =========================
# MAPAS
# =========================
TRIAGE_MAP = {
    "rojo": 3,
    "amarillo": 2,
    "verde": 1
}

NIVELES_TEXTO = {
    1: "🟢 VERDE",
    2: "🟡 AMARILLO",
    3: "🔴 ROJO"
}


# =========================
# VALIDACIÓN ASIGNACIÓN
# =========================
def asignacion_completa(resultado):
    if not resultado:
        return False
    if not resultado.get("unidadmedica"):
        return False
    if not resultado.get("medico"):
        return False
    if resultado.get("ambulancia") is not None and not resultado.get("chofer"):
        return False
    return True


# =========================
# PROCESAR COLA
# =========================
def procesar_cola_triaje(app):
    with app.app_context():

        # 🔐 SESIÓN AISLADA (YA DENTRO DEL CONTEXTO)
        Session = scoped_session(sessionmaker(bind=db.engine))
        session = Session()

        try:
            casos = session.query(ColaTriage).all()
            if not casos:
                return

            print(f"\n🧠 Procesando cola de triaje ({len(casos)} casos)")

            for caso in casos:
                try:
                    print(f"\n➡️ Creando emergencia para {caso.curp}")

                    emergencia = Emergencia(
                        embarazada=caso.curp,
                        niveltriage=TRIAGE_MAP.get(caso.triaje),
                        prioridad_interna=caso.prioridad_interna,
                        ubilatitud=caso.latitud,
                        ubilongitud=caso.longitud,
                        directexto=caso.directexto,
                        razon_motor=caso.razon
                    )

                    session.add(emergencia)
                    session.flush()

                    # === síntomas ===
                    for nombre in caso.sintomas or []:
                        sintoma = session.query(Sintoma).filter_by(nombre=nombre).first()
                        if sintoma:
                            session.add(
                                EmergenciaSintoma(
                                    idemergencia=emergencia.id,
                                    idsintoma=sintoma.id,
                                    horainicio=emergencia.horaini
                                )
                            )

                    print("🏥 Iniciando asignación de recursos")
                    resultado = asignar_recursos(emergencia)

                    if not asignacion_completa(resultado):
                        print("⚠️ Asignación incompleta")
                        session.rollback()
                        continue

                    print("🔔 Enviando notificaciones push")

                    nivel_texto = NIVELES_TEXTO.get(
                        emergencia.niveltriage, "⚠️ INDEFINIDO"
                    )

                    titulo = f"🚨 Emergencia {nivel_texto}"
                    cuerpo = (
                        f"Paciente: {caso.curp}\n"
                        f"Motivo: {caso.razon}\n"
                        f"Dirección: {caso.directexto}"
                    )

                    enviar_notificacion_a_roles(
                        emergencia=emergencia,
                        titulo=titulo,
                        cuerpo=cuerpo,
                        roles=[3, 6]
                    )

                    session.delete(caso)
                    session.commit()

                    print("🎉 Emergencia procesada y notificada")

                except Exception as e:
                    session.rollback()
                    print("❌ Error procesando caso:", e)

        finally:
            # 🧹 limpieza OBLIGATORIA
            session.close()
            Session.remove()



# =========================
# INICIAR SCHEDULER
# =========================
def iniciar_scheduler(app):
    print("⏱️ Scheduler de triaje iniciado (cada 5 segundos)")

    def loop():
        while True:
            procesar_cola_triaje(app)
            time.sleep(5)

    threading.Thread(target=loop, daemon=True).start()
