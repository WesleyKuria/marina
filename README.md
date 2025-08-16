#  Marina: Monitoring Mangrove Health on the Kenyan Coast  

**Marina** is a geospatial project that analyzes the health of mangroves along the **Kenyan coast (Kilifi County)** using satellite imagery.  
We leverage **Google Earth Engine**, **NDVI (Normalized Difference Vegetation Index)**, and **machine learning** to track mangrove health over time and predict future trends.  

---

## Features
- Extract NDVI from **Landsat imagery (1999–2019)**  
- Export NDVI images for **Kilifi County**  
- Store data in **Google Earth Engine assets**  
- Interactive **Streamlit dashboard** for visualization:  
  - NDVI maps by year  
  - NDVI time series  
  - Machine learning–based NDVI predictions  

---

##  Project Structure
```

Marina/
│── scripts/
│   ├── Download\_data.ipynb      # Export NDVI images from GEE → Drive
│   ├── train\_model.ipynb        # Optional: custom ML models
│   ├── install\_dependencies.py  # Install requirements automatically
│   ├── launch\_app.py            # Opens static app (optional)
│
│── src/
│   ├── earth\_engine.py          # GEE utilities
│
│── static/
│   ├── requirements.txt         # Dependencies list
│   ├── README.md                # Project guide
│
│── dashboard.py                 # Main Streamlit dashboard

````

---

## Installation

###  Clone this repo
```bash
git clone https://github.com/your-username/marina.git
cd marina
````

### Install dependencies

Either install manually:

```bash
pip install -r static/requirements.txt
```

Or run the helper script:

```bash
python scripts/install_dependencies.py
```

---

## Data Preparation

### Step 1: Run NDVI Export Notebook

1. Open **Google Colab**
2. Upload `scripts/Download_data.ipynb`
3. Run all cells:

   * Mounts your Google Drive
   * Exports NDVI images (`NDVI_1999 … NDVI_2019.tif`) → `My Drive/NDVI_Images/`

### Step 2: Upload to Earth Engine Assets

1. Go to [Google Earth Engine Code Editor](https://code.earthengine.google.com/)
2. Open the **Assets** tab → **NEW → Image Upload**
3. Upload your `.tif` files from Drive
4. Earth Engine will assign asset IDs like:

   ```
   projects/your-username/assets/NDVI_1999
   ```

### Step 3: Update Dashboard Asset Paths

Edit `dashboard.py`:

```python
ndvi_assets = {
    1999: "projects/your-username/assets/NDVI_1999",
    2004: "projects/your-username/assets/NDVI_2004",
    2009: "projects/your-username/assets/NDVI_2009",
    2014: "projects/your-username/assets/NDVI_2014",
    2019: "projects/your-username/assets/NDVI_2019",
}
```

---

## Running the Dashboard

Start the Streamlit app:

```bash
streamlit run dashboard.py
```

Then open the link (usually [http://localhost:8501](http://localhost:8501)) in your browser.

---

## Dashboard Views

* **NDVI Map**: Select a year and view NDVI over Kilifi County
* **NDVI Time Series**: See average NDVI trends over 20 years
* **Predictions**: Random Forest model predicts NDVI until 2030

---

##  Tech Stack

* [Google Earth Engine](https://earthengine.google.com/) 
* [Geemap](https://geemap.org/) 
* [Streamlit](https://streamlit.io/) 
* [scikit-learn](https://scikit-learn.org/) 
* [TensorFlow](https://www.tensorflow.org/) (optional)

---

##  Next Steps

* Extend analysis to **other counties** along the Kenyan coast
* Add **change detection** between years
* Incorporate **ground-truth validation** with field data

---

## 👥 Contributors

