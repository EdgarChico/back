from models.unidadmedica import UnidadMedica
from models.medicodisponi import MedicoDisponi
from models.ambulancia import Ambulancia
from models import db
from motor.utils.distancia import haversine
from models.direccion import Direccion

def asignar_recursos(emergencia):
    print(f"\n🧠 Procesando emergencia {emergencia.id} (nivel {emergencia.niveltriage})")

    hospitales = UnidadMedica.query.filter(
        UnidadMedica.etdoperativo == "Activo",
        UnidadMedica.nivelatencion >= emergencia.niveltriage,
        UnidadMedica.ocupacionactual < UnidadMedica.capaciemergen
    ).all()

    candidatos = []

    for h in hospitales:
        dir = Direccion.query.get(h.iddireccion)
        if not dir:
            continue

        distancia = haversine(
            float(emergencia.ubilatitud),
            float(emergencia.ubilongitud),
            float(dir.coorlatitud),
            float(dir.coorlongitud)
        )

        candidatos.append((distancia, h))

    candidatos.sort(key=lambda x: (x[0], -int(x[1].tnginecologo)))

    if not candidatos:
        print("❌ No hay hospitales disponibles")
        return

    hospital = candidatos[0][1]
    emergencia.unidaddestino = hospital.clave
    hospital.ocupacionactual += 1

    print(f"🏥 Hospital asignado: {hospital.nombre}")

    medico = MedicoDisponi.query.filter(
        MedicoDisponi.cvunidad == hospital.clave,
        MedicoDisponi.estado == "Disponible"
    ).order_by(
        MedicoDisponi.pacientesactuales.asc()
    ).first()

    if medico:
        medico.pacientesactuales += 1
        emergencia.medicoasignado = medico.curp
        emergencia.estado = "Medico_asignado"
        print(f"👨‍⚕️ Médico asignado: {medico.curp}")

    if emergencia.niveltriage == 3:
        ambulancia = Ambulancia.query.filter(
            Ambulancia.cvunidad == hospital.clave,
            Ambulancia.estado == "Disponible"
        ).first()

        if ambulancia:
            ambulancia.estado = "En servicio"
            emergencia.idambulancia = ambulancia.numero
            emergencia.estado = "En traslado"
            print(f"🚑 Ambulancia asignada: {ambulancia.numero}")

    db.session.commit()
