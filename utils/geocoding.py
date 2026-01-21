import requests

def obtener_direccion_desde_gps(lat, lng):
    """
    Usa OpenStreetMap Nominatim para obtener dirección legible
    a partir de latitud y longitud
    """
    try:
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            "lat": lat,
            "lon": lng,
            "format": "json",
            "zoom": 18,
            "addressdetails": 1
        }

        headers = {
            "User-Agent": "SistemaEmergenciasObstetricas/1.0"
        }

        res = requests.get(url, params=params, headers=headers, timeout=5)

        if res.status_code != 200:
            return None

        data = res.json()
        return data.get("display_name")

    except Exception as e:
        print("Error geocoding:", e)
        return None
