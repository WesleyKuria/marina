# src/earth_engine.py
import ee

def init_gee():
    """Initialize Google Earth Engine."""
    try:
        ee.Initialize()
    except Exception as e:
        ee.Authenticate()
        ee.Initialize()

# --- Kenya Coast AOI ---
def kenya_coast_geometry():
    """Return the polygon geometry for the Kenyan coast."""
    coords = [
        [40.5, -4.8],
        [40.5, -1.5],
        [42.1, -1.5],
        [42.1, -4.8],
        [40.5, -4.8]
    ]
    return ee.Geometry.Polygon([coords])

# --- Mangrove Datasets ---
def load_mangrove_datasets(aoi):
    """Load mangrove extent, change, core, and tiles datasets for the AOI."""
    # Extent
    extent_1996 = ee.FeatureCollection(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/extent/gmw_v3_1996_vec"
    ).filterBounds(aoi)

    extent_2020 = ee.FeatureCollection(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/extent/gmw_v3_2020_vec"
    ).filterBounds(aoi)

    # Change datasets
    change_f1996_raster = ee.ImageCollection(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/change/change_f1996"
    ).filterBounds(aoi)

    change_f1996_2007 = ee.FeatureCollection(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/change/gmw_v3_f1996_t2007_vec"
    ).filterBounds(aoi)

    change_f1996_2020 = ee.FeatureCollection(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/change/gmw_v3_f1996_t2020_vec"
    ).filterBounds(aoi)

    # Core mangrove
    gmw_core_raster = ee.Image(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/core/gmw_v3_mng_core"
    )

    gmw_core_vector = ee.FeatureCollection(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/core/gmw_v3_core_vec"
    ).filterBounds(aoi)

    # Tiles
    tiles = ee.FeatureCollection(
        "projects/earthengine-legacy/assets/projects/sat-io/open-datasets/GMW/gmw_v3_tiles"
    ).filterBounds(aoi)

    return {
        "extent_1996": extent_1996,
        "extent_2020": extent_2020,
        "change_f1996_raster": change_f1996_raster,
        "change_f1996_2007": change_f1996_2007,
        "change_f1996_2020": change_f1996_2020,
        "gmw_core_raster": gmw_core_raster,
        "gmw_core_vector": gmw_core_vector,
        "tiles": tiles
    }

# Example NDVI Function
def get_landsat_ndvi(year, aoi):
    """Compute median NDVI for a given year over AOI from Landsat 8."""
    start_date = ee.Date.fromYMD(year, 1, 1)
    end_date = ee.Date.fromYMD(year, 12, 31)

    # Load Landsat 8 SR data
    collection = (ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
                  .filterBounds(aoi)
                  .filterDate(start_date, end_date)
                  .map(lambda img: img.multiply(0.0000275).add(-0.2)))

    # Add NDVI band
    def add_ndvi(img):
        ndvi = img.normalizedDifference(["SR_B5", "SR_B4"]).rename("NDVI")
        return img.addBands(ndvi)

    ndvi_collection = collection.map(add_ndvi)
    median_ndvi = ndvi_collection.select("NDVI").median().clip(aoi)
    return median_ndvi

if __name__ == "__main__":
    init_gee()
    aoi = kenya_coast_geometry()
    datasets = load_mangrove_datasets(aoi)
    ndvi_image = get_landsat_ndvi(2020, aoi)
    print("Datasets loaded and NDVI computed for 2020.")
