# // -> Achtung! pip install -r requirements.txt on terminal first!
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
from UTILS import FUNCTION_UTILS;
from API import API_INATURALIST, API_OPEN_METEO;

# // GEOSPATIAL CLASS
class SHAPEFILE:
    def __init__(self):
        self.geopandas_map = None;
        self.map = None;
        self.coords_df = None;
        self.OUTPUT_DIR = FUNCTION_UTILS.get_file('00_iucn', folder=True);

    def get_data(self, shp_path, species, n):
        # // reset
        self.geopandas_map = None; self.map = None; self.coords_df = None;

        sample_cor = self.get_cords(shp_path, n);
        self.make_map(geoseries=sample_cor);
        self.change_to_gdf(species, geoseries=sample_cor);

    def get_cords(self, shp_path, n):
        pecahpecah_gpd = gpd.read_file(shp_path); 
        self.geopandas_map = gpd.GeoSeries([pecahpecah_gpd.union_all()], crs=pecahpecah_gpd.crs);
        return self.geopandas_map.sample_points(n);

    def make_map(self, geoseries):
        map_sample = self.geopandas_map.explore();
        geoseries.explore(m=map_sample, color='red');
        self.map = map_sample;

    def change_to_gdf(self, species, geoseries):
        gdf = geoseries.to_frame(name="geometry").explode(index_parts=False);

        gdf_crs = gdf.to_crs(epsg=4326);
        gdf_crs["longitude"] = gdf_crs.geometry.x;
        gdf_crs["latitude"] = gdf_crs.geometry.y;
        self.coords_df = gdf_crs[["longitude", "latitude"]].reset_index(drop=True);
        self.coords_df['species'] = species;

    def save_to_html(self, filename):
        self.map.save(kind_os.path.join(self.OUTPUT_DIR, filename));

    def save_to_csv(self, filename):
        self.coords_df.to_csv(kind_os.path.join(self.OUTPUT_DIR, filename), encoding="utf-8-sig", index=False);

class GRID:
    def __init__(self, df_master, df_kord):
        self.df_master = df_master;
        self.df_kord = df_kord;
        self.OUTPUT_DIR = FUNCTION_UTILS.get_file('03_landcover', folder=True);

    def drop_duplicate_df(self):
        self.df_kord = self.df_kord.drop_duplicates(subset=["ORIG_FID", "X_PROJ", "Y_PROJ"]);

    def check_unique_pts(self):
        chech = self.df_kord.groupby("ORIG_FID").size();
        print(chech.value_counts().sort_index());

    def labeling_landcover(self):
        self.df_master = self.df_master.drop(columns=['Id']);
        self.df_kord = self.df_kord.drop(columns=['Id', 'OBJECTID']);
        for idx, df in enumerate([self.df_master, self.df_kord]):
            cols_raw = df.columns.tolist();
            cols_lc_raw = [val for val in cols_raw if val.startswith('VALUE_')];
            cols_lc_num = [val[6:] for val in cols_lc_raw];

            dict_neu_label = {};
            for raw, num in zip(cols_lc_raw, cols_lc_num):
                label = lc25_json[num].split();
                label = "_".join(word for word in label)+"_persentage";
                dict_neu_label[raw] = label;

            df = df.rename(columns=dict_neu_label);
            df = self.persentage_landcover(df);
            if idx == 0: self.df_master = None; self.df_master = df;
            if idx == 1: self.df_kord = None; self.df_kord = df;

    def persentage_landcover(self, df):
        cols_lc_true = df.columns.tolist()[:21];
        df["total_area"] = df[cols_lc_true].sum(axis=1);

        for col in cols_lc_true:
            df[col] = df[col] * 100 / df["total_area"];
        return df;

    def process(self):
        self.drop_duplicate_df();
        self.check_unique_pts();
        self.labeling_landcover();
    
    def save_to_csv(self, filename_master, filename_kord):
        self.df_master.to_csv(kind_os.path.join(self.OUTPUT_DIR, filename_master), encoding="utf-8-sig", index=False);
        self.df_kord.to_csv(kind_os.path.join(self.OUTPUT_DIR, filename_kord), encoding="utf-8-sig", index=False);
        print("\nFile", filename_master, "dan", filename_kord, "telah berhasil labeling ulang, dan dihitung persenan trs disimpen...");

