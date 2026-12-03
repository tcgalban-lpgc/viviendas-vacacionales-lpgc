# Geospatial & Business Intelligence Analysis: Holiday Rentals in Las Palmas de Gran Canaria

End-to-end geospatial and Business Intelligence project analyzing the spatial distribution, capacity, and urban density of registered holiday rentals (*Viviendas Vacacionales*) across neighborhoods (*barrios*) and districts in **Las Palmas de Gran Canaria (Spain)**, combining **Python (`GeoPandas`)** for spatial ETL and **Power BI Desktop** for interactive visualization.

![Power BI Dashboard - Holiday Rentals Las Palmas de Gran Canaria](dashboard_viviendas_vacacionales_lpgc.png)

## Project Objectives
* Quantify the total supply and bed capacity of registered holiday rentals across the municipality of Las Palmas de Gran Canaria.
* Compute spatial density metrics (**Holiday Rentals per km²** and **Beds per Holiday Rental**) at the neighborhood (*barrio*) and administrative district levels.
* Identify spatial concentration hotspots and urban pressure patterns along the coastal-tourist corridor versus inland residential districts.

## Methodology & Workflow
1. **Open Data Acquisition:**
   * **General Tourism Registry (Gobierno de Canarias Open Data):** Geolocated dataset of registered holiday rentals (*Viviendas Vacacionales*), including bed capacity and municipal attributes.
   * **Municipal Administrative Boundaries (Geoportal Las Palmas de Gran Canaria / IDECanarias):** Official polygon layers for neighborhoods (*barrios*) and municipal districts.
2. **Spatial ETL & Metric Computation (`Python`):**
   * Filtered records within **Las Palmas de Gran Canaria**, validated coordinate reference systems (`EPSG:32628` / `EPSG:4326`), and performed spatial joins (`geopandas.sjoin`) to assign each property to its corresponding neighborhood and district.
   * Computed polygon areas (km²) and aggregated indicators (`Total VV`, `Total Beds`, `Average Beds/VV`, and `Density VV/km²`).
   * Exported clean analytical tables (`.csv`) and boundary geometries (`TopoJSON`/`GeoJSON`) for Power BI integration.
3. **Data Modeling, DAX & Interactive Dashboard (`Power BI Desktop`):**
   * Built a star-schema data model with dynamic DAX measures (`Total VV`, `Total Plazas`, `Media Plazas por VV`, `Densidad VV (VV/km²)`) and dynamic selection headers (*Ámbito Seleccionado*).
   * Designed an interactive choropleth map by neighborhood, Top 10 density ranking, district comparison bar charts, neighborhood slicers, and a one-click filter reset button (*Borrar Filtros*).

## Key Insights & Findings
* **City-Wide Totals:** **3,002 registered holiday rentals** offering **12,117 tourist beds** (average of **4.04 beds per unit**), with an overall municipal density of **29.21 VV/km²**.
* **Extreme Coastal Concentration:** Tourist accommodation is heavily concentrated along the northeastern coastal strip. **Santa Catalina – Canteras** leads the municipality with over **1,200 VV/km²**, followed by **Guanarteme**, **Alcaravaneras**, **Triana**, **Canalejas**, and **Vegueta**.
* **District Asymmetry:** The **Isleta – Puerto – Guanarteme** district accounts for nearly **7,000 tourist beds** (over half of the city's total capacity), followed by **Centro** (~3,700 beds), while large inland districts such as **Tamaraceite – San Lorenzo – Tenoya** show minimal density.

## Tech Stack
* **Business Intelligence:** Power BI Desktop (Data Modeling, DAX, Shape Map / Choropleth Visualization, Interactive Slicers & Bookmarks).
* **Geospatial ETL:** Python (`GeoPandas`, `Pandas`, `Shapely`, `PyProj`), QGIS.
* **Data Sources:** Gobierno de Canarias Open Data (Registro General Turístico), Geoportal Ayuntamiento de Las Palmas de Gran Canaria / IDECanarias.

## 📁 Repository Structure
* `images/`:
  * `dashboard_01_general.png`: Full city overview without active filters (main preview).
  * `dashboard_02_canteras.png`: Interactive filter example selecting the *Santa Catalina – Canteras* neighborhood.
  * `dashboard_03_distrito.png`: Cross-filtering view selecting the *Centro* district.
* `data/processed/`: Cleaned analytical tables (`.csv`) and aggregated neighborhood boundaries (`GeoJSON`/`TopoJSON`).
* `scripts/`:
  * `01_exploracion.py`: Initial data inspection, schema validation, and coordinate system checks (`Pandas`, `GeoPandas`).
  * `02_etl_espacial.py`: Spatial join (`sjoin`) assigning properties to neighborhoods/districts, area computation (km²), and density metrics export.
* `powerbi/`: Interactive Power BI Desktop report (`.pbix`) and static `.pdf` export for instant browser viewing.


### Interactive Filtering Examples
Because `.pbix` files cannot be rendered interactively on GitHub, the views below illustrate cross-filtering by neighborhood and district (updating dynamic headers, KPI cards, and rankings):

| Neighborhood Filter: *Santa Catalina – Canteras* | District Cross-Filter: *Centro* |
| :---: | :---: |
| ![Filter Santa Catalina Canteras](images/dashboard_02_canteras.png) | ![Filter Centro District](images/dashboard_03_distrito.png) |

