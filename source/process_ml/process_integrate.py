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
        global kind_os, json, time, datetime, relativedelta;
        global html, Path, Markdown, IFrame, HTML, display, random, Element, folium, math;

        import math;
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
        from datetime import datetime;
        from dateutil.relativedelta import relativedelta;

        import html;
        from pathlib import Path;
        from IPython.display import Markdown, IFrame, HTML, display;
        import random;

        from branca.element import Element;
        import folium;

importLibs(state=True);

class INTEGRATE_DF:
    def __init__(self, df_master_lc, df_neu):
        self.df_master_lc25 = pds.read_csv(df_master_lc);
        self.df_neu = df_neu;
    
    def griding(self, df_obsver):
        # lat = y, lon = x
        # lon min >= lon x >= lon max && lat min >= lat x >= lat max
        lon_min = self.df_master_lc25['lon_min'].to_numpy();
        lon_max = self.df_master_lc25['lon_max'].to_numpy();
        lat_min = self.df_master_lc25['lat_min'].to_numpy();
        lat_max = self.df_master_lc25['lat_max'].to_numpy();
        grid_ID = self.df_master_lc25['GRID_ID'].to_numpy();

        val_col_grid = [];
        for lat_y, lon_x in zip(df_obsver['latitude'].to_numpy(), df_obsver['longitude'].to_numpy()):
            matching = ((lon_min <= lon_x)
                        & (lon_max >= lon_x)
                        & (lat_min <= lat_y)
                        & (lat_max >= lat_y));
            idx = npy.flatnonzero(matching);
            val_col_grid.append(grid_ID[idx[0]] if idx.size > 0 else None);
        return val_col_grid;

    def process(self):
        self.df_neu['GRID_ID'] = self.griding(self.df_neu);
        print(f"GRIDNYA: {self.df_neu['GRID_ID'].unique().tolist()[0]}")
        self.df_neu['GRID_ID'] = self.df_neu['GRID_ID'].astype("Int64");
        self.df_neu = self.df_neu.merge(self.df_master_lc25, left_on='GRID_ID', right_on='GRID_ID', how='left');

    def get_df(self):
        return self.df_neu;

class INTEGRATED_FULL_DF:
    def __init__(self, df_neu):
       self.df_neu = df_neu;
       self.df_neu_1_r = None;

    def get_mode(self, x):
        mode = x.mode();
        return mode.iloc[0] if not mode.empty else npy.nan;

    def circular_mean(self, x):
        x = x.dropna();
        if x.empty:
            return npy.nan;

        sin_mean = npy.sin(npy.deg2rad(x)).mean();
        cos_mean = npy.cos(npy.deg2rad(x)).mean();
        return npy.rad2deg(npy.arctan2(sin_mean, cos_mean)) % 360;

    def make_365_r_to_1_r(self, df):
        group_cols = ['latitude', 'longitude'];
        metadata_cols = [
            'spesies', 'GRID_ID', 'elevation', 'timezone',
            'total_area', 'lon_min', 'lon_max', 'lat_min', 'lat_max',
            'lon_x_bawah_kiri', 'lat_y_bawah_kiri',
            'lon_x_atas_kiri', 'lat_y_atas_kiri',
            'lon_x_atas_kanan', 'lat_y_atas_kanan',
            'lon_x_bawah_kanan', 'lat_y_bawah_kanan',
            'Forest_Formation_persentage',
            'Mangrove_persentage',
            'Forest_Plantation_persentage',
            'Wetland_persentage',
            'Savannah_persentage',
            'Other_Natural_Vegetation_persentage',
            'Other_Agricultur_persentage',
            'Urban_Area_persentage',
            'Other_Non-Vegetation_persentage',
            'Mining_Pit_persentage',
            'Aquaculture_persentage',
            'River,_Lake,_Ocean_persentage',
            'Oil_Palm_persentage',
            'Rice_Paddy_persentage',
            'Coffee_persentage',
            'Perennial_Cops_persentage',
            'Rubber_persentage',
            'Sago_persentage',
            'Peat_Swamp_Forest_persentage',
            'Timber_Plantation_persentage',
            'Rocky_Surface_persentage',
            'food_spp',
            'food_available?'
        ];
        agg_dict = {col: 'first' for col in metadata_cols if col in df.columns};

        # cuaca
        agg_dict.update({'weather_code': self.get_mode,
                         'weather': self.get_mode});
        # suhu
        agg_dict.update({'temperature_2m_mean': 'mean',
                         'temperature_2m_min': 'min',
                         'temperature_2m_max': 'max',
                         'apparent_temperature_mean': 'mean',
                         'apparent_temperature_min': 'min',
                         'apparent_temperature_max': 'max'});
        # hujan
        agg_dict.update({'precipitation_sum': ['sum', 'mean', 'max'],
                         'precipitation_hours': ['sum', 'mean', 'max']});
        # durasi matahari
        agg_dict.update({'daylight_duration': 'mean',
                         'sunshine_duration': 'mean',
                         'sunrise': 'first',
                         'sunset': 'first'});
        # angin
        agg_dict.update({'wind_speed_10m_mean': ['mean', 'min', 'max'],
                         'wind_speed_10m_min': 'min',
                         'wind_speed_10m_max': 'max',
                         'wind_gusts_10m_mean': ['mean', 'min', 'max'],
                         'wind_gusts_10m_min': 'min',
                         'wind_gusts_10m_max': 'max',
                         'wind_direction_10m_dominant': self.circular_mean});
        # radiasi dan evapotranspirasi
        agg_dict.update({'shortwave_radiation_sum': ['sum', 'mean', 'max'],
                         'et0_fao_evapotranspiration': ['sum', 'mean', 'max']});
        # kelembapan tanah
        agg_dict.update({'soil_moisture_0_to_7cm_mean': 'mean',
                         'soil_moisture_28_to_100cm_mean': 'mean'});
        # kelembapan udara
        agg_dict.update({'relative_humidity_2m_mean': 'mean',
                         'relative_humidity_2m_min': 'min',
                         'relative_humidity_2m_max': 'max'});
        # tekanan atmosfer
        agg_dict.update({'pressure_msl_mean': 'mean',
                         'pressure_msl_min': 'min',
                         'pressure_msl_max': 'max',
                         'surface_pressure_mean': 'mean'});
        # suhu tanah
        agg_dict.update({'soil_temperature_0_to_7cm_mean': 'mean',
                         'soil_temperature_28_to_100cm_mean': 'mean'});
        agg_dict = {col: func for col, func in agg_dict.items()};

        df_annual = (df.groupby(group_cols).agg(agg_dict));
        df_annual.columns = ['_'.join(str(x) for x in col) if isinstance(col, tuple) else col for col in df_annual.columns];
        df_annual = df_annual.reset_index();
        return df_annual;

    def process(self):
        self.df_neu_1_r = self.make_365_r_to_1_r(self.df_neu);

    def get_df(self):
        return self.df_neu_1_r;