# // MAIN CLASS
class PATH_FILE:
    def init_file(state=None):
        if state:
            # // note: btw utk df ini sebenarnya udah dipecah jd 5 csv yg beda utk mudah di req api weathernya, jd kode ni tidak berfungsi lagi lek
            # // note: dan ini btw akan hanya berjalan kalau si process_shp dijalanin, jd jalanin process_shp dlu, bru nnti outputnya csv ini
            global PT_CSV, PA_CSV, PP_CSV, MN_CSV, MM_CSV;
            global HUTAN_LINDUNG_00_SHP, HUTAN_LINDUNG_01_SHP, HUTAN_LINDUNG_02_SHP;
            global PONGO_ABELII_SHP, PONGO_TAPANULIENSIS_SHP, PONGO_PYGMAEUS_SHP;
            global LANDCOVER2025_JSON, MAKANAN_PONGOS_JSON, SPESIES_CR_JSON, WEATHER_CODE_JSON;
            global HUTAN_LINDUNG_00_XLSX, HUTAN_LINDUNG_01_XLSX, HUTAN_LINDUNG_02_XLSX, LANDCOVER2025_GRID_25KM_XLSX, MASTERGRID_25KM_NOKORD_XLSX;

            # // CSV and XLSX File
            HUTAN_LINDUNG_00_XLSX = FUNCTION_UTILS.get_file('hutan_lindung_00.xlsx');
            HUTAN_LINDUNG_01_XLSX = FUNCTION_UTILS.get_file('hutan_lindung_01.xlsx');
            HUTAN_LINDUNG_02_XLSX = FUNCTION_UTILS.get_file('hutan_lindung_02.xlsx');
            LANDCOVER2025_GRID_25KM_XLSX = FUNCTION_UTILS.get_file('LAND_COVER25_PERGRID_25KM.xlsx');
            MASTERGRID_25KM_NOKORD_XLSX = FUNCTION_UTILS.get_file('MASTER_GRID25KM_TRUE_NOKORD.xlsx');
            # // note: btw utk df ini sebenarnya udah dipecah jd 5 csv yg beda utk mudah di req api weathernya, jd kode ni tidak berfungsi lagi lek
            # // note: dan ini btw akan hanya berjalan kalau si process_shp dijalanin, jd jalanin process_shp dlu, bru nnti outputnya csv ini
            PT_CSV = FUNCTION_UTILS.get_file('Pongo_tapanuliensis.csv');
            PA_CSV = FUNCTION_UTILS.get_file('Pongo_abelii.csv');
            PP_CSV = FUNCTION_UTILS.get_file('Pongo_pygmaeus.csv');

            # // SHP File
            # // Hutan Lindung
            dir_ht00 = FUNCTION_UTILS.get_file('WDPA_WDOECM_Nov2026_Public_IDN_shp_0', folder=True);
            dir_ht01 = FUNCTION_UTILS.get_file('WDPA_WDOECM_Nov2026_Public_IDN_shp_1', folder=True);
            dir_ht02 = FUNCTION_UTILS.get_file('WDPA_WDOECM_Nov2026_Public_IDN_shp_2', folder=True);
            HUTAN_LINDUNG_00_SHP = kind_os.path.join(dir_ht00, 'WDPA_WDOECM_Nov2026_Public_IDN_shp-points.shp');
            HUTAN_LINDUNG_01_SHP = kind_os.path.join(dir_ht01, 'WDPA_WDOECM_Nov2026_Public_IDN_shp-points.shp');
            HUTAN_LINDUNG_02_SHP = kind_os.path.join(dir_ht02, 'WDPA_WDOECM_Nov2026_Public_IDN_shp-points.shp');

            # // 5 SPESIES CR
            PONGO_ABELII_SHP = FUNCTION_UTILS.get_file('Pongo_abelii.shp');
            PONGO_PYGMAEUS_SHP = FUNCTION_UTILS.get_file('Pongo_pygmaeus.shp');
            PONGO_TAPANULIENSIS_SHP = FUNCTION_UTILS.get_file('Pongo_tapanuliensis.shp');

            # // JSON File
            LANDCOVER2025_JSON = FUNCTION_UTILS.get_file('label_landcover.json'); 
            MAKANAN_PONGOS_JSON = FUNCTION_UTILS.get_file('makanan_pongo_s.json'); 
            SPESIES_CR_JSON = FUNCTION_UTILS.get_file('spesies_cr.json'); 
            WEATHER_CODE_JSON = FUNCTION_UTILS.get_file('weather_code.json'); 

# // MAIN CLASS
class MAIN:
    def __init__(self, state=None):
        self.INATURALIST = None;
        self.AOM = None;
        if state:
            self.run_main();

    def init_class_other(self):
        self.INATURALIST = API_INATURALIST();
        self.AOM = API_OPEN_METEO();

    def process_json(self):
        global lc25_json, makanan_pongos, spesies_json, weather_dict;

        lc25_json = None;
        with open(LANDCOVER2025_JSON, mode='r', encoding='utf-8') as lc25:
            lc25_json =  json.load(lc25);
        
        makanan_pongos = None;
        with open(MAKANAN_PONGOS_JSON, mode='r', encoding='utf-8') as mkn:
            makanan_pongos =  json.load(mkn);
    
        spesies_json = None;
        with open(SPESIES_CR_JSON, mode='r', encoding='utf-8') as scr:
            spesies_json =  json.load(scr);

        weather_json = None;
        with open(WEATHER_CODE_JSON, mode='r', encoding='utf-8') as wc:
            weather_json =  json.load(wc);
        weather_dict = {};
        for key, val in weather_json.items():
            weather_dict[int(key)] = val;
    
    def process_xlsx(self):
        global LC25_GRID_25KM_XL, MASTERLC25_GRID_25KM_NOKORD_XL;
        LC25_GRID_25KM_XL = pds.read_excel(LANDCOVER2025_GRID_25KM_XLSX);
        MASTERLC25_GRID_25KM_NOKORD_XL = pds.read_excel(MASTERGRID_25KM_NOKORD_XLSX);

    def process_csv_pongos(self):
        # // note: btw utk df ini sebenarnya udah dipecah jd 5 csv yg beda utk mudah di req api weathernya, jd kode ni tidak berfungsi lagi lek
        # // note: dan ini btw akan hanya berjalan kalau si process_shp dijalanin, jd jalanin process_shp dlu, bru nnti outputnya csv ini
        global df_Pongo_tapanuliensis, df_Pongo_abelii, df_Pongo_pygmaeus;

        df_Pongo_tapanuliensis = pds.read_csv(PT_CSV);
        df_Pongo_abelii = pds.read_csv(PA_CSV);
        df_Pongo_pygmaeus = pds.read_csv(PP_CSV);
  
    def process_geopatial(self):
        # self.process_shp();
        self.process_grid();

    def process_grid(self):
        GRID_LC25 = GRID(df_master=MASTERLC25_GRID_25KM_NOKORD_XL, df_kord=LC25_GRID_25KM_XL);
        GRID_LC25.process();
        GRID_LC25.save_to_csv(filename_master="persen_lc25_master_nokord.csv", filename_kord="persen_lc25_kord.csv");

    def process_shp(self):
        SHP = SHAPEFILE();
        list_spesices = list(spesies_json.keys());
        list_shp_paths = [PONGO_TAPANULIENSIS_SHP, PONGO_ABELII_SHP, PONGO_PYGMAEUS_SHP];
        list_csvs = ["Pongo_tapanuliensis.csv", "Pongo_abelii.csv", "Pongo_pygmaeus.csv"];
        list_htmls = ["Pongo_tapanuliensis.html", "Pongo_abelii.html", "Pongo_pygmaeus.html"];
        n = 333;

        for sp, shp, csv, html in zip(list_spesices, list_shp_paths, list_csvs, list_htmls):
            SHP.get_data(shp_path=shp, species=sp, n=n);
            SHP.save_to_csv(filename=csv);
            SHP.save_to_html(filename=html);

    def process_api_inaturalist(self):
        self.INATURALIST.get_data(spesies_dict=makanan_pongos, accurate=True);

    def process_api_openmeteo(self):
        # // note: dan ini btw akan hanya berjalan kalau si process_shp dijalanin, jd jalanin process_shp dlu, bru nnti outputnya csv ini
        self.iucn_animal_cr_weather();

    def iucn_animal_cr_weather(self):
        START_DATE = "2023-01-01";
        END_DATE = "2024-01-01";

        # // note: btw utk df ini sebenarnya udah dipecah jd 5 csv yg beda utk mudah di req api weathernya, jd kode ni tidak berfungsi lagi lek
        # // note: dan ini btw akan hanya berjalan kalau si process_shp dijalanin, jd jalanin process_shp dlu, bru nnti outputnya csv ini
        self.AOM.get_data(df_Pongo_tapanuliensis, start=START_DATE, end=END_DATE);
        self.AOM.save_to_csv('Pongo_tapanuliensis_obs_inaturalist_weather_03.csv');

        self.AOM.get_data(df_Pongo_abelii, start=START_DATE, end=END_DATE);
        self.AOM.save_to_csv('Pongo_abelii_obs_inaturalist_weather.csv');

        self.AOM.get_data(df_Pongo_pygmaeus, start=START_DATE, end=END_DATE);
        self.AOM.save_to_csv('Pongo_pygmaeus_obs_inaturalist_weather.csv');
    
    def run_main(self):
        PATH_FILE.init_file(state=True);
        self.init_class_other();

        self.process_json();
        # self.process_xlsx();
        # self.process_geopatial();
        # self.process_csv_pongos();
        self.process_api_inaturalist(); 
        # self.process_api_openmeteo();

# // run this main class
RUN_MAIN = MAIN(state=True);