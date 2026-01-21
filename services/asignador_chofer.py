from datetime import datetime

from models.asignaunidad import AsignaUnidad
from models.detalle_horario import DetalleHorario
from models.horarioexcepcional import HorarioExcepcional
from models.medico import Medico
from models.persona import Persona


DIAS_MAP = {
    "Monday": "Lunes",
    "Tuesday": "Martes",
    "Wednesday": "Miércoles",
    "Thursday": "Jueves",
    "Friday": "Viernes",
    "Saturday": "Sábado",
    "Sunday": "Domingo"
}


def asignar_chofer_a_ambulancia(ambulancia_id):
    print(f"\n🔎 Buscando chofer para ambulancia {ambulancia_id}")

    ahora = datetime.now()
    dia = DIAS_MAP.get(ahora.strftime("%A"))
    hora_actual = ahora.time()

    print(f"🕒 Fecha/Hora actual: {ahora} | Día: {dia}")

    # =====================================================
    # 1️⃣ ASIGNACIONES ACTIVAS A ESA AMBULANCIA
    # =====================================================
    asignaciones = AsignaUnidad.query.filter_by(
        idambulancia=ambulancia_id,
        activa=True
    ).all()

    print(f"📋 Asignaciones activas encontradas: {len(asignaciones)}")

    if not asignaciones:
        print("❌ La ambulancia no tiene personal asignado")
        return None

    # =====================================================
    # 2️⃣ EVALUAR CADA PERSONA ASIGNADA
    # =====================================================
    for asignacion in asignaciones:
        curp = asignacion.asignado
        print(f"\n➡️ Evaluando posible chofer: {curp}")

        # -------------------------------------------------
        # 2.1 Validar que exista como médico Rescate y activo
        # -------------------------------------------------
        chofer = Medico.query.filter_by(
            curp=curp,
            activo=True,
            especialidad="Rescate"
        ).first()

        if not chofer:
            print("   ❌ Rechazado: no es Rescate o está inactivo")
            continue

        print("   ✔️ Médico Rescate activo")

        # -------------------------------------------------
        # 2.2 Horario normal (detalle_horario)
        # -------------------------------------------------
        horarios = DetalleHorario.query.filter_by(
            asignacion_id=asignacion.id,
            diasemana=dia
        ).all()

        if not horarios:
            print("   ❌ Rechazado: no tiene horario asignado hoy")
            continue

        print(f"   📆 Horarios encontrados para {dia}:")
        dentro_horario = False

        for h in horarios:
            print(f"      - {h.horaini} → {h.horafin}")

            # Caso normal
            if h.horaini <= h.horafin:
                if h.horaini <= hora_actual <= h.horafin:
                    dentro_horario = True
            else:
                # Cruce de medianoche (ej. 20:00 → 06:00)
                if hora_actual >= h.horaini or hora_actual <= h.horafin:
                    dentro_horario = True

        if not dentro_horario:
            print(f"   ❌ Rechazado: fuera de horario | Hora actual {hora_actual}")
            continue

        print("   ✔️ Dentro de horario laboral")

        # -------------------------------------------------
        # 2.3 Excepciones aprobadas (descanso, permiso, etc.)
        # -------------------------------------------------
        excepcion = HorarioExcepcional.query.filter(
            HorarioExcepcional.curpusuario == curp,
            HorarioExcepcional.aprobado.is_(True),
            HorarioExcepcional.feinicio <= ahora.date(),
            HorarioExcepcional.fefin >= ahora.date()
        ).first()

        if excepcion:
            print("   ❌ Rechazado: tiene excepción activa")
            continue

        # =====================================================
        # ✅ CHOFER VÁLIDO
        # =====================================================
        print(f"✅ Chofer asignado correctamente: {curp}")
        return curp

    print("❌ Ningún chofer cumplió las condiciones para esta ambulancia")
    return None