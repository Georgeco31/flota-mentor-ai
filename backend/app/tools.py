import math
import unicodedata
from datetime import datetime, timezone
import httpx
from langchain.tools import tool

CITIES = {"manta": (-0.95, -80.73), "quito": (-0.18, -78.47),
          "guayaquil": (-2.17, -79.92), "cuenca": (-2.9, -79.0),
          "ambato": (-1.25, -78.62), "loja": (-3.99, -79.2)}

@tool
def calcular_costo_operativo(distancia_km: float, rendimiento_km_l: float,
                             precio_usd_l: float, otros_costos_usd: float = 0) -> dict:
    """Estima litros, gasto y costo/km con valores explícitos del usuario; precio en USD/litro."""
    values = [distancia_km, rendimiento_km_l, precio_usd_l, otros_costos_usd]
    if not all(math.isfinite(x) for x in values) or distancia_km <= 0 or rendimiento_km_l <= 0 or min(precio_usd_l, otros_costos_usd) < 0:
        return {"error": "Indica valores finitos, distancia y rendimiento positivos y costos no negativos."}
    litros = distancia_km / rendimiento_km_l
    total = litros * precio_usd_l + otros_costos_usd
    return {"litros_estimados": round(litros, 3), "total_usd": round(total, 2),
            "usd_por_km": round(total / distancia_km, 4), "rendimiento_km_l": rendimiento_km_l,
            "tipo": "estimación con valores aportados"}

@tool
async def consultar_pronostico(ciudad: str) -> dict:
    """Consulta un pronóstico de hoy y mañana en Manta, Quito, Guayaquil, Cuenca, Ambato o Loja, Ecuador."""
    name = ''.join(c for c in unicodedata.normalize('NFD', ciudad.lower().strip()) if unicodedata.category(c) != 'Mn')
    if name not in CITIES:
        return {"error": "Ubicación no disponible. Ciudades: " + ', '.join(CITIES)}
    lat, lon = CITIES[name]
    try:
        async with httpx.AsyncClient(timeout=12) as client:
            response = await client.get('https://api.open-meteo.com/v1/forecast', params={
                "latitude": lat, "longitude": lon, "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
                "forecast_days": 2, "timezone": "America/Guayaquil"})
            response.raise_for_status()
            body = response.json()
        return {"ubicacion": name + ', Ecuador', "tipo": "pronóstico, no observación",
                "daily": body['daily'], "unidades": body['daily_units'],
                "fuente": "https://open-meteo.com/", "consulta": datetime.now(timezone.utc).isoformat()}
    except (httpx.HTTPError, ValueError, KeyError):
        return {"error": "Pronóstico temporalmente no disponible; no se han estimado datos."}
