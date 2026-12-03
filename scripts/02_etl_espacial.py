import os
import sys
from pathlib import Path

gdal_data = Path(sys.prefix) / "Library" / "share" / "gdal"
if gdal_data.exists():
    os.environ["GDAL_DATA"] = str(gdal_data)

import geopandas as gpd
import pandas as pd
import requests
import urllib3


# El servidor municipal presenta un certificado que Python no reconoce.
# Esto desactiva el aviso asociado a verify=False.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# 1. Rutas
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

csv_path = RAW_DIR / "vv_canarias.csv"

barrios_url = (
    "https://sit.laspalmasgc.es/server/rest/services/opendata/"
    "barrios/MapServer/0/query"
    "?where=1%3D1&outFields=*&f=geojson"
)


# 2. Descargar la capa oficial de barrios
print("1. Descargando capa oficial de barrios con nombres...")

try:
    response = requests.get(
        barrios_url,
        timeout=60,
        verify=False,
    )
    response.raise_for_status()
    barrios_geojson = response.json()
except requests.RequestException as error:
    raise RuntimeError(
        f"No se pudo descargar la capa de barrios: {error}"
    ) from error
except ValueError as error:
    raise RuntimeError(
        "El servidor no devolvió una respuesta JSON válida."
    ) from error

if "features" not in barrios_geojson:
    raise RuntimeError(
        "La respuesta del servidor no contiene la clave 'features'. "
        f"Claves recibidas: {list(barrios_geojson.keys())}"
    )

gdf_barrios = gpd.GeoDataFrame.from_features(
    barrios_geojson["features"],
    crs="EPSG:4326",
)

if gdf_barrios.empty:
    raise RuntimeError("La descarga no contiene polígonos de barrios.")

print("Columnas oficiales de barrios:", gdf_barrios.columns.tolist())
print(gdf_barrios.drop(columns="geometry").head(3), "\n")

# Guardar la capa original localmente.
gdf_barrios.to_file(
    RAW_DIR / "barrios_lpgc_oficial.geojson",
    driver="GeoJSON",
)


# 3. Cargar y filtrar el CSV de Viviendas Vacacionales
print("2. Cargando y filtrando Viviendas Vacacionales de LPGC...")

if not csv_path.exists():
    raise FileNotFoundError(
        f"No se encontró el archivo CSV: {csv_path.resolve()}"
    )

df_vv = pd.read_csv(
    csv_path,
    sep=";",
    encoding="utf-8",
)

columnas_requeridas = {
    "direccion_municipio_nombre",
    "longitud",
    "latitud",
    "plazas",
}
columnas_faltantes = columnas_requeridas - set(df_vv.columns)

if columnas_faltantes:
    raise ValueError(
        "Faltan columnas requeridas en el CSV: "
        f"{sorted(columnas_faltantes)}"
    )

# Filtrar por municipio, normalizando mayúsculas y espacios.
municipio = (
    df_vv["direccion_municipio_nombre"]
    .fillna("")
    .astype(str)
    .str.upper()
    .str.strip()
)

df_lpgc = df_vv[
    municipio.str.contains(
        "PALMAS DE GRAN CANARIA",
        regex=False,
    )
].copy()

# Convertir coordenadas y plazas a números.
for col in ["longitud", "latitud", "plazas"]:
    df_lpgc[col] = pd.to_numeric(
        df_lpgc[col]
        .astype(str)
        .str.replace(",", ".", regex=False),
        errors="coerce",
    )

# Quitar registros sin coordenadas y limitar el área a Gran Canaria.
df_lpgc = df_lpgc.dropna(subset=["longitud", "latitud"])

df_lpgc = df_lpgc[
    df_lpgc["longitud"].between(-16.0, -15.0)
    & df_lpgc["latitud"].between(27.5, 28.5)
].copy()

print(f"Viviendas vacacionales válidas en LPGC: {len(df_lpgc)}\n")


# 4. Crear los puntos y proyectarlos a UTM 28N
gdf_vv = gpd.GeoDataFrame(
    df_lpgc,
    geometry=gpd.points_from_xy(
        df_lpgc["longitud"],
        df_lpgc["latitud"],
    ),
    crs="EPSG:4326",
).to_crs("EPSG:32628")

gdf_barrios_utm = gdf_barrios.to_crs("EPSG:32628")

# Calcular la superficie de cada barrio en kilómetros cuadrados.
gdf_barrios_utm["area_km2"] = (
    gdf_barrios_utm.geometry.area / 1_000_000
)


# 5. Asignar las viviendas a los barrios mediante cruce espacial
print("3. Realizando cruce espacial (sjoin)...")

vv_con_barrio = gpd.sjoin(
    gdf_vv,
    gdf_barrios_utm,
    how="inner",
    predicate="within",
)

print(f"Viviendas asignadas a un barrio: {len(vv_con_barrio)}\n")


# 6. Preparar tablas limpias para Modelo en Estrella en Power BI
# Mapeo oficial de nombres de los 5 distritos de LPGC
nombres_distritos = {
    1: "Vegueta, Cono Sur y Tafira",
    2: "Centro",
    3: "Isleta - Puerto - Guanarteme",
    4: "Ciudad Alta",
    5: "Tamaraceite - San Lorenzo - Tenoya",
}
gdf_barrios_utm["Distrito"] = (
    gdf_barrios_utm["DIST_CO_ID"].map(nombres_distritos).fillna("Sin distrito")
)
gdf_barrios_utm["Barrio"] = gdf_barrios_utm["NUCL_DS_NOMBRE"].str.title()

# A) Tabla Dimensión: dim_barrios.csv (incluye todos los barrios, tengan o no VV)
dim_barrios = gdf_barrios_utm[
    ["OBJECTID", "NUCL_CO_ID", "Barrio", "DIST_CO_ID", "Distrito", "area_km2"]
].copy()
dim_barrios.to_csv(
    PROCESSED_DIR / "dim_barrios.csv", index=False, sep=";", encoding="utf-8-sig"
)

# B) Tabla de Hechos: fact_viviendas_vacacionales.csv (limpia, sin columnas duplicadas de barrios)
cols_vv = [
    "establecimiento_id",
    "establecimiento_nombre_comercial",
    "direccion_codigo_postal",
    "numero_dormitorios_individuales_explotacion",
    "numero_dormitorios_dobles_explotacion",
    "plazas",
    "longitud",
    "latitud",
    "OBJECTID",
]
df_export_vv = pd.DataFrame(vv_con_barrio[cols_vv])
df_export_vv.to_csv(
    PROCESSED_DIR / "fact_viviendas_vacacionales.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig",
)

# C) Capa geográfica en WGS84 (GeoJSON) para convertir a TopoJSON o usar en QGIS/Azure Maps
gdf_barrios_wgs84 = gdf_barrios_utm[
    ["OBJECTID", "Barrio", "Distrito", "area_km2", "geometry"]
].to_crs("EPSG:4326")
gdf_barrios_wgs84.to_file(
    PROCESSED_DIR / "barrios_lpgc_powerbi.geojson", driver="GeoJSON"
)

print("¡Tablas de modelo en estrella y GeoJSON exportados con éxito!")


