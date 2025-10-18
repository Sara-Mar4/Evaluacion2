import os
import requests

API_KEY = os.getenv("GRAPHHOPPER_KEY") or input("f41dd7ec-0294-42d5-a52a-376dc96ef515: ").strip()
GEOCODE_URL = "https://graphhopper.com/api/1/geocode"
ROUTE_URL = "https://graphhopper.com/api/1/route"

def redondear(valor, dec=2):
    try:
        return round(float(valor), dec)
    except Exception:
        return valor

def ms_a_minutos(ms):
    return ms / 1000.0 / 60.0

def geocodificar(texto):
    params = {
        "q": texto,
        "locale": "es",
        "limit": 1,
        "key": API_KEY
    }
    r = requests.get(GEOCODE_URL, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    hits = data.get("hits", [])
    if not hits:
        return None
    p = hits[0].get("point", {})
    return (p.get("lat"), p.get("lng"))

def rutear(origen_ll, destino_ll):
    
    o_lat, o_lng = origen_ll
    d_lat, d_lng = destino_ll

    params = {
        "key": API_KEY,
        "locale": "es",
        "points_encoded": "false",
        "instructions": "true"
    }
    payload = {
        "profile": "car",                 # perfil de enrutamiento (auto)
        "points": [
            [o_lng, o_lat],               # [lon, lat]
            [d_lng, d_lat]                # [lon, lat]
        ]
    }
    r = requests.post(ROUTE_URL, params=params, json=payload, timeout=30)
    r.raise_for_status()
    return r.json()


print("\n*** Planificador de viaje (GraphHopper) — Español ***")
print("Escribe 's' o 'salir' para terminar.\n")

while True:
    origen = input("Origen (dirección o lugar): ").strip()
    if origen.lower() in ("s", "salir"):
        break
    destino = input("Destino (dirección o lugar): ").strip()
    if destino.lower() in ("s", "salir"):
        break

    try:
        print("Geocodificando direcciones...")
        o = geocodificar(origen)
        d = geocodificar(destino)
        if not o or not d:
            print("No se pudo geocodificar alguna dirección. Intenta ser más específica.\n")
            continue

        print(f"Origen: {origen} -> ({redondear(o[0],2)}, {redondear(o[1],2)})")
        print(f"Destino: {destino} -> ({redondear(d[0],2)}, {redondear(d[1],2)})")


        print("Calculando ruta óptima...")
        data = rutear(o, d)
        paths = data.get("paths", [])
        if not paths:
            print("No se encontró una ruta para los puntos indicados.\n")
            continue

        ruta = paths[0]
        distancia_km = redondear(ruta.get("distance", 0) / 1000.0, 2)
        tiempo_min = redondear(ms_a_minutos(ruta.get("time", 0)), 2)

        print("\nResumen del viaje:")
        print(f" - Distancia: {distancia_km} km")
        print(f" - Tiempo estimado: {tiempo_min} min")

        
        instrucciones = None
        instr = ruta.get("instructions")
        if isinstance(instr, dict):
            instrucciones = instr.get("instructions")
        elif isinstance(instr, list):
            instrucciones = instr

        if instrucciones:
            print("\nInstrucciones paso a paso (narrativa):")
            for idx, step in enumerate(instrucciones, start=1):
                texto = step.get("text", "(sin texto)")
                d_km = redondear(step.get("distance", 0) / 1000.0, 2)
                t_min = redondear(ms_a_minutos(step.get("time", 0)), 2)
                print(f" {idx}. {texto} — {d_km} km, {t_min} min")
        else:
            print("No se recibieron instrucciones detalladas.")

        print("\nRuta completada.\n")

    except requests.HTTPError as e:
        print(f"Error HTTP: {e.response.status_code} -> {e.response.text[:200]}\n")
    except Exception as e:
        print(f"Error: {e}\n")

print("Programa finalizado. ¡Gracias!")

