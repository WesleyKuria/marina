import ee
import geemap.foliumap as geemap
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
import tensorflow as tf
from pyrsgis import raster
from pyrsgis.convert import array_to_table
import plotly.express as px

# -------------------------------------------------------------------
# Authenticate and initialize Earth Engine
# -------------------------------------------------------------------
try:
    ee.Initialize()
except Exception as e:
    ee.Authenticate()
    ee.Initialize()

# -------------------------------------------------------------------
# Study Area: Kilifi County, Kenya
# -------------------------------------------------------------------
kilifi_geometry = ee.Geometry.Polygon(
    [[[39.689, -4.150],
      [40.510, -4.150],
      [40.510, -2.950],
      [39.689, -2.950],
      [39.689, -4.150]]]
)

# -------------------------------------------------------------------
# Pre-exported NDVI assets (replace with your asset IDs)
# -------------------------------------------------------------------
ndvi_assets = {
    1999: "projects/your-project/assets/NDVI_1999",
    2004: "projects/your-project/assets/NDVI_2004",
    2009: "projects/your-project/assets/NDVI_2009",
    2014: "projects/your-project/assets/NDVI_2014",
    2019: "projects/your-project/assets/NDVI_2019",
}

# -------------------------------------------------------------------
# Load trained DL model
# -------------------------------------------------------------------
MODEL_PATH = "models/ndvi_classifier.h5"
model = tf.keras.models.load_model(MODEL_PATH)

def predict_ndvi(model, image_path, input_bands=[1,2,3,4,5,6,7], probThresh=0.5):
    """Load raster, preprocess, run predictions, return classified map."""
    ds_features, features = raster.read(image_path, bands=input_bands)
    features = np.nan_to_num(features)
    features_input = array_to_table(features)
    features_input = features_input.reshape((features_input.shape[0], 1, len(input_bands)))
    features_input = features_input / 65535.0
    predicted_probs = model.predict(features_input, verbose=0)
    predicted_classes = (predicted_probs[:,1] > probThresh).astype(int)
    predicted_map = np.reshape(predicted_classes, (ds_features.RasterYSize, ds_features.RasterXSize))
    return predicted_map

# -------------------------------------------------------------------
# Streamlit UI
# -------------------------------------------------------------------
st.title("🌱 Marina Dashboard: Mangrove Health in Kilifi, Kenya")

# Sidebar year selection
selected_year = st.sidebar.selectbox("Select Year", list(ndvi_assets.keys()))

# Load NDVI image
ndvi_img = ee.Image(ndvi_assets[selected_year])

# -------------------------------------------------------------------
# Visualization: NDVI
# -------------------------------------------------------------------
Map = geemap.Map(center=[-3.63, 39.85], zoom=9)
ndvi_vis = {
    "min": 0.0,
    "max": 1.0,
    "palette": [
        "FFFFFF", "CE7E45", "DF923D", "F1B555", "FCD163", "99B718",
        "74A901", "66A000", "529400", "3E8601", "207401", "056201",
        "004C00", "023B01", "012E01", "011D01", "011301"
    ],
}
Map.addLayer(ndvi_img, ndvi_vis, f"NDVI {selected_year}")
Map.to_streamlit(height=500)

# -------------------------------------------------------------------
# Deep Learning Prediction
# -------------------------------------------------------------------
st.write(f"### 🛰️ Deep Learning Classification {selected_year}")
# Assume you exported NDVI rasters to GeoTIFF and stored under data/ndvi/
local_path = f"data/ndvi/NDVI_{selected_year}.tif"

try:
    prediction_map = predict_ndvi(model, local_path)
    fig = px.imshow(prediction_map, color_continuous_scale=["white","green"], 
                    title=f"Predicted Mangrove Map {selected_year}")
    st.plotly_chart(fig, use_container_width=True)
except Exception as e:
    st.warning(f"Prediction unavailable for {selected_year}: {e}")

# -------------------------------------------------------------------
# Mean NDVI computation
# -------------------------------------------------------------------
def compute_mean_ndvi(image, geom):
    return image.reduceRegion(
        reducer=ee.Reducer.mean(), 
        geometry=geom, 
        scale=30
    ).get("nd")

mean_ndvi_values = []
for yr, asset_id in ndvi_assets.items():
    img = ee.Image(asset_id)
    val = compute_mean_ndvi(img, kilifi_geometry).getInfo()
    mean_ndvi_values.append((yr, val))

# Convert to DataFrame
ndvi_df = pd.DataFrame(mean_ndvi_values, columns=["Year", "Mean NDVI"])
st.write("### 📊 NDVI Time Series (Kilifi County)")
st.dataframe(ndvi_df)

# -------------------------------------------------------------------
# Plot NDVI Trend + Prediction
# -------------------------------------------------------------------
X = np.array(ndvi_df["Year"]).reshape(-1, 1)
y = ndvi_df["Mean NDVI"].values

rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
rf_model.fit(X, y)

future_years = np.arange(2020, 2031, 2).reshape(-1, 1)
future_preds = rf_model.predict(future_years)

plt.figure(figsize=(10, 6))
plt.plot(ndvi_df["Year"], y, marker="o", label="Observed NDVI")
plt.plot(future_years, future_preds, marker="x", linestyle="--", color="red", label="Predicted NDVI")
plt.xlabel("Year")
plt.ylabel("Mean NDVI")
plt.title("Mangrove Health Trends in Kilifi (Observed + Predicted)")
plt.legend()
plt.grid(True)
st.pyplot(plt)
