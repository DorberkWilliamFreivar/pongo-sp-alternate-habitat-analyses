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
        global html, Path, Markdown, IFrame, HTML, display, paths, random, Element, folium;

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
        import paths;
        import random;

        from branca.element import Element;
        import folium;

importLibs(state=True);
from UTILS import FUNCTION_UTILS;
from API import API_INATURALIST, API_OPEN_METEO;

class SHAPEFILE_HUTAN_LINDUNG:
    def __init__(self):
        self.geopandas_map = None;
        self.gdf_shp = None;
        self.map = None;
        self.coords_df = None;
        self.OUTPUT_DIR = FUNCTION_UTILS.get_file('04_pendukung', folder=True);

    def get_data(self, shp_path, n):
        # // reset
        self.gdf_shp = None; self.geopandas_map = None; self.map = None; self.coords_df = None;

        sample_cor = self.get_cords(shp_path, n);
        self.make_map(geoseries=sample_cor);
        self.change_to_gdf(geoseries=sample_cor);

    def get_cords(self, shp_path, n):
        pecahpecah_gpd = gpd.read_file(shp_path);
        self.gdf_shp = pecahpecah_gpd; 
        self.geopandas_map = pecahpecah_gpd.geometry;
        return self.geopandas_map.sample_points(n);

    def make_map(self, geoseries):
        map_sample = self.geopandas_map.explore();
        geoseries.explore(m=map_sample, color='red');
        self.map = map_sample;

    def change_to_gdf(self, geoseries):
        cords_series = geoseries.explode(index_parts=False).to_crs(epsg=4326);
        fid_vals = cords_series.index.to_numpy();
        self.coords_df = pds.DataFrame({"FID": fid_vals,
                                        "longitude": cords_series.geometry.x,
                                        "latitude": cords_series.geometry.y});

    def save_to_html(self, filename):
        OUT = FUNCTION_UTILS.get_file('html', folder=True);
        self.map.save(kind_os.path.join(OUT, filename));

    def save_to_csv(self, filename):
        self.coords_df.to_csv(kind_os.path.join(self.OUTPUT_DIR, filename), encoding="utf-8-sig", index=False);

# // CODE PROCESS RUN IN HERE DISINI 
# SHP_HL = SHAPEFILE_HUTAN_LINDUNG();
# SHP_HL.get_data(FUNCTION_UTILS.get_file('HUTAN_LINDUNG_00.shp'), n=40);
# SHP_HL.save_to_csv('HUTAN_LINDUNG_00.csv');
# SHP_HL.save_to_html('HUTAN_LINDUNG_00.html');

# SHP_HL.get_data(FUNCTION_UTILS.get_file('HUTAN_LINDUNG_01.shp'), n=40);
# SHP_HL.save_to_csv('HUTAN_LINDUNG_01.csv');
# SHP_HL.save_to_html('HUTAN_LINDUNG_01.html');

