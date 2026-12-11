def importLibs(state=None):
    if state:
        # // GeoSpatial Libs
        global rasterio, gpd, rasfeat; 
        # // API Utils Libs
        global retry, openmeteo_requests, requests_cache, req; 
        global API_OPEN_METEO;
        # // Main Datscie Libs
        global pds, npy; 
        # // Utils Libs
        global kind_os, json, time, datetime, relativedelta, date, timedelta;
        global html, Path, Markdown, IFrame, HTML, display, random, Element, folium, joblib, sys;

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
        import sys;
        from datetime import date
        from datetime import datetime;
        from datetime import timedelta;
        from dateutil.relativedelta import relativedelta;

        import html;
        from pathlib import Path;
        from IPython.display import Markdown, IFrame, HTML, display;
        import random;

        from branca.element import Element;
        import folium;
        import joblib;

importLibs(state=True);
current_dir = kind_os.path.dirname(kind_os.path.abspath(__file__));
parent_dir = kind_os.path.dirname(current_dir);
if parent_dir not in sys.path:
    sys.path.append(parent_dir);

try:
    from process_ml.process_integrate import INTEGRATE_DF, INTEGRATED_FULL_DF, FEATURE_ENGINERRING
except ImportError:
    from process_integrate import INTEGRATE_DF, INTEGRATED_FULL_DF, FEATURE_ENGINERRING

from UTILS import FUNCTION_UTILS;
from API import API_OPEN_METEO;

class PROCESS_DATA:
    def __init__(self, kordinat, spesies, model):
        self.df_master_lc = FUNCTION_UTILS.get_file('DF_MASTER_LC25.csv');
        self.df = pds.DataFrame([{
            'longitude': kordinat[1],
            'latitude': kordinat[0],
            'species': 'lagi dicari'
        }]);
        self.spesies = spesies;
        self.df_weather = None;
        self.df_neu = None;
        self.df_neue = None;
        self.df_neues = None;
        self.df_ready_to_pred = None;
        self.folder = None;
        self.model = model;
        
    def get_today_and_last_year(self):
        heute = date.today() - timedelta(days=1);
        try:
            last_year = heute.replace(year=heute.year - 1);
        except ValueError:
            last_year = heute.replace(year=heute.year - 1, day=28);
        return last_year, heute;

    def apiweather(self):
        START, END = self.get_today_and_last_year();
        self.folder = FUNCTION_UTILS.get_file('output', folder=True);
        AOM = API_OPEN_METEO(OUTPUT_DIR=self.folder);
        AOM.get_data(df=self.df, start=START, end=END);
        AOM.save_to_csv('haha_get_out.csv');
        self.df_weather = pds.read_csv(kind_os.path.join(self.folder, 'haha_get_out.csv'));

    def integrate_df(self):
        IDF = INTEGRATE_DF(df_neu=self.df_weather, df_master_lc=self.df_master_lc);
        IDF.process();
        self.df_neu = IDF.get_df();

    def integrate_full_df(self):
        IDFL = INTEGRATED_FULL_DF(df_neu=self.df_neu);
        IDFL.process();
        self.df_neue = IDFL.get_df();

    def feature_enginering(self):
        FE = FEATURE_ENGINERRING(df_neu=self.df_neue);
        FE.process();
        self.df_neues = FE.get_df();

    def get_cols(self):
        metadata_cols = ['latitude', 
                         'longitude',
                         'spesies_first',
                         'GRID_ID_first',
                         'lon_min_first',
                         'lon_max_first',
                         'lat_min_first',
                         'lat_max_first',
                         'lon_x_bawah_kiri_first',
                         'lat_y_bawah_kiri_first',
                         'lon_x_atas_kiri_first',
                         'lat_y_atas_kiri_first',
                         'lon_x_atas_kanan_first',
                         'lat_y_atas_kanan_first',
                         'lon_x_bawah_kanan_first',
                         'lat_y_bawah_kanan_first'];
        not_fitur = metadata_cols;
        self.GRID_ID = self.df_neues['GRID_ID_first'].unique().tolist()[0];
        self.temperature = self.df_neues['temperature_2m_mean_mean'].unique().tolist()[0];
        self.surface_pressure = self.df_neues['surface_pressure_mean_mean'].unique().tolist()[0];
        self.precipitation = self.df_neues['precipitation_sum_mean'].unique().tolist()[0];
        self.humidity = self.df_neues['relative_humidity_2m_mean_mean'].unique().tolist()[0];
        self.soil_moisture = self.df_neues['soil_moisture_28_to_100cm_mean_mean'].unique().tolist()[0];
        self.wind_speed = self.df_neues['wind_speed_10m_mean_mean'].unique().tolist()[0];
        self.elevation = self.df_neues['elevation_first'].unique().tolist()[0];
        self.apparent_temperature_mean_mean = self.df_neues['apparent_temperature_mean_mean'].unique().tolist()[0];
        self.shortwave_radiation_sum_mean = self.df_neues['shortwave_radiation_sum_mean'].unique().tolist()[0];
        self.et0_fao_evapotranspiration_mean = self.df_neues['et0_fao_evapotranspiration_mean'].unique().tolist()[0];
        self.fiturs_cols = [col for col in self.df_neues.columns if col not in not_fitur];
        self.fiturs_cols = [col for col in self.fiturs_cols if 'persentage' not in col];

    def normalisasikan(self, df_neu, spesies):
        df_neu = df_neu[self.fiturs_cols+['latitude','longitude',"GRID_ID_first"]];
        clip_dict = {};
        minmax_dict = {};
        with open(FUNCTION_UTILS.get_file('clip_bounds.json'), mode='r', encoding="utf-8") as file:
            clip_dict = json.load(file);
            clip_dict = clip_dict[spesies];
        with open(FUNCTION_UTILS.get_file('minmax_scaler.json'), mode='r', encoding="utf-8") as file:
            minmax_dict = json.load(file);
            minmax_dict = minmax_dict[spesies];

        for col in self.fiturs_cols:
            q_low = clip_dict[col][0];
            q_high = clip_dict[col][1];
  
            df_neu[col] = df_neu[col].clip(q_low, q_high);

        for col in self.fiturs_cols:
            X_MIN = minmax_dict[col][0];
            X_MAX = minmax_dict[col][1];
            if X_MAX - X_MIN == 0:
                df_neu[col] = 0.0;
            else:
                df_neu[col] = (df_neu[col] - X_MIN) / (X_MAX - X_MIN);

        df_neu["coord_id"] = df_neu["latitude"].astype(str) + ", " + df_neu["longitude"].astype(str);
        df_neu = df_neu.set_index(["coord_id", "GRID_ID_first"]);
        df_neu = df_neu.drop(columns=['latitude','longitude']);
        return df_neu;

    def convert_numpy(self, obj):
        if isinstance(obj, dict):
            return {k: self.convert_numpy(v) for k, v in obj.items()};
        elif isinstance(obj, (list, tuple)):
            return [self.convert_numpy(v) for v in obj];
        elif isinstance(obj, npy.ndarray):
            return obj.tolist();
        elif isinstance(obj, npy.generic):
            return obj.item();
        elif isinstance(obj, npy.floating):
            return float(obj);
        return obj;

    def process(self):
        self.apiweather();
        self.integrate_df();
        self.integrate_full_df();
        self.feature_enginering();
        self.get_cols();
        self.df_ready_to_pred = self.normalisasikan(self.df_neues, self.spesies);
        self.df_ready_to_pred.to_csv(kind_os.path.join(self.folder, 'readypreds.csv'), encoding="utf-8-sig", index=False);

    def parse_ids(self, val):
        import re;
        if pds.isna(val):
            return [];
        return [int(num) for num in re.findall(r'\d+', str(val))];

    def check_hl(self):
        self.hlmaster = pds.read_csv(FUNCTION_UTILS.get_file('DF_SUPERMASTER_HL.csv'));
        self.hlmaster["GRIDS_IDS"] = self.hlmaster["GRIDS_IDS"].apply(self.parse_ids);
        target_id = int(self.GRID_ID);
        idx_list = self.hlmaster[self.hlmaster["GRIDS_IDS"].apply(lambda x: target_id in x)].index.tolist();
        print(idx_list);
        
        list_gl = self.hlmaster.loc[idx_list, "NAME"].tolist();
        return list_gl;

    def predic(self):
        folder_models = FUNCTION_UTILS.get_file('models', folder=True); 
        model = joblib.load(kind_os.path.join(folder_models, self.model));

        THR = 0.80;
        y_proba = model.predict_proba(self.df_ready_to_pred)[:, 1];
        y_pred = (y_proba > THR).astype(int);
        print(f"proba: {y_proba}, pred: {y_pred}");
        dict_res = {
            'proba': y_proba,
            'pred': y_pred,
            'temperature': self.temperature,
            'surface_pressure': self.surface_pressure,
            'precipitation': self.precipitation,
            'humidity': self.humidity,
            'soil_moisture': self.soil_moisture,
            'wind_speed': self.wind_speed,
            'elevation': self.elevation,
            'apparent_temperature_mean_mean': self.apparent_temperature_mean_mean,
            'shortwave_radiation_sum_mean': self.shortwave_radiation_sum_mean,
            'et0_fao_evapotranspiration_mean': self.et0_fao_evapotranspiration_mean,
        };
        lst_gidx = self.check_hl();
        if len(lst_gidx)>0:
            dict_res['hl'] = lst_gidx[0];

        with open(kind_os.path.join(FUNCTION_UTILS.get_file('output', folder=True), "output.json"), "w", encoding="utf-8") as file:
            json.dump(self.convert_numpy(dict_res), file, indent=4);

class MAIN_PREPROCESS:
    def __init__(self):
        self.text = 'Lagi proses yh...';

    def laufen(self):
        whoisjson = None;
        with open(FUNCTION_UTILS.get_file('input.json'), encoding="utf-8", mode='r') as f:
            whoisjson = json.load(f);
        kords_list = whoisjson[:2];
        name_species = whoisjson[-2];
        name_model = name_species+'_'+whoisjson[-1]+'.joblib';

        PR = PROCESS_DATA(kordinat=kords_list, spesies=name_species, model=name_model);
        PR.process();
        PR.predic();

# MP = MAIN_PREPROCESS();
# MP.laufen();