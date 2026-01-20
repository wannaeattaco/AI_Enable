import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt
import os

def plot_labeled_sensors(data_dir):
    """
    This function visualizes the spatial data with labeled sensors.
    """
    sensors_shp_path = os.path.join(data_dir, 'CAF_sensors.shp')
    strips_shp_path = os.path.join(data_dir, 'CAF_strips.shp')
    dem_tif_path = os.path.join(data_dir, 'CAF_DEM.tif')

    sensors = gpd.read_file(sensors_shp_path)
    strips = gpd.read_file(strips_shp_path)
    dem = rasterio.open(dem_tif_path)

    print("Sensor data columns:")
    print(sensors.head())

    fig, ax = plt.subplots(1, 1, figsize=(7,7))

    show(dem, ax=ax, cmap="terrain")
    # Plot strips
    strips.plot(ax=ax, facecolor='none', edgecolor='black', linewidth=2)

    # Plot sensors
    sensors.plot(ax=ax, marker='o', color='red', markersize=50)

    # Add labels to sensors
    for x, y, label in zip(sensors.geometry.x, sensors.geometry.y, sensors['Location']):
        ax.text(x, y, label, fontsize=8, ha='right')

    ax.set_title('Cook Farm Sensor Locations')
    ax.set_xlabel('Easting')
    ax.set_ylabel('Northing')
    plt.savefig('labeled_sensors.png')
    plt.show()

if __name__ == '__main__':
    data_directory = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    plot_labeled_sensors(data_directory)