class SAMPLING_KORDS:
    def __init__(self, df_master=None, df_hl=None, df_pa=None, df_pt=None, df_pp=None, just_get=False):
        if just_get == False:
            SEED = 67;
            self.df_pa = df_pa.copy();
            self.df_pt = df_pt.copy();
            self.df_pp = df_pp.copy();
            self.df_master_lc = df_master.copy();
            self.df_supermaster_hl = df_hl.copy();
            self.list_lons_s = []; self.list_lats_s = [];
            self.list_lons_p = []; self.list_lats_p = [];
            self.df_weather_trts = None; self.df_weather_preds = None; self.df_sampling = None; self.AOM = None; 
            random.seed(SEED);

    def get_json(self):
        dict_smpl = None;
        with open(FUNCTION_UTILS.get_file("grid_sample.json"), mode='r', encoding='utf-8') as smp:
            dict_smpl = json.load(smp);
        return dict_smpl;

    def get_coords_sample(self, lon_min, lon_max, lat_min, lat_max):
        lon_s = random.uniform(lon_min, lon_max);
        lon_s = float(f"{lon_s:.6f}");
        lat_s = random.uniform(lat_min, lat_max);
        lat_s = float(f"{lat_s:.6f}");
        return lon_s, lat_s;

    def get_800_trts(self, dict_json):
        for pulau, grids in dict_json.items():
            for grid_no, grid in grids.items():
                for n in range(grid['JUMLAH']):
                    lon_s, lat_s = self.get_coords_sample(grid['LON_MIN'], grid['LON_MAX'], grid['LAT_MIN'], grid['LAT_MAX'])
                    self.list_lons_s.append(lon_s);
                    self.list_lats_s.append(lat_s);
        
        self.df_sampling = pds.DataFrame({'species': ['pseudo absence trts' for i in range(len(self.list_lons_s))],
                                          'longitude': self.list_lons_s,
                                          'latitude': self.list_lats_s}); 

    def parse_ids(self, row_grids):
        self.lst_alls_grids_hl += list(row_grids);
              
    def get_200_pred(self):
        #// forest > 50, di hutan lindung
        DESIG_PRIOR = [
            "National Park",
            "Taman Nasional",
            "Suaka Margasatwa",
            "Cagar Alam",
            "Nature Reserve",
            "Taman Hutan Raya",
            "KSA/KPA",
            "Wildlife Reserve",
            "Wildlife Sanctuary",
            "Grand Forest Park"
        ];
        DESIG_SECONDARY = [
            "Taman Wisata Alam",
            "Nature Recreation Park",
            "Taman Buru",
            "Game Reserve",
            "UNESCO-MAB Biosphere Reserve",
            "World Heritage Site (natural or mixed)",
            "Wetland of International Importance (Ramsar Site)"
        ];
        DESIG_CANDIDATE = DESIG_PRIOR + DESIG_SECONDARY;
        self.df_supermaster_hl = self.df_supermaster_hl[self.df_supermaster_hl['DESIG'].isin(DESIG_CANDIDATE)];
        self.lst_alls_grids_hl = [];
        self.df_supermaster_hl['GRIDS_IDS'].apply(self.parse_ids);
        self.grid_df = pds.DataFrame({'GRID_ID': self.lst_alls_grids_hl});
  
    def pre_data(self):
        dict_smpl = self.get_json();
        self.get_800_trts(dict_json=dict_smpl);
        self.get_200_pred();
    
    def merge_dfgrid(self):
        self.df_sampling = self.df_sampling.merge(self.df_master_lc, left_on='GRID_ID', right_on='GRID_ID', how='left');
        self.grid_df = self.grid_df.merge(self.df_master_lc, left_on='GRID_ID', right_on='GRID_ID', how='left');

    def landcover_filter(self):
        self.forest = self.df_sampling.loc[(self.df_sampling['Forest_Formation_persentage'] < 1.0) & (self.df_sampling['Peat_Swamp_Forest_persentage'] < 1.0)];
        # display(self.forest);
        # display(self.forest.shape);
        # print(f"grid unik:{self.forest['GRID_ID'].nunique()}");

        self.urban = self.df_sampling.loc[(self.df_sampling['Urban_Area_persentage'] > 35.0)];
        # display(self.urban);
        # display(self.urban.shape);
        # print(f"grid unik:{self.urban['GRID_ID'].nunique()}");

        self.savannah = self.df_sampling.loc[(self.df_sampling['Savannah_persentage'] > 30.0)];
        # display(self.savannah);
        # display(self.savannah.shape);
        # print(f"grid unik:{self.savannah['GRID_ID'].nunique()}");

        self.sawit = self.df_sampling.loc[(self.df_sampling['Oil_Palm_persentage'] > 60.0)];
        # display(self.sawit);
        # display(self.sawit.shape);
        # print(f"grid unik:{self.sawit['GRID_ID'].nunique()}");

        self.df_sampling_filtered = pds.concat([self.forest, self.urban, self.savannah,self.sawit], axis=0, ignore_index=True);
        # display(self.df_sampling_filtered);
        # print(f"grid unik:{self.df_sampling_filtered['GRID_ID'].nunique()}");

        # // preds
        self.grid_df = self.grid_df.loc[(self.grid_df['Forest_Formation_persentage'] > 75.0) | (self.grid_df['Peat_Swamp_Forest_persentage'] > 75.0)];
        # display(self.grid_df);
        # display(self.grid_df.shape);
        # print(f"grid unik:{self.grid_df['GRID_ID'].nunique()}");

    def check_forbiden_grid(self, lon_min, lon_max, lat_min, lat_max):
        grid_dissallowed = {
            'lat_min': -1.752056,
            'lat_max': 1.837542,
            'lon_min': 111.516845,
            'lon_max': 116.001674,
        };
        if grid_dissallowed['lat_min'] <= lat_min <= lat_max <= grid_dissallowed['lat_max'] and grid_dissallowed['lon_min'] <= lon_min <= lon_max <= grid_dissallowed['lon_max']:
            print('oyyy salah');
            return 1;
        else: return 0;

    def aggregateing(self):
        # // smpling trts
        self.df_sampling_filtered = self.df_sampling_filtered.drop(columns=['latitude', 'longitude']);
        self.df_sampling_filtered = self.df_sampling_filtered.groupby('GRID_ID', as_index=False).agg(lon_min=('lon_min', 'min'),
                                                                                                    lon_max=('lon_max', 'max'),
                                                                                                    lat_min=('lat_min', 'min'),
                                                                                                    lat_max=('lat_max', 'max'));
        self.df_sampling_filtered[['longitude', 'latitude']] = self.df_sampling_filtered.apply(
            lambda row: self.get_coords_sample(row['lon_min'], row['lon_max'], row['lat_min'], row['lat_max']), axis=1, result_type='expand'
        ); 
        self.df_sampling_filtered['species'] = 'pseudo absence trts'; 
        self.df_sampling_filtered = self.df_sampling_filtered.drop(columns=['lon_min', 'lon_max', 'lat_min', 'lat_max']);
        self.df_sampling_filtered['GRID_ID'] = self.df_sampling_filtered['GRID_ID'].astype("Int64");

        # // smpling prd
        self.df_preds_sampling_filtered = self.grid_df.groupby('GRID_ID', as_index=False).agg(lon_min=('lon_min', 'min'),
                                                                                            lon_max=('lon_max', 'max'),
                                                                                            lat_min=('lat_min', 'min'),
                                                                                            lat_max=('lat_max', 'max'));
        self.df_preds_sampling_filtered[['longitude', 'latitude']] = self.df_preds_sampling_filtered.apply(
            lambda row: self.get_coords_sample(row['lon_min'], row['lon_max'], row['lat_min'], row['lat_max']), axis=1, result_type='expand'
        ); 
        self.df_preds_sampling_filtered['species'] = 'pseudo absence preds'; 

        # // isin 0 (smpling prd main - smpling trts)
        self.df_sampling_filtered = self.df_sampling_filtered[~self.df_sampling_filtered['GRID_ID'].isin(self.df_preds_sampling_filtered['GRID_ID'])].copy();

        # // isin 1 (df pongo sp main - smpling prd)
        self.df_preds_sampling_filtered = self.df_preds_sampling_filtered[~self.df_preds_sampling_filtered['GRID_ID'].isin(self.df_pa['GRID_ID'])].copy();
        self.df_preds_sampling_filtered = self.df_preds_sampling_filtered[~self.df_preds_sampling_filtered['GRID_ID'].isin(self.df_pt['GRID_ID'])].copy();
        self.df_preds_sampling_filtered = self.df_preds_sampling_filtered[~self.df_preds_sampling_filtered['GRID_ID'].isin(self.df_pp['GRID_ID'])].copy();

        self.df_preds_sampling_filtered['forbiden_grid'] = self.df_preds_sampling_filtered.apply(
            lambda row: self.check_forbiden_grid(row['lon_min'], row['lon_max'], row['lat_min'], row['lat_max']), axis=1
        );
        self.df_preds_sampling_filtered = self.df_preds_sampling_filtered[self.df_preds_sampling_filtered['forbiden_grid'] == 0];
        self.df_preds_sampling_filtered = self.df_preds_sampling_filtered.drop(columns=['lon_min', 'lon_max', 'lat_min', 'lat_max']);
        print(f"GRID unik:{self.df_preds_sampling_filtered['GRID_ID'].nunique()}");

        # // isin 2 (df pongo sp main - smpling trts)
        self.df_sampling_filtered = self.df_sampling_filtered[~self.df_sampling_filtered['GRID_ID'].isin(self.df_pa['GRID_ID'])].copy();
        self.df_sampling_filtered = self.df_sampling_filtered[~self.df_sampling_filtered['GRID_ID'].isin(self.df_pt['GRID_ID'])].copy();
        self.df_sampling_filtered = self.df_sampling_filtered[~self.df_sampling_filtered['GRID_ID'].isin(self.df_pp['GRID_ID'])].copy();
        print(f"GRID unik:{self.df_sampling_filtered['GRID_ID'].nunique()}");

        OUT_CSV = FUNCTION_UTILS.get_file('SAMPLING', folder=True);
        self.df_preds_sampling_filtered.to_csv(kind_os.path.join(OUT_CSV, 'preds_sample.csv'), encoding="utf-8-sig", index=False);
        self.df_sampling_filtered.to_csv(kind_os.path.join(OUT_CSV, 'trts_sample.csv'), encoding="utf-8-sig", index=False);

    def create_map(self, df, text, filename):
        map = folium.Map(location=[-2.5, 118], zoom_start=5, tiles="OpenStreetMap");
        for _, row in df.iterrows():
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=3,
                color='red',
                fill=True,
                fill_color='red',
                fill_opacity=0.7
            ).add_to(map);
        title_html = f"""
        <div style="
            position: fixed;
            top: 10px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 9999;
            background-color: white;
            padding: 10px 20px;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.3);
            font-size: 10px;
            font-weight: bold;
        ">
            {text}
        </div>
        """;
        map.get_root().html.add_child(Element(title_html));
        map.save(filename);

    def api_open_meteo_req(self):
        START_DATE = "2023-01-01";
        END_DATE = "2024-01-01";

        # // ini dijalanin sekali, tp nnti dicomment aja, soalnya dipecah jadi 13 device atau 13 dfs
        self.AOM = API_OPEN_METEO();
        self.AOM.get_data(self.df_sampling_filtered, start=START_DATE, end=END_DATE);
        self.AOM.get_data(self.df_preds_sampling_filtered, start=START_DATE, end=END_DATE);

    def get_weather(self):
        # ini sesuaiin sama nama file csv mu yah, kan ada total 13 device atau 13 csc
        lst_w_preds = ['weather_preds_sample_00.csv', 'weather_preds_sample_01.csv', 'weather_preds_sample_02.csv', 'weather_preds_sample_03.csv'];
        lst_w_trts = ['weather_trts_sample_00.csv', 'weather_trts_sample_01.csv', 'weather_trts_sample_02.csv', 
                       'weather_trts_sample_03.csv', 'weather_trts_sample_04.csv', 'weather_trts_sample_05.csv'];
        lst_df_w_preds = [pds.read_csv(FUNCTION_UTILS.get_file(file)) for file in lst_w_preds];
        lst_df_w_trts = [pds.read_csv(FUNCTION_UTILS.get_file(file)) for file in lst_w_trts];
        self.concat_weathers(list_df_weather_trts=lst_df_w_trts, list_df_weather_preds=lst_df_w_preds);

    def concat_weathers(self, list_df_weather_trts, list_df_weather_preds):
        self.df_weather_trts = pds.concat(list_df_weather_trts, axis=0, ignore_index=True);
        self.df_weather_preds = pds.concat(list_df_weather_preds, axis=0, ignore_index=True);

        OUT_HTML = FUNCTION_UTILS.get_file('html', folder=True);
        self.create_map(self.df_weather_trts, text="Peta Sampling TrTs", filename=kind_os.path.join(OUT_HTML, "sampling_trts.html"));
        self.create_map(self.df_weather_preds, text="Peta Sampling Preds", filename=kind_os.path.join(OUT_HTML, "sampling_preds.html"));

        OUT_CSV_P = FUNCTION_UTILS.get_file('PREDS', folder=True);
        OUT_CSV_T = FUNCTION_UTILS.get_file('TRTS', folder=True);
        self.df_weather_trts.to_csv(kind_os.path.join(OUT_CSV_T, 'weather_trts_all.csv'), encoding="utf-8-sig", index=False);
        self.df_weather_preds.to_csv(kind_os.path.join(OUT_CSV_P, 'weather_preds_all.csv'), encoding="utf-8-sig", index=False);
    
    def get_data(self):
        # self.merge_dfgrid();
        # self.landcover_filter();
        # self.aggregateing();
        # self.api_open_meteo_req(); # // ini tidak dijalankan, karena proses req dipisah per13 device, karena keterbasatam, ini sebagai strukturnya ajahh. kalau bnyk duit, beliin api pls
        self.get_weather();

# // disini, file potongan csv weathrenya udah ada, jd tinggal diconcat makanya cm make get_weather(), proses samplingnya beda lg
SK = SAMPLING_KORDS(just_get=True);
SK.get_data();