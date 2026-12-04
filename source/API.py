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

# // API CLASS
class API_OPEN_METEO:
    def __init__(self, OUTPUT_DIR=False):
        cache_session = requests_cache.CachedSession('.cache', expire_after=3600);
        retry_session = retry(cache_session, retries=5, backoff_factor=0.2);
        self.openmeteo = openmeteo_requests.Client(session=retry_session);

        self.url = "https://archive-api.open-meteo.com/v1/archive";
        if OUTPUT_DIR == False:
            self.OUTPUT_DIR = FUNCTION_UTILS.get_file('02_cuaca_iklim', folder=True);
        else:
            self.OUTPUT_DIR = OUTPUT_DIR;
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

            weather_dict = {
              0: "Clear sky",
              1: "Mainly clear",
              2: "Partly cloudy",
              3: "Overcast",
              45: "Fog",
              48: "Depositing rime fog",
              51: "Light drizzle",
              53: "Moderate drizzle",
              55: "Dense drizzle",
              56: "Light freezing drizzle",
              57: "Dense freezing drizzle",
              61: "Slight rain",
              63: "Moderate rain",
              65: "Heavy rain",
              66: "Light freezing rain",
              67: "Heavy freezing rain",
              71: "Slight snowfall",
              73: "Moderate snowfall",
              75: "Heavy snowfall",
              77: "Snow grains",
              80: "Slight rain showers",
              81: "Moderate rain showers",
              82: "Violent rain showers",
              85: "Slight snow showers",
              86: "Heavy snow showers",
              95: "Thunderstorm",
              96: "Thunderstorm with slight hail",
              97: "Heavy thunderstorm",
              99: "Thunderstorm with heavy hail"
            };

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

