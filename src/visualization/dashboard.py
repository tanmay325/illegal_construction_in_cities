"""Streamlit dashboard for monitoring detected constructions."""

from __future__ import annotations

import json
from pathlib import Path

import folium
import geopandas as gpd
import streamlit as st
from streamlit_folium import st_folium

from src.utils.config_loader import ProjectConfig, load_project_config


def load_alerts(path: Path) -> gpd.GeoDataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Alerts file not found: {path}")
    gdf = gpd.read_file(path)
    if gdf.crs is None:
        gdf.set_crs("EPSG:4326", inplace=True)
    else:
        gdf = gdf.to_crs("EPSG:4326")
    return gdf


def load_config() -> ProjectConfig:
    sidebar_config = st.sidebar.text_input("Config path", value="config/project.yaml")
    return load_project_config(sidebar_config)


def main() -> None:
    st.set_page_config(page_title="Illegal Construction Monitor", layout="wide")
    st.title("Illegal Construction Detection Dashboard")

    config = load_config()
    alerts_path = Path(config.paths.detections) / "alerts.geojson"

    try:
        alerts_gdf = load_alerts(alerts_path)
    except FileNotFoundError:
        st.warning("Alerts file not found. Run verification before launching the dashboard.")
        return

    st.sidebar.subheader("Filters")
    status_options = sorted(alerts_gdf["status"].dropna().unique())
    selected_status = st.sidebar.multiselect("Status", status_options, default=status_options)
    min_confidence = st.sidebar.slider("Minimum confidence", 0.0, 1.0, 0.5, 0.05)

    filtered = alerts_gdf[
        (alerts_gdf["status"].isin(selected_status))
        & (alerts_gdf["confidence"].fillna(0) >= min_confidence)
    ]

    st.metric("Total alerts", len(alerts_gdf))
    st.metric("Filtered alerts", len(filtered))

    if filtered.empty:
        st.info("No alerts match the selected filters.")
        return

    center = [filtered.geometry.y.mean(), filtered.geometry.x.mean()]
    fmap = folium.Map(location=center, zoom_start=13)
    folium.GeoJson(filtered.to_json(), name="Alerts").add_to(fmap)
    st_folium(fmap, width=900, height=600)

    st.subheader("Alert Details")
    st.dataframe(filtered.drop(columns="geometry"))


if __name__ == "__main__":
    main()
