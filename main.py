import sqlite3
from datetime import datetime, timezone

import pandas as pd
import requests

# Capitales de provincia de toda España (más Ceuta y Melilla): (nombre, latitud, longitud)
CIUDADES = [
    ("A Coruña", 43.3623, -8.4115), ("Vitoria-Gasteiz", 42.8467, -2.6716),
    ("Albacete", 38.9943, -1.8585), ("Alicante", 38.3452, -0.4810),
    ("Almería", 36.8340, -2.4637), ("Oviedo", 43.3614, -5.8593),
    ("Ávila", 40.6564, -4.6818), ("Badajoz", 38.8794, -6.9707),
    ("Palma", 39.5696, 2.6502), ("Barcelona", 41.3874, 2.1686),
    ("Burgos", 42.3439, -3.6969), ("Cáceres", 39.4753, -6.3724),
    ("Cádiz", 36.5271, -6.2886), ("Santander", 43.4623, -3.8100),
    ("Castellón de la Plana", 39.9864, -0.0513), ("Ciudad Real", 38.9863, -3.9291),
    ("Córdoba", 37.8882, -4.7794), ("Cuenca", 40.0704, -2.1374),
    ("Girona", 41.9794, 2.8214), ("Granada", 37.1773, -3.5986),
    ("Guadalajara", 40.6333, -3.1667), ("San Sebastián", 43.3183, -1.9812),
    ("Huelva", 37.2614, -6.9447), ("Huesca", 42.1401, -0.4089),
    ("Jaén", 37.7796, -3.7849), ("Logroño", 42.4627, -2.4449),
    ("Las Palmas de Gran Canaria", 28.1235, -15.4363), ("León", 42.5987, -5.5671),
    ("Lleida", 41.6176, 0.6200), ("Lugo", 43.0097, -7.5568),
    ("Madrid", 40.4168, -3.7038), ("Málaga", 36.7213, -4.4214),
    ("Murcia", 37.9922, -1.1307), ("Pamplona", 42.8125, -1.6458),
    ("Ourense", 42.3358, -7.8639), ("Palencia", 42.0096, -4.5288),
    ("Pontevedra", 42.4310, -8.6444), ("Salamanca", 40.9701, -5.6635),
    ("Santa Cruz de Tenerife", 28.4636, -16.2518), ("Segovia", 40.9429, -4.1088),
    ("Sevilla", 37.3891, -5.9845), ("Soria", 41.7664, -2.4790),
    ("Tarragona", 41.1189, 1.2445), ("Teruel", 40.3456, -1.1065),
    ("Toledo", 39.8628, -4.0273), ("Valencia", 39.4699, -0.3763),
    ("Valladolid", 41.6523, -4.7245), ("Bilbao", 43.2630, -2.9350),
    ("Zamora", 41.5035, -5.7440), ("Zaragoza", 41.6488, -0.8891),
    ("Ceuta", 35.8894, -5.3213), ("Melilla", 35.2923, -2.9381),
]


def extraer_datos():
    """1. EXTRAER: Trae el clima actual de cada ciudad (una petición por ciudad)."""
    url = "https://api.open-meteo.com/v1/forecast"
    datos = []
    sesion = requests.Session()

    for nombre, lat, lon in CIUDADES:
        params = {
            "latitude": lat,
            "longitude": lon,
            # 'current' da el dato en tiempo real (se actualiza cada 15 min)
            "current": "temperature_2m,wind_speed_10m",
            "timezone": "auto",  # hora local de cada ciudad (incluye Canarias)
        }
        try:
            respuesta = sesion.get(url, params=params, timeout=30)
            respuesta.raise_for_status()
            dato = respuesta.json()
            dato["ciudad"] = nombre
            datos.append(dato)
        except Exception as e:
            print(f"⚠️ No se pudo obtener {nombre}: {e}")

    if not datos:
        raise Exception("❌ No se pudo extraer ninguna ciudad de la API")

    print(f"✅ Datos extraídos con éxito de la API ({len(datos)}/{len(CIUDADES)} ciudades).")
    return datos


def transformar_datos(datos_raw):
    """2. TRANSFORMAR: Limpia los datos y los organiza."""
    filas = []
    ahora_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    coords = {n: (la, lo) for n, la, lo in CIUDADES}
    for dato in datos_raw:
        actual = dato["current"]
        nombre = dato["ciudad"]
        filas.append({
            "ciudad": nombre,
            "latitud": coords[nombre][0],
            "longitud": coords[nombre][1],
            "fecha_hora": actual["time"],
            "temperatura_c": actual["temperature_2m"],
            "velocidad_viento_kmh": actual["wind_speed_10m"],
            "extraido_en_utc": ahora_utc,
        })

    df = pd.DataFrame(filas)

    # Convertir el texto a formato de fecha real
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])

    print("✅ Datos transformados correctamente.")
    return df


def cargar_datos(df):
    """3. CARGAR: Guarda los datos en una base de datos local SQLite."""
    conexion = sqlite3.connect("clima.db")
    # Guardar en la tabla 'espana_clima'
    df.to_sql("espana_clima", conexion, if_exists="append", index=False)
    conexion.close()
    print("✅ Datos guardados en la base de datos 'clima.db'.")


def mostrar_malaga(df):
    """Muestra el tiempo real de Málaga recién extraído."""
    m = df[df["ciudad"] == "Málaga"].iloc[0]
    print(
        f"\n📍 Málaga ahora mismo ({m['fecha_hora']:%d/%m/%Y %H:%M}): "
        f"{m['temperatura_c']} °C, viento {m['velocidad_viento_kmh']} km/h\n"
    )


# --- EJECUCIÓN DEL PIPELINE ---
if __name__ == "__main__":
    print("🚀 Iniciando pipeline ETL...")
    datos = extraer_datos()
    datos_limpios = transformar_datos(datos)
    cargar_datos(datos_limpios)
    mostrar_malaga(datos_limpios)
    print("🎉 ¡Pipeline finalizado con éxito!")
