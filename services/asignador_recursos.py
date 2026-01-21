from datetime import datetime
import math

from models import db

from models.unidadmedica import UnidadMedica
from models.ambulancia import Ambulancia
from models.medico import Medico
from models.medicodisponi import MedicoDisponi
from models.asignaunidad import AsignaUnidad
from models.detalle_horario import DetalleHorario
from models.horarioexcepcional import HorarioExcepcional
from models.direccion import Direccion

from services.asignador_chofer import asignar_chofer_a_ambulancia


DIAS_MAP = {
    "Monday": "Lunes",
    "Tuesday": "Martes",
    "Wednesday": "Miércoles",
    "Thursday": "Jueves",
    "Friday": "Viernes",
    "Saturday": "Sábado",
    "Sunday": "Domingo"
}


# =====================================================
# 📏 DISTANCIA HAVERSINE
# =====================================================
def calcular_distancia_km(lat1, lng1, lat2, lng2):
    R = 6371  # km
    lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])

    dlat = lat2 - lat1
    dlng = lng2 - lng1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def asignar_recursos(emergencia):
    """
    Asignación COMPLETA y SEGURA de recursos.
    ⚠️ No se modifica ningún estado hasta que TODO sea válido.
    """

    print("\n================= 🏥 INICIO ASIGNACIÓN =================")
    print(f"🆘 Emergencia ID: {getattr(emergencia, 'id', 'N/A')}")
    print(f"🚦 Nivel triaje: {emergencia.niveltriage}")

    resultado = {
        "unidadmedica": None,
        "medico": None,
        "ambulancia": None,
        "chofer": None
    }

    ahora = datetime.now()
    hora_actual = ahora.time()
    dia = DIAS_MAP.get(ahora.strftime("%A"))

    print(f"🕒 Fecha/Hora actual: {ahora} | Día: {dia}")

    # =====================================================
    # 📍 UBICACIÓN DE LA EMERGENCIA
    # =====================================================
    lat_emergencia = emergencia.ubilatitud
    lng_emergencia = emergencia.ubilongitud
    usar_distancia = lat_emergencia is not None and lng_emergencia is not None

    if usar_distancia:
        print(f"📍 Ubicación emergencia: {lat_emergencia}, {lng_emergencia}")
    else:
        print("⚠️ Emergencia sin ubicación GPS, se usará orden normal")

    # =====================================================
    # 1️⃣ UNIDADES MÉDICAS ACTIVAS
    # =====================================================
    unidades = (
        UnidadMedica.query
        .filter_by(etdoperativo="Activo")
        .order_by(UnidadMedica.nivelatencion.desc())
        .all()
    )

    if not unidades:
        print("❌ No hay unidades médicas activas")
        return resultado

    unidades_validas = []

    # =====================================================
    # 2️⃣ ITERAR UNIDADES
    # =====================================================
    for unidad in unidades:
        print(f"\n🏥 Evaluando unidad: {unidad.nombre} ({unidad.clave})")

        if unidad.ocupacionactual >= unidad.numconsultorios:
            print("   ❌ Unidad sin capacidad hospitalaria")
            continue

        # =================================================
        # 3️⃣ MÉDICOS DISPONIBLES
        # =================================================
        print("   🔍 Buscando médicos disponibles con validación de horario...")

        medicos_disponibles = (
            MedicoDisponi.query
            .filter_by(
                cvunidad=unidad.clave,
                estado="Disponible",
                capacpacientes=0
            )
            .order_by(MedicoDisponi.pacientesactuales.asc())
            .all()
        )

        if not medicos_disponibles:
            print("   ❌ No hay médicos disponibles en esta unidad")
            continue

        medico_seleccionado = None
        medico_disponi = None

        for md in medicos_disponibles:
            print(
                f"\n   ➡️ Evaluando médico {md.curp} | "
                f"estado={md.estado} | "
                f"pacientesactuales={md.pacientesactuales} | "
                f"capacpacientes={md.capacpacientes}"
            )

            asignacion_activa = AsignaUnidad.query.filter_by(
                asignado=md.curp,
                cvunidad=unidad.clave,
                activa=True
            ).first()

            if not asignacion_activa:
                print("      ❌ Rechazado: sin asignación activa")
                continue

            print(f"      ✔️ Asignación activa ID={asignacion_activa.id}")

            medico = Medico.query.filter_by(
                curp=md.curp,
                activo=True
            ).first()

            if not medico:
                print("      ❌ Rechazado: médico inactivo")
                continue

            print("      ✔️ Médico activo")

            horarios = DetalleHorario.query.filter_by(
                asignacion_id=asignacion_activa.id,
                diasemana=dia
            ).all()

            if not horarios:
                print("      ❌ Rechazado: no tiene horario asignado hoy")
                continue

            dentro_horario = False
            print("      📆 Horarios del día:")

            for h in horarios:
                print(f"         - {h.horaini} → {h.horafin}")
                if h.horaini <= h.horafin:
                    if h.horaini <= hora_actual <= h.horafin:
                        dentro_horario = True
                else:
                    if hora_actual >= h.horaini or hora_actual <= h.horafin:
                        dentro_horario = True

            if not dentro_horario:
                print(f"      ❌ Rechazado: fuera de horario ({hora_actual})")
                continue

            print("      ✔️ Dentro de horario laboral")

            excepcion = HorarioExcepcional.query.filter(
                HorarioExcepcional.curpusuario == md.curp,
                HorarioExcepcional.aprobado.is_(True),
                HorarioExcepcional.feinicio <= ahora.date(),
                HorarioExcepcional.fefin >= ahora.date()
            ).first()

            if excepcion:
                print(
                    f"      ❌ Rechazado: excepción activa "
                    f"({excepcion.tipoexcepcion})"
                )
                continue

            print("      ✔️ Sin excepciones de horario")

            medico_seleccionado = medico
            medico_disponi = md
            print(f"      ✅ MÉDICO SELECCIONADO: {md.curp}")
            break

        if not medico_seleccionado:
            print("   ❌ Ningún médico pasó todas las validaciones")
            continue

        # =================================================
        # 4️⃣ AMBULANCIA (SOLO ROJO)
        # =================================================
        ambulancia = None
        chofer_curp = None

        if emergencia.niveltriage == 3:
            print("🚨 Emergencia ROJA → buscando ambulancia")

            ambulancias = Ambulancia.query.filter_by(
                cvunidad=unidad.clave,
                estado="Disponible"
            ).all()

            for amb in ambulancias:
                print(f"🚑 Evaluando ambulancia {amb.numero}")
                chofer_curp = asignar_chofer_a_ambulancia(amb.numero)
                if chofer_curp:
                    ambulancia = amb
                    print(f"      ✅ Ambulancia {amb.numero} con chofer {chofer_curp}")
                    break

            if not ambulancia:
                print("   ❌ No se encontró ambulancia válida")
                continue
        else:
            print("ℹ️ Emergencia NO roja → sin ambulancia")

        # =================================================
        # 📏 DISTANCIA HOSPITAL
        # =================================================
        distancia_km = None
        if usar_distancia and unidad.iddireccion:
            direccion = Direccion.query.get(unidad.iddireccion)
            if direccion and direccion.coorlatitud and direccion.coorlongitud:
                distancia_km = calcular_distancia_km(
                    lat_emergencia,
                    lng_emergencia,
                    float(direccion.coorlatitud),
                    float(direccion.coorlongitud),
                )
                print(f"📏 Distancia a {unidad.nombre}: {distancia_km:.2f} km")
            else:
                print("⚠️ Unidad sin coordenadas")

        unidades_validas.append({
            "unidad": unidad,
            "medico": medico_seleccionado,
            "medico_disponi": medico_disponi,
            "ambulancia": ambulancia,
            "chofer": chofer_curp,
            "distancia": distancia_km
        })

    if not unidades_validas:
        print("❌ NO SE PUDO ASIGNAR RECURSOS")
        print("====================================================\n")
        return resultado

    # =================================================
    # 📏 SELECCIÓN POR DISTANCIA
    # =================================================
    if usar_distancia:
        print("\n📊 Comparando hospitales por distancia...")
        unidades_validas.sort(
            key=lambda x: x["distancia"]
            if x["distancia"] is not None else float("inf")
        )

    seleccion = unidades_validas[0]
    unidad = seleccion["unidad"]
    medico_seleccionado = seleccion["medico"]
    medico_disponi = seleccion["medico_disponi"]
    ambulancia = seleccion["ambulancia"]
    chofer_curp = seleccion["chofer"]

    # =================================================
    # 5️⃣ CONFIRMACIÓN FINAL
    # =================================================
    print("✅ Confirmando asignación FINAL")

    emergencia.unidaddestino = unidad.clave
    emergencia.medicoasignado = medico_seleccionado.curp
    emergencia.estado = "Medico_asignado"

    unidad.ocupacionactual += 1

    medico_disponi.capacpacientes = 1
    medico_disponi.estado = "Ocupado"
    medico_disponi.pacientesactuales += 1
    medico_disponi.fechahora = db.func.now()

    if ambulancia:
        ambulancia.estado = "En servicio"
        emergencia.idambulancia = ambulancia.numero

    resultado["unidadmedica"] = unidad.nombre
    resultado["medico"] = medico_seleccionado.curp
    resultado["ambulancia"] = ambulancia.numero if ambulancia else None
    resultado["chofer"] = chofer_curp

    db.session.commit()

    print("🎉 ASIGNACIÓN COMPLETADA CORRECTAMENTE")
    print("====================================================\n")

    return resultado
