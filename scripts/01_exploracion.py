from pathlib import Path
import geopandas as gpd
import pandas as pd

# 1. Definir rutas relativas (buena práctica para GitHub)
RAW_DIR = Path("data/raw")
# Ajusta el nombre si tu CSV conserva el nombre largo original
csv_path = next(RAW_DIR.glob("vv_canarias*.csv"))
shp_path = RAW_DIR / "barrios_lpgc.shp"

# 2. Cargar capa de barrios (Shapefile)
print("--- CARGANDO BARRIOS LPGC ---")
gdf_barrios = gpd.read_file(shp_path)
print(f"CRS de barrios: {gdf_barrios.crs}")
print(f"Total polígonos: {len(gdf_barrios)}")
print("Columnas barrios:", gdf_barrios.columns.tolist())
print(gdf_barrios.head(3), "\n")

# 3. Inspeccionar primeras líneas del CSV para ver separador y encoding
print("--- INSPECCIONANDO CSV VIVIENDAS VACACIONALES ---")
with open(csv_path, "rb") as f:
  raw_bytes = f.read(1000)
print(raw_bytes.decode("utf-8", errors="replace")[:400], "\n")