class FEATURE_ENGINERRING:
    def __init__(self, df_neu):
        self.df_neu = df_neu.copy();
        self.df_neu_feat = None;

        self.metadata_cols = [
            'latitude',
            'longitude',
            'spesies_first',
            'GRID_ID_first',
            'total_area_first',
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

        self.original_features = [
            # elevasi
            'elevation_first',

            # suhu
            'temperature_2m_mean_mean',
            'temperature_2m_min_min',
            'temperature_2m_max_max',
            'apparent_temperature_mean_mean',
            'apparent_temperature_min_min',
            'apparent_temperature_max_max',

            # presipitasi
            'precipitation_sum_sum',
            'precipitation_sum_mean',
            'precipitation_sum_max',
            'precipitation_hours_sum',
            'precipitation_hours_mean',

            # kelembapan udara
            'relative_humidity_2m_mean_mean',
            'relative_humidity_2m_min_min',
            'relative_humidity_2m_max_max',

            # tekanan udara
            'pressure_msl_mean_mean',
            'pressure_msl_min_min',
            'pressure_msl_max_max',
            'surface_pressure_mean_mean',

            # angin
            'wind_speed_10m_mean_mean',
            'wind_speed_10m_mean_min',
            'wind_speed_10m_mean_max',
            'wind_speed_10m_min_min',
            'wind_speed_10m_max_max',
            'wind_gusts_10m_mean_mean',
            'wind_gusts_10m_mean_min',
            'wind_gusts_10m_mean_max',
            'wind_gusts_10m_min_min',
            'wind_gusts_10m_max_max',
            'wind_direction_10m_dominant_circular_mean',

            # radiasi dan evapotranspirasi
            'shortwave_radiation_sum_sum',
            'shortwave_radiation_sum_mean',
            'shortwave_radiation_sum_max',
            'et0_fao_evapotranspiration_sum',
            'et0_fao_evapotranspiration_mean',
            'et0_fao_evapotranspiration_max',

            # kondisi tanah
            'soil_moisture_0_to_7cm_mean_mean',
            'soil_moisture_28_to_100cm_mean_mean',
            'soil_temperature_0_to_7cm_mean_mean',
            'soil_temperature_28_to_100cm_mean_mean',

            # durasi matahari
            'daylight_duration_mean',
            'sunshine_duration_mean',

            # land cover
            'Forest_Formation_persentage_first',
            'Mangrove_persentage_first',
            'Forest_Plantation_persentage_first',
            'Wetland_persentage_first',
            'Savannah_persentage_first',
            'Other_Natural_Vegetation_persentage_first',
            'Other_Agricultur_persentage_first',
            'Urban_Area_persentage_first',
            'Other_Non-Vegetation_persentage_first',
            'Mining_Pit_persentage_first',
            'Aquaculture_persentage_first',
            'River,_Lake,_Ocean_persentage_first',
            'Oil_Palm_persentage_first',
            'Rice_Paddy_persentage_first',
            'Coffee_persentage_first',
            'Perennial_Cops_persentage_first',
            'Rubber_persentage_first',
            'Sago_persentage_first',
            'Peat_Swamp_Forest_persentage_first',
            'Timber_Plantation_persentage_first',
            'Rocky_Surface_persentage_first',

            # biodiversitas
            'food_spp_first',
            'food_available?_first'];

    def create_climate_features(self, df):
        def get_col(col):
            if col in df.columns:
                return df[col];
    
        epsylon = 1e-6;
        # rentang suhu dan rentang suhu terasa
        df['TEMP_ANNUAL_RANGE'] = get_col('temperature_2m_max_max') - get_col('temperature_2m_min_min');
        df['APPARENT_TEMP_RANGE'] = get_col('apparent_temperature_max_max') - get_col('apparent_temperature_min_min');

        # intensitas presipitasi per jam hujan
        df['PRECIP_INTENSITY_RATIO_SYM'] = ((get_col('precipitation_sum_sum') - get_col('precipitation_hours_sum')) / 
                                            (get_col('precipitation_sum_sum') + get_col('precipitation_hours_sum') + epsylon));

        # rasio hari terbasah terhadap rata-rata
        df['PRECIP_PEAK_RATIO_SYM'] = ((get_col('precipitation_sum_max') - get_col('precipitation_sum_mean')) / 
                                       (get_col('precipitation_sum_max') + get_col('precipitation_sum_mean') + epsylon));

        # rasio durasi penyinaran terhadap durasi siang
        df['SUNSHINE_DAYLIGHT_RATIO_SYM'] = ((get_col('sunshine_duration_mean') - get_col('daylight_duration_mean')) / 
                                             (get_col('sunshine_duration_mean') + get_col('daylight_duration_mean') + epsylon));

        # indeks ET0 terhadap presipitasi
        df['ARIDITY_INDEX_RATIO_SYM'] = ((get_col('et0_fao_evapotranspiration_sum') - get_col('precipitation_sum_sum')) / 
                                         (get_col('et0_fao_evapotranspiration_sum') + get_col('precipitation_sum_sum') + epsylon));

        # perbedaan kelembapan tanah
        df['SOIL_MOISTURE_DIFF'] = get_col('soil_moisture_0_to_7cm_mean_mean') - get_col('soil_moisture_28_to_100cm_mean_mean');

        # perbedaan suhu tanah
        df['SOIL_TEMPERATURE_DIFF'] = get_col('soil_temperature_0_to_7cm_mean_mean') - get_col('soil_temperature_28_to_100cm_mean_mean');

        # rentang kecepatan angin
        df['WIND_SPEED_RANGE'] = get_col('wind_speed_10m_max_max') - get_col('wind_speed_10m_min_min');

        # rasio gust terhadap kecepatan angin
        df['WIND_GUST_INTENSITY_RATIO_SYM'] = ((get_col('wind_gusts_10m_mean_mean') - get_col('wind_speed_10m_mean_mean')) / 
                                     (get_col('wind_gusts_10m_mean_mean') + get_col('wind_speed_10m_mean_mean') + epsylon));
        return df;

    def select_features(self, df):
        original = [col for col in self.original_features];

        # neu featuren
        engineered = [
            # 'FOREST_TOTAL',
            # 'NATURAL_VEGETATION_TOTAL',
            # 'VEGETATION_WITH_PLANTATION',
            # 'ANTHROPOGENIC_TOTAL',
            # 'FOREST_NATURAL_RATIO_SYM',
            # 'FOREST_TO_AGRICULTURE_RATIO_SYM',
            'TEMP_ANNUAL_RANGE',
            'APPARENT_TEMP_RANGE',
            'PRECIP_INTENSITY_RATIO_SYM',
            'PRECIP_PEAK_RATIO_SYM',
            'SUNSHINE_DAYLIGHT_RATIO_SYM',
            'ARIDITY_INDEX_RATIO_SYM',
            'SOIL_MOISTURE_DIFF',
            'SOIL_TEMPERATURE_DIFF',
            'WIND_SPEED_RANGE',
            'WIND_GUST_INTENSITY_RATIO_SYM'];

        engineered = [col for col in engineered];
        return original + engineered;

    def process_dataset(self, df):
        df = df.copy();
        df = df.fillna(0);
        df = self.create_climate_features(df);
        feature_cols = self.select_features(df);
        metadata = [col for col in self.metadata_cols];
        for col in feature_cols:
            df[col] = pds.to_numeric(df[col], errors='coerce');

        df_result = df[metadata + feature_cols].copy();
        df_result = df_result.loc[:, ~df_result.columns.duplicated()];

        print('Jumlah data:', len(df_result));
        print('Jumlah fitur:', len(feature_cols));
        print('Jumlah metadata:', len(metadata));
        print('Jumlah fitur baru:', len([col for col in feature_cols if col not in self.original_features]));
        return df_result;

    def process(self):
        self.df_neu_feat = self.process_dataset(self.df_neu);

    def get_df(self):
        return self.df_neu_feat;