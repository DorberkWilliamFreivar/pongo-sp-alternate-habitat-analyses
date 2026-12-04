def importLibs(state=None):
    if state:
        # // GeoSpatial Libs
        global rasterio, gpd, rasfeat; 
        # // API Utils Libs
        global retry, openmeteo_requests, requests_cache, req; 
        # // Main Datscie Libs
        global pds, npy; 
            # // Utils Libs
        global kind_os, json, time, datetime, relativedelta;

        import rasterio;
        import rasterio.features as rasfeat;
        import geopandas as gpd;
        from retry_requests import retry;
        import openmeteo_requests;
        import requests_cache;
        import requests as req;
        import pandas as pds;
        import numpy as npy;
        import os as kind_os;
        import json;
        import time;
        from datetime import datetime
        from dateutil.relativedelta import relativedelta

importLibs(state=True);

# // UTILS CLASS
class FUNCTION_UTILS:
    def get_file(target, folder=None):
        BASE_DIR = kind_os.getcwd();
        for curr_folder, list_folders, list_files in kind_os.walk(BASE_DIR):
            if folder:
                if target in list_folders:
                    return kind_os.path.join(curr_folder, target);
                
            if target in list_files:
                return kind_os.path.join(curr_folder, target);
        return None;