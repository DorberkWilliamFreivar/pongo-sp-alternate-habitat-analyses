# // -> Achtung! pip install -r requirements.txt on terminal first!

# // UTILS CLASS
class FUNCTION_UTILS:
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

    def get_file(target, folder=None):
        BASE_DIR = kind_os.getcwd();
        for curr_folder, list_folders, list_files in kind_os.walk(BASE_DIR):
            if folder:
                if target in list_folders:
                    return kind_os.path.join(curr_folder, target);
                
            if target in list_files:
                return kind_os.path.join(curr_folder, target);
        return None;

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

# // API CLASS
class API_OPEN_METEO:
    def __init__(self):
        cache_session = requests_cache.CachedSession('.cache', expire_after=3600);
        retry_session = retry(cache_session, retries=5, backoff_factor=0.2);
        self.openmeteo = openmeteo_requests.Client(session=retry_session);

        self.url = "https://archive-api.open-meteo.com/v1/archive";
        self.OUTPUT_DIR = FUNCTION_UTILS.get_file('02_cuaca_iklim', folder=True);
        self.merged_df = None;
        self.df = None;

    def get_params(self, lat, lon, start, end):
        return  {
            "latitude": lat,
            "longitude": lon,
            "start_date": start,
            "end_date": end,
            "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", "apparent_temperature_max", "apparent_temperature_min", "precipitation_sum", "rain_sum", "precipitation_hours", "sunrise", "sunset", "daylight_duration", "sunshine_duration", "wind_speed_10m_max", "wind_gusts_10m_max", "wind_direction_10m_dominant", "shortwave_radiation_sum", "et0_fao_evapotranspiration", "soil_moisture_0_to_7cm_mean", "soil_moisture_28_to_100cm_mean", "wind_gusts_10m_mean", "wind_speed_10m_mean", "wind_gusts_10m_min", "wind_speed_10m_min", "relative_humidity_2m_mean", "relative_humidity_2m_max", "relative_humidity_2m_min", "pressure_msl_mean", "temperature_2m_mean", "apparent_temperature_mean", "surface_pressure_mean", "surface_pressure_max", "surface_pressure_min", "pressure_msl_max", "pressure_msl_min", "soil_temperature_0_to_7cm_mean", "soil_temperature_28_to_100cm_mean"],
            "timezone": "auto",
        }

    def get_data(self, df, start, end):
        self.df = df;

        this_spesies = self.df['species'].tolist()[0];
        list_lat = self.df['latitude'].tolist();
        list_lon = self.df['longitude'].tolist();
        list_all_df = [];

        i=0;
        for lat, lon in zip(list_lat, list_lon):
            i+=1;
            val = len(self.df);
            params = self.get_params(lat, lon, start=start, end=end);

            responses = self.openmeteo.weather_api(self.url, params=params);
            response = responses[0];
            lt = f"{abs(response.Latitude())}°{'S' if response.Latitude() < 0 else 'N'}";
            lg = f"{abs(response.Longitude())}°{'W' if response.Longitude() < 0 else 'E'}";
            elev = response.Elevation();
            tmz_offset_sec = response.UtcOffsetSeconds();  
            tmz_offset_jam = tmz_offset_sec / 3600;     
            pls_min = "+" if tmz_offset_sec >= 0 else "";
            timezone = f"GMT{pls_min}{tmz_offset_jam}";    

            # // debug
            print('Start', start,'End:', end, 'Kords:', lt, lg, "elev:", elev, "tmz: ", timezone);
            print(f"[ON] Request ke-{i} untuk spesies {this_spesies} dari total {val} obs");
            persen = (i * 100) / val;
            print(f"[ON] Proses untuk spesies ini baru: {persen:.2f}% atau {i}/{val}\n");

            daily = response.Daily();
            daily_weather_code = daily.Variables(0).ValuesAsNumpy();
            daily_temperature_2m_max = daily.Variables(1).ValuesAsNumpy();
            daily_temperature_2m_min = daily.Variables(2).ValuesAsNumpy();
            daily_apparent_temperature_max = daily.Variables(3).ValuesAsNumpy();
            daily_apparent_temperature_min = daily.Variables(4).ValuesAsNumpy();
            daily_precipitation_sum = daily.Variables(5).ValuesAsNumpy();
            daily_rain_sum = daily.Variables(6).ValuesAsNumpy();
            daily_precipitation_hours = daily.Variables(7).ValuesAsNumpy();
            daily_sunrise = daily.Variables(8).ValuesInt64AsNumpy();
            daily_sunset = daily.Variables(9).ValuesInt64AsNumpy();
            daily_daylight_duration = daily.Variables(10).ValuesAsNumpy();
            daily_sunshine_duration = daily.Variables(11).ValuesAsNumpy();
            daily_wind_speed_10m_max = daily.Variables(12).ValuesAsNumpy();
            daily_wind_gusts_10m_max = daily.Variables(13).ValuesAsNumpy();
            daily_wind_direction_10m_dominant = daily.Variables(14).ValuesAsNumpy();
            daily_shortwave_radiation_sum = daily.Variables(15).ValuesAsNumpy();
            daily_et0_fao_evapotranspiration = daily.Variables(16).ValuesAsNumpy();
            daily_soil_moisture_0_to_7cm_mean = daily.Variables(17).ValuesAsNumpy();
            daily_soil_moisture_28_to_100cm_mean = daily.Variables(18).ValuesAsNumpy();
            daily_wind_gusts_10m_mean = daily.Variables(19).ValuesAsNumpy();
            daily_wind_speed_10m_mean = daily.Variables(20).ValuesAsNumpy();
            daily_wind_gusts_10m_min = daily.Variables(21).ValuesAsNumpy();
            daily_wind_speed_10m_min = daily.Variables(22).ValuesAsNumpy();
            daily_relative_humidity_2m_mean = daily.Variables(23).ValuesAsNumpy();
            daily_relative_humidity_2m_max = daily.Variables(24).ValuesAsNumpy();
            daily_relative_humidity_2m_min = daily.Variables(25).ValuesAsNumpy();
            daily_pressure_msl_mean = daily.Variables(26).ValuesAsNumpy();
            daily_temperature_2m_mean = daily.Variables(27).ValuesAsNumpy();
            daily_apparent_temperature_mean = daily.Variables(28).ValuesAsNumpy();
            daily_surface_pressure_mean = daily.Variables(29).ValuesAsNumpy();
            daily_surface_pressure_max = daily.Variables(30).ValuesAsNumpy();
            daily_surface_pressure_min = daily.Variables(31).ValuesAsNumpy();
            daily_pressure_msl_max = daily.Variables(32).ValuesAsNumpy();
            daily_pressure_msl_min = daily.Variables(33).ValuesAsNumpy();
            daily_soil_temperature_0_to_7cm_mean = daily.Variables(34).ValuesAsNumpy();
            daily_soil_temperature_28_to_100cm_mean = daily.Variables(35).ValuesAsNumpy();

            daily_data = {
                "date": pds.date_range(
                    start = pds.to_datetime(daily.Time(), unit = "s", utc = True),
                    end =  pds.to_datetime(daily.TimeEnd(), unit = "s", utc = True),
                    freq = pds.Timedelta(seconds = daily.Interval()),
                    inclusive = "left"
                ).tz_convert(response.Timezone().decode())
            };

            daily_data["weather_code"] = daily_weather_code;
            daily_data["temperature_2m_max"] = daily_temperature_2m_max;
            daily_data["temperature_2m_min"] = daily_temperature_2m_min;
            daily_data["apparent_temperature_max"] = daily_apparent_temperature_max;
            daily_data["apparent_temperature_min"] = daily_apparent_temperature_min;
            daily_data["precipitation_sum"] = daily_precipitation_sum;
            daily_data["rain_sum"] = daily_rain_sum;
            daily_data["precipitation_hours"] = daily_precipitation_hours;
            daily_data["sunrise"] = pds.to_datetime(daily_sunrise, unit = "s", utc = True).tz_convert(response.Timezone().decode());
            daily_data["sunset"] = pds.to_datetime(daily_sunset, unit = "s", utc = True).tz_convert(response.Timezone().decode());
            daily_data["daylight_duration"] = daily_daylight_duration;
            daily_data["sunshine_duration"] = daily_sunshine_duration;
            daily_data["wind_speed_10m_max"] = daily_wind_speed_10m_max;
            daily_data["wind_gusts_10m_max"] = daily_wind_gusts_10m_max;
            daily_data["wind_direction_10m_dominant"] = daily_wind_direction_10m_dominant;
            daily_data["shortwave_radiation_sum"] = daily_shortwave_radiation_sum;
            daily_data["et0_fao_evapotranspiration"] = daily_et0_fao_evapotranspiration;
            daily_data["soil_moisture_0_to_7cm_mean"] = daily_soil_moisture_0_to_7cm_mean;
            daily_data["soil_moisture_28_to_100cm_mean"] = daily_soil_moisture_28_to_100cm_mean;
            daily_data["wind_gusts_10m_mean"] = daily_wind_gusts_10m_mean;
            daily_data["wind_speed_10m_mean"] = daily_wind_speed_10m_mean;
            daily_data["wind_gusts_10m_min"] = daily_wind_gusts_10m_min;
            daily_data["wind_speed_10m_min"] = daily_wind_speed_10m_min;
            daily_data["relative_humidity_2m_mean"] = daily_relative_humidity_2m_mean;
            daily_data["relative_humidity_2m_max"] = daily_relative_humidity_2m_max;
            daily_data["relative_humidity_2m_min"] = daily_relative_humidity_2m_min;
            daily_data["pressure_msl_mean"] = daily_pressure_msl_mean;
            daily_data["temperature_2m_mean"] = daily_temperature_2m_mean;
            daily_data["apparent_temperature_mean"] = daily_apparent_temperature_mean;
            daily_data["surface_pressure_mean"] = daily_surface_pressure_mean;
            daily_data["surface_pressure_max"] = daily_surface_pressure_max;
            daily_data["surface_pressure_min"] = daily_surface_pressure_min;
            daily_data["pressure_msl_max"] = daily_pressure_msl_max;
            daily_data["pressure_msl_min"] = daily_pressure_msl_min;
            daily_data["soil_temperature_0_to_7cm_mean"] = daily_soil_temperature_0_to_7cm_mean;
            daily_data["soil_temperature_28_to_100cm_mean"] = daily_soil_temperature_28_to_100cm_mean;

            daily_dataframe = pds.DataFrame(data=daily_data);
            daily_dataframe.insert(0, "spesies", this_spesies);
            daily_dataframe.insert(1, "latitude", lat);
            daily_dataframe.insert(2, "longitude", lon);
            daily_dataframe.insert(3, "elevation", elev);
            daily_dataframe.insert(4, "timezone", timezone);
            daily_dataframe["weather"] = daily_dataframe["weather_code"].map(weather_dict);
            list_all_df.append(daily_dataframe);
            time.sleep(0.9);

        # // debug
        print(f"[SUCCESS] Banyak data obs tuk spesies {this_spesies}: {val}");
        print('Request harus dijeda 0.9 detik dulu...\n');
        self.merge_df(list_all_df);
    
    def merge_df(self, df):
        self.merged_df = pds.concat(df, ignore_index=True);

    def save_to_csv(self, filename):
        self.merged_df.to_csv(kind_os.path.join(self.OUTPUT_DIR, filename), encoding="utf-8-sig", index=False);
        print("\nFile", filename, "telah berhasil disimpen...");

class API_INATURALIST:
    def __init__(self):
        self.url = "https://api.inaturalist.org/v1/observations";
        self.OUTPUT_DIR = FUNCTION_UTILS.get_file('01_inaturalist', folder=True);

    def get_params(self, taxon, index, accurate):
        params_dict = {
            "taxon_name": taxon,
            "place_id": 6966,
            "geo": True,
            "quality_grade": "research",
            "per_page": 1,
            "page": index
        };
        if accurate:
            params_dict['obscuration'] = None;
        return params_dict;

    def get_data_perspesies(self, key, val, accurate):
        all_observations = [];
        cords_none = 0;
        for i in range(1, val+1):
            params = self.get_params(taxon=key, index=i, accurate=accurate);
            respons = req.get(self.url, params=params);
            data = respons.json();

            # // debug
            print(f"[ON] Request ke-{i} untuk spesies {key} dari total {val} obs");
            persen = (i * 100) / val;
            print(f"[ON] Proses untuk spesies ini baru: {persen:.2f}% atau {i}/{val}\n");

            for obs in data["results"]:
                geojson = obs.get("geojson");
                coords = geojson.get("coordinates") if geojson else None;

                if not coords:
                    cords_none += 1;
                    continue;
                observation = {
                    "observation_id": obs["id"],
                    "taxon_id": obs["taxon"]["id"],
                    "species": obs["taxon"]["name"],
                    "latitude": coords[1],
                    "longitude": coords[0],
                    "observed_on": obs["observed_on"], # / ini g detail
                    "time_observed_at": obs["time_observed_at"],
                    "quality_grade": obs["quality_grade"],
                    "positional_accuracy": obs["positional_accuracy"],
                    "obscured": obs["obscured"]
                };
                all_observations.append(observation);
            time.sleep(1.5);
        
        # // debug
        if val == len(all_observations):
            print(f"[SUCCESS] Banyak data obs tuk spesies {key}: {len(all_observations)}");
        else:
            print(f"[WARNING] Banyak data obs tuk spesies {key}: {len(all_observations)}");
            print(f"[WARNING] Ada data obs coord yg None: {cords_none} data");
        print('Request harus dijeda 0.9 detik dulu...\n');

        df = pds.DataFrame(all_observations);
        self.save_to_csv(df, key);

    def save_to_csv(self, df, spesies):
        sp_list = spesies.split();
        spesies_ = "_".join(word for word in sp_list);
        filename = kind_os.path.join(self.OUTPUT_DIR, spesies_+'.csv');
        df.to_csv(filename, index=False);

    def get_data(self, spesies_dict, accurate=False):
        for key, val in spesies_dict.items():
            self.get_data_perspesies(key, val, accurate);
            time.sleep(0.9);

# // MAIN CLASS
class PATH_FILE:
    def init_file(state=None):
        if state:
            # // note: btw utk df ini sebenarnya udah dipecah jd 5 csv yg beda utk mudah di req api weathernya, jd kode ni tidak berfungsi lagi lek
            # // note: dan ini btw akan hanya berjalan kalau si process_shp dijalanin, jd jalanin process_shp dlu, bru nnti outputnya csv ini
            # global PT_CSV, PA_CSV, PP_CSV, MN_CSV, MM_CSV;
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
            # PT_CSV = FUNCTION_UTILS.get_file('Pongo_tapanuliensis.csv');
            # PA_CSV = FUNCTION_UTILS.get_file('Pongo_abelii.csv');
            # PP_CSV = FUNCTION_UTILS.get_file('Pongo_pygmaeus.csv');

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
        # global df_Pongo_tapanuliensis, df_Pongo_abelii, df_Pongo_pygmaeus;

        # df_Pongo_tapanuliensis = pds.read_csv(PT_CSV);
        # df_Pongo_abelii = pds.read_csv(PA_CSV);
        # df_Pongo_pygmaeus = pds.read_csv(PP_CSV);
        pass
  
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
        # self.iucn_animal_cr_weather();
        self.sampling_weather();

    def sampling_weather(self):
        pass

    def iucn_animal_cr_weather(self):
        START_DATE = "2023-01-01";
        END_DATE = "2024-01-01";

        # // note: btw utk df ini sebenarnya udah dipecah jd 5 csv yg beda utk mudah di req api weathernya, jd kode ni tidak berfungsi lagi lek
        # // note: dan ini btw akan hanya berjalan kalau si process_shp dijalanin, jd jalanin process_shp dlu, bru nnti outputnya csv ini
        # self.AOM.get_data(df_Pongo_tapanuliensis, start=START_DATE, end=END_DATE);
        # self.AOM.save_to_csv('Pongo_tapanuliensis_obs_inaturalist_weather_03.csv');

        # self.AOM.get_data(df_Pongo_abelii, start=START_DATE, end=END_DATE);
        # self.AOM.save_to_csv('Pongo_abelii_obs_inaturalist_weather.csv');

        # self.AOM.get_data(df_Pongo_pygmaeus, start=START_DATE, end=END_DATE);
        # self.AOM.save_to_csv('Pongo_pygmaeus_obs_inaturalist_weather.csv');
    
    def run_main(self):
        FUNCTION_UTILS.importLibs(state=True);
        PATH_FILE.init_file(state=True);
        self.init_class_other();

        self.process_json();
        self.process_xlsx();
        self.process_geopatial();
        # self.process_csv_pongos();
        # self.process_api_inaturalist(); 
        # self.process_api_openmeteo();

# // run this main class
RUN_MAIN = MAIN(state=True);