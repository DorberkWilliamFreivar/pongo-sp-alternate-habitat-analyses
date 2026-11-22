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
    def __init__(self, shape_path):
        self.shp_path = shape_path;

    def get_cords(self):
        pass;

    def get_data(self):
        pass

    def save_data(self):
        pass

    def data_to_csv(self):
        pass

class GEOTIFF:
    def __init__(self, raster_path):
        self.tiff_path = raster_path;

    def get_label(self):
        label = lc25_json["Agricultur"]["Oil Palm"];
        return int(label);

    def get_cords(self):
        with rasterio.open(self.tiff_path) as dataset:
            label = self.get_label();

            print("Membaca tiff...");
            BAND = dataset.read(1);

            TRANSFORM = dataset.transform;
            CRS = dataset.crs;

            print("Masking...");
            MASK = (BAND == label);

            print("Selesai masking...");
            for geom, val in rasfeat.shapes(BAND, mask=MASK, transform=TRANSFORM):
                if int(val) == label:
                    print(val);
                    geom = rasterio.warp.transform_geom(CRS, 'EPSG:4326', geom, precision=6);
                    print(geom);
                    # return geom['coordinates'];
            
            return 0

            # mask = dataset.dataset_mask();
            # # Extract feature shapes and values from the array.
            # for geom, val in rasterio.features.shapes(mask, transform=dataset.transform):
            #     # Transform shapes from the dataset's own coordinate
            #     # reference system to CRS84 (EPSG:4326).
            #     geom = rasterio.warp.transform_geom(dataset.crs, 'EPSG:4326', geom, precision=6);
            #     # Print GeoJSON shapes to stdout.
            #     print(geom);
            #     return geom['coordinates'];

    def save_to_csv(self):
        pass

# // API CLASS
class API_OPEN_METEO:
    def __init__(self, df):
        cache_session = requests_cache.CachedSession('.cache', expire_after=3600);
        retry_session = retry(cache_session, retries=5, backoff_factor=0.2);
        self.openmeteo = openmeteo_requests.Client(session=retry_session);

        self.url = "https://archive-api.open-meteo.com/v1/archive";
        self.OUTPUT_DIR = FUNCTION_UTILS.get_file('02_cuaca_iklim', folder=True);
        self.df = df;
        self.merged_df = None;

    def min_one_day(self, date):
        date = datetime.strptime(date, "%Y-%m-%d");
        prev_day = date - relativedelta(days=1);
        return prev_day.strftime("%Y-%m-%d");

    def get_params(self, lat, lon, start_date):
        return {
            "latitude": lat,
            "longitude": lon,
            "start_date": self.min_one_day(start_date),
            "end_date": start_date,
            "hourly": ["temperature_2m", "relative_humidity_2m", "precipitation", "rain", 
                       "wind_speed_10m", "weather_code", "soil_temperature_0_to_7cm", "soil_temperature_7_to_28cm", 
                       "soil_moisture_0_to_7cm", "soil_moisture_7_to_28cm", "pressure_msl", "apparent_temperature"],
        };

    def get_data(self):
        self.df['observed_on'] = pds.to_datetime(self.df['observed_on'], 
                                                 errors='coerce').dt.strftime('%Y-%m-%d');
        list_lat = self.df['latitude'].tolist();
        list_lon = self.df['longitude'].tolist();
        list_date = self.df['observed_on'].tolist();
        list_all_df = [];

        i=0;
        for lat, lon, date in zip(list_lat, list_lon, list_date):
            i+=1;
            params = self.get_params(lat, lon, date);
            responses = self.openmeteo.weather_api(self.url, params=params);

            val = len(list_date);
            # // debug
            print(f"[ON] Request ke-{i} untuk spesies {self.df['species'].tolist()[0]} dari total {val} obs");
            persen = (i * 100) / val;
            print(f"[ON] Proses untuk spesies ini baru: {persen:.2f}% atau {i}/{val}\n");

            response = responses[0];
            lt = f"{abs(response.Latitude())}°{'S' if response.Latitude() < 0 else 'N'}";
            lg = f"{abs(response.Longitude())}°{'W' if response.Longitude() < 0 else 'E'}";
            elev = response.Elevation();
            tmz = response.UtcOffsetSeconds();
            print('Date:', date, 'Kords:', lt, lg, "elev:", elev, "tmz:", tmz);

            hourly = response.Hourly();
            hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy();
            hourly_relative_humidity_2m = hourly.Variables(1).ValuesAsNumpy();
            hourly_precipitation = hourly.Variables(2).ValuesAsNumpy();
            hourly_rain = hourly.Variables(3).ValuesAsNumpy();
            hourly_wind_speed_10m = hourly.Variables(4).ValuesAsNumpy();
            hourly_weather_code = hourly.Variables(5).ValuesAsNumpy();
            hourly_soil_temperature_0_to_7cm = hourly.Variables(6).ValuesAsNumpy();
            hourly_soil_temperature_7_to_28cm = hourly.Variables(7).ValuesAsNumpy();
            hourly_soil_moisture_0_to_7cm = hourly.Variables(8).ValuesAsNumpy();
            hourly_soil_moisture_7_to_28cm = hourly.Variables(9).ValuesAsNumpy();
            hourly_pressure_msl = hourly.Variables(10).ValuesAsNumpy();
            hourly_apparent_temperature = hourly.Variables(11).ValuesAsNumpy();

            hourly_data = {
                "date": pds.date_range(
                    start = pds.to_datetime(hourly.Time(), unit = "s", utc = True),
                    end =  pds.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
                    freq = pds.Timedelta(seconds = hourly.Interval()),
                    inclusive = "left"
                )
            };

            hourly_data["temperature_2m"] = hourly_temperature_2m;
            hourly_data["relative_humidity_2m"] = hourly_relative_humidity_2m;
            hourly_data["precipitation"] = hourly_precipitation;
            hourly_data["rain"] = hourly_rain;
            hourly_data["wind_speed_10m"] = hourly_wind_speed_10m;
            hourly_data["soil_temperature_0_to_7cm"] = hourly_soil_temperature_0_to_7cm;
            hourly_data["soil_temperature_7_to_28cm"] = hourly_soil_temperature_7_to_28cm;
            hourly_data["soil_moisture_0_to_7cm"] = hourly_soil_moisture_0_to_7cm
            hourly_data["soil_moisture_7_to_28cm "] = hourly_soil_moisture_7_to_28cm ;
            hourly_data["pressure_msl"] = hourly_pressure_msl;
            hourly_data["apparent_temperature"] = hourly_apparent_temperature;
            hourly_data["weather_code"] = hourly_weather_code;
            hourly_dataframe = pds.DataFrame(data=hourly_data);
            hourly_dataframe.insert(0, "latitude", lat);
            hourly_dataframe.insert(1, "longitude", lon);
            hourly_dataframe.insert(2, "elevation", elev);
            hourly_dataframe["weather"] = hourly_dataframe["weather_code"].map(weather_dict);
            list_all_df.append(hourly_dataframe);

        # // debug
        print(f"[SUCCESS] Banyak data obs tuk spesies {self.df['species'].tolist()[0]}: {val}");
        print('Request harus dijeda 0.9 detik dulu...\n');
        time.sleep(0.9);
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

    def get_params(self, taxon, index):
        return {
            "taxon_name": taxon,
            "geo": True,
            "quality_grade": "research",
            "per_page": 1,
            "page": index
        };

    def get_data_perspesies(self, key, val):
        all_observations = [];
        cords_none = 0;
        for i in range(1, val+1):
            params = self.get_params(taxon=key, index=i);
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

    def get_data(self):
        for key, val in spesies_json.items():
            self.get_data_perspesies(key, val);
            time.sleep(0.9);

# // MAIN CLASS
class PATH_FILE:
    def init_file(state=None):
        if state:
            global PT_CSV, PA_CSV, PP_CSV, MN_CSV, MM_CSV;
            global HUTAN_LINDUNG_00_SHP, HUTAN_LINDUNG_01_SHP, HUTAN_LINDUNG_02_SHP;
            global PONGO_ABELII_SHP, PONGO_PYGMAEUS_SHP, MACACA_NIGRA_SHP, MACROCEPHALON_MALEO_SHP, MANOURIA_EMYS_SHP;
            global LANDCOVER2025_TIFF;
            global LANDCOVER2025_JSON, MAKANAN_JSON, SPESIES_CR_JSON, WEATHER_CODE_JSON;
            global HUTAN_LINDUNG_00_XLSX, HUTAN_LINDUNG_01_XLSX, HUTAN_LINDUNG_02_XLSX

            # // CSV and XLSX File
            HUTAN_LINDUNG_00_XLSX = FUNCTION_UTILS.get_file('hutan_lindung_00.xlsx');
            HUTAN_LINDUNG_01_XLSX = FUNCTION_UTILS.get_file('hutan_lindung_01.xlsx');
            HUTAN_LINDUNG_02_XLSX = FUNCTION_UTILS.get_file('hutan_lindung_02.xlsx');
            PT_CSV = FUNCTION_UTILS.get_file('Pongo_tapanuliensis.csv');
            PA_CSV = FUNCTION_UTILS.get_file('Pongo_abelii.csv');
            PP_CSV = FUNCTION_UTILS.get_file('Pongo_pygmaeus.csv');
            MN_CSV = FUNCTION_UTILS.get_file('Macaca_nigra.csv');
            MM_CSV = FUNCTION_UTILS.get_file('Macrocephalon_maleo.csv');
            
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
            MACACA_NIGRA_SHP = FUNCTION_UTILS.get_file('Macaca_nigra.shp');
            MACROCEPHALON_MALEO_SHP = FUNCTION_UTILS.get_file('Macrocephalon_maleo.shp');
            MANOURIA_EMYS_SHP =  FUNCTION_UTILS.get_file('Manouria_emys.shp');

            # // TIF File
            LANDCOVER2025_TIFF = FUNCTION_UTILS.get_file('LANDCOVER_2025_ADA_SAWIT.tif');

            # // JSON File
            LANDCOVER2025_JSON = FUNCTION_UTILS.get_file('label_landcover.json'); 
            MAKANAN_JSON = FUNCTION_UTILS.get_file('makanan.json'); 
            SPESIES_CR_JSON = FUNCTION_UTILS.get_file('spesies_cr.json'); 
            WEATHER_CODE_JSON = FUNCTION_UTILS.get_file('weather_code.json'); 
                
     
# // MAIN CLASS
class MAIN:
    def __init__(self, state=None):
        if state:
            self.run_main();

    def process_geopatial(self):
        self.process_geotiff();

    def process_geotiff(self):
        TIFF = GEOTIFF(raster_path=LANDCOVER2025_TIFF);
        cords = TIFF.get_cords();

    def process_shp(self):
        pass

    def process_csv_xlsx(self):
        global df_Pongo_tapanuliensis, df_Pongo_abelii, df_Pongo_pygmaeus, df_Macaca_nigra, df_Macrocephalon_maleo;

        df_Pongo_tapanuliensis = pds.read_csv(PT_CSV);
        df_Pongo_abelii = pds.read_csv(PA_CSV);
        df_Pongo_pygmaeus = pds.read_csv(PP_CSV);
        df_Macaca_nigra = pds.read_csv(MN_CSV);
        df_Macrocephalon_maleo = pds.read_csv(MM_CSV);

    def process_api_openmeteo(self):
        AOM = API_OPEN_METEO(df_Pongo_tapanuliensis);
        AOM.get_data();
        AOM.save_to_csv('Pongo_tapanuliensis_obs_inaturalist_weather.csv');

        AOM = API_OPEN_METEO(df_Pongo_abelii);
        AOM.get_data();
        AOM.save_to_csv('Pongo_abelii_obs_inaturalist_weather.csv');

        AOM = API_OPEN_METEO(df_Pongo_pygmaeus);
        AOM.get_data();
        AOM.save_to_csv('Pongo_pygmaeus_obs_inaturalist_weather.csv');

        AOM = API_OPEN_METEO(df_Macaca_nigra);
        AOM.get_data();
        AOM.save_to_csv('Macaca_nigra_obs_inaturalist_weather.csv');

        AOM = API_OPEN_METEO(df_Macrocephalon_maleo);
        AOM.get_data();
        AOM.save_to_csv('Macrocephalon_maleo_obs_inaturalist_weather.csv');

    def process_api_inaturalist(self):
        INATURALIST = API_INATURALIST();
        INATURALIST.get_data();

    def process_json(self):
        global lc25_json, makanan_json, spesies_json, weather_dict;

        lc25_json = None;
        with open(LANDCOVER2025_JSON, mode='r', encoding='utf-8') as lc25:
            lc25_json =  json.load(lc25);
        
        makanan_json = None;
        with open(MAKANAN_JSON, mode='r', encoding='utf-8') as mkn:
            makanan_json =  json.load(mkn);
    
        spesies_json = None;
        with open(SPESIES_CR_JSON, mode='r', encoding='utf-8') as scr:
            spesies_json =  json.load(scr);

        weather_json = None;
        with open(WEATHER_CODE_JSON, mode='r', encoding='utf-8') as wc:
            weather_json =  json.load(wc);
        weather_dict = {};
        for key, val in weather_json.items():
            weather_dict[int(key)] = val;

    def run_main(self):
        FUNCTION_UTILS.importLibs(state=True);
        PATH_FILE.init_file(state=True);

        self.process_json();
        # self.process_geopatial();
        self.process_csv_xlsx();
        self.process_api_openmeteo();
        # self.process_api_inaturalist();  # 50 %

# // run this main class
RUN_MAIN = MAIN(state=True);