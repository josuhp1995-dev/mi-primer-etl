import sqlite3
import pandas as pd
import requests


def extraer_datos():
    """1. EXTRAER: Trae el clima actual desde una API gratuita."""
    url = "https://api.open-meteo.com/v1/forecast?latitude=40.4168&longitude=-3.7038&current_weather=true"
    respuesta = requests.get(url)

    if respuesta.status_code == 200:
        print("✅ Datos extraídos con éxito de la API.")
        return respuesta.json()["current_weather"]
    else:
        raise Exception("❌ Error al consultar la API")


def transformar_datos(datos_raw):
    """2. TRANSFORMAR: Limpia los datos y los organiza."""
    df = pd.DataFrame([datos_raw])

    # Seleccionar solo las columnas que nos interesan
    df = df[["time", "temperature", "windspeed"]]

    # Renombrar columnas al español
    df.columns = ["fecha_hora", "temperatura_c", "velocidad_viento_kmh"]

    # Convertir el texto a formato de fecha real
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"])

    print("✅ Datos transformados correctamente.")
    return df


def cargar_datos(df):
    """3. CARGAR: Guarda los datos en una base de datos local SQLite."""
    conexion = sqlite3.connect("clima.db")
    # Guardar en la tabla 'madrid_clima'
    df.to_sql("madrid_clima", conexion, if_exists="append", index=False)
    conexion.close()
    print("✅ Datos guardados en la base de datos 'clima.db'.")


# --- EJECUCIÓN DEL PIPELINE ---
if __name__ == "__main__":
    print("🚀 Iniciando pipeline ETL...")
    datos = extraer_datos()
    datos_limpios = transformar_datos(datos)
    cargar_datos(datos_limpios)
    print("🎉 ¡Pipeline finalizado con éxito!")