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
        # // streamlit
        global st, components, base64;
        import streamlit as st;
        import streamlit.components.v1 as components;
        import base64;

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

import streamlit as st;
importLibs(state=True);
from UTILS import FUNCTION_UTILS;
from process_ml.process_data import MAIN_PREPROCESS;

def to_data_uri(img_path):
  raw = Path(img_path).read_bytes();
  b64 = base64.b64encode(raw).decode("utf-8");
  ext = Path(img_path).suffix.lstrip(".").lower() or "png";
  mime = "jpeg" if ext == "jpg" else ext;
  return f"data:image/{mime};base64,{b64}";

class BERANDA:
    def __init__(self):
        self.hero_uri = None;
        self.logo_uri = None;
        self.blurz_uri = None;

    def load_img(self):
        self.hero_uri = to_data_uri(FUNCTION_UTILS.get_file("header_backgrounds.png"));
        self.logo_uri = to_data_uri(FUNCTION_UTILS.get_file("logos.png"));
        self.blurz_uri = to_data_uri(FUNCTION_UTILS.get_file("blurz.png"));
        self.pongo1_uri = to_data_uri(FUNCTION_UTILS.get_file("P1.jpg"));
        self.pongo2_uri = to_data_uri(FUNCTION_UTILS.get_file("P2.jpg"));
        self.pongo3_uri = to_data_uri(FUNCTION_UTILS.get_file("P3.jpg"));
        self.pongo4_uri = to_data_uri(FUNCTION_UTILS.get_file("P4.png"));

    def load_md(self):
        st.markdown(f"""
            <style>
            /* GLOBAL WEBSITE BACKGROUND */
            html,
            body,
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stMain"] {{
                background-color: #EDF0E7 !important;
                overflow-x: clip !important;
                scrollbar-width: thin !important;
                scrollbar-color: #FBF5DD #4A4A48 !important;
            }}

            .block-container {{
                padding-top: 0rem;
                padding-left: 0rem;
                padding-right: 0rem;
                max-width: 100%;
            }}

            header[data-testid="stHeader"] {{
                background: transparent !important;
                height: 0px !important;
                min-height: 0px !important;
            }}

            [data-testid="stToolbar"],
            [data-testid="stDecoration"],
            [data-testid="stStatusWidget"] {{
                display: none !important;
            }}
            
            .wr-hero {{
                position: relative;
                width: 100%;
                min-height: 100vh;
                background-image:
                linear-gradient(180deg, rgba(15, 23, 18, 0.25), rgba(15, 23, 18, 0.42)),
                url("{self.hero_uri}");
                background-size: cover;
                background-position: center;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                padding: 24px 40px 44px 40px;
                box-sizing: border-box;
                overflow: hidden;
            }}

            .wr-topbar,
            .wr-center,
            .wr-scroll-wrap {{
                position: relative;
                z-index: 5;
            }}

            .wr-bottom-blur {{
                position: absolute;
                left: 0;
                right: 0;
                bottom: -36px;
                width: 100%;
                max-height: 220px;
                object-fit: cover;
                pointer-events: none;
                z-index: 2;
            }}
            .wr-bottom-blur-bot {{
                position: absolute;
                left: 0;
                right: 0;
                bottom: -1px;
                width: 100%;
                max-height: 220px;
                object-fit: cover;
                pointer-events: none;
                z-index: 2;
            }}

            .wr-topbar {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 16px;
                padding-top: 12px;
                position: relative;
                z-index: 20;
            }}

            .wr-brand {{
                font-size: 1.15rem;
                font-weight: 700;
                color: #24312A;
                text-shadow: 0 2px 10px rgba(0, 0, 0, 0.45);
            }}

            .wr-nav {{
                position: fixed;
                top: 18px;
                left: 50%;
                transform: translateX(-50%);
                z-index: 50;
                display: flex;
                flex-wrap: wrap;
                justify-content: center;
                gap: 18px;
                background: rgba(255, 255, 255, 0.22);
                backdrop-filter: blur(10px);
                -webkit-backdrop-filter: blur(10px);
                padding: 10px 24px;
                border-radius: 999px;
                border: 1px solid rgba(255, 255, 255, 0.45);
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
            }}

            .wr-nav a {{
                text-decoration: none;
                color: #24312A;
                font-size: 0.9rem;
                font-weight: 600;
                text-shadow: 0 1px 6px rgba(0, 0, 0, 0.35);
            }}

            .wr-center {{
                text-align: center;
                color: #ffffff;
                text-shadow: 0 4px 20px rgba(0, 0, 0, 0.45);
                margin: auto 0;
            }}

            .wr-title {{
                font-size: clamp(3rem, 7vw, 5.5rem);
                font-weight: 800;
                letter-spacing: -0.02em;
                margin: 0;
                line-height: 1.05;
            }}

            .wr-subtitle {{
                font-size: clamp(0.95rem, 1.5vw, 1.15rem);
                margin-top: 10px;
                color: #f3f4f6;
            }}

            .wr-scroll-wrap {{
                text-align: center;
            }}

            .wr-scroll-btn {{
                display: inline-block;
                text-decoration: none;
                color: #ffffff;
                font-size: 0.88rem;
                background: rgba(255, 255, 255, 0.28);
                backdrop-filter: blur(8px);
                border: 1px solid rgba(255, 255, 255, 0.4);
                padding: 8px 20px;
                border-radius: 999px;
            }}

            .wr-below {{
                padding: 56px 6%;
            }}
            .wr-edge-blur {{
                position: absolute;
                left: 0;
                right: 0;
                bottom: 0;
                height: 222px;
                z-index: 2;
                pointer-events: none;
                background: linear-gradient(
                    to top,
                    #ffffff 0%,
                    rgba(255, 255, 255, 0.92) 38%,
                    rgba(255, 255, 255, 0.45) 70%,
                    rgba(255, 255, 255, 0.00) 100%
                );
            }}
            .wr-collage {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 16px;
                width: 100%;
                padding-right: 32px;
                box-sizing: border-box;
            }}

            .wr-collage-col {{
                display: flex;
                flex-direction: column;
                gap: 16px;
            }}

            .wr-collage img {{
                width: 100%;
                object-fit: cover;
                border-radius: 18px;
                display: block;
                box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08);
            }}

            /* Kolom kiri: atas tinggi, bawah sedang */
            .wr-img-tall-left {{
                height: 310px;
            }}
            .wr-img-short-left {{
                height: 230px;
            }}

            /* Kolom kanan: atas sedang, bawah tinggi */
            .wr-img-short-right {{
                height: 210px;
            }}
            .wr-img-tall-right {{
                height: 330px;
            }}
            </style>

            <div class="wr-hero">
            <div class="wr-topbar">
                <div class="wr-brand">WaldRaum</div>
                <nav class="wr-nav">
                <a href="#tahukah-kamu">Beranda</a>
                <a href="#pongo">Pongo sp</a>
                <a href="#prediksi">Input Prediksi</a>
                <a href="#tentang">Tentang Kami</a>
                </nav>
                <div style="width: 90px;"></div>
            </div>

            <div class="wr-center">
                <img src="{self.logo_uri}" alt="logos" style="width: 614px; height: auto;">
                <p class="wr-subtitle">Menjaga hutan dimulai dari mengenali spesiesnya</p>
                <div class="wr-scroll-wrap">
                    <a href="#tahukah-kamu" class="wr-scroll-btn" style="text-decoration: none;
                        background: rgba(255, 255, 255, 0.55);
                        backdrop-filter: blur(2px);
                        color: #1B211A;
                        padding: 12px 24px;
                        font-weight: bold;
                        display: inline-block;">Gulir kebawah</a>
                </div>
            </div>
            </div>
            <div id="tahukah-kamu" class="wr-below"></div>
            """,
            unsafe_allow_html=True);

        col_teks, col_foto = st.columns([1.3, 1], vertical_alignment="center");

    def load(self):
        self.load_img();
        self.load_md();     

class PONGO_SP:
    def __init__(self):
        self.maps = {};
        self.images = {};

    def load_img(self):
        self.images = {
            "P1": to_data_uri(FUNCTION_UTILS.get_file("P1.jpg")),
            "P2": to_data_uri(FUNCTION_UTILS.get_file("P2.jpg")),
            "P3": to_data_uri(FUNCTION_UTILS.get_file("P3.jpg")),
            "P4": to_data_uri(FUNCTION_UTILS.get_file("P4.png"))
        };

    def load_map(self):
        map_files = {
            "abelii": {
                "observasi": "Pongo_abelii.html",
                "prediksi": "Pongo Abelii_HistGradientBoostingClassifier_pred.html"
            },
            "tapanuliensis": {
                "observasi": "Pongo_tapanuliensis.html",
                "prediksi": "Pongo Tapanuliensis_SupportVectorMachine_pred.html"
            },
            "pygmaeus": {
                "observasi": "Pongo_pygmaeus.html",
                "prediksi": "Pongo Pygmaeus_SupportVectorMachine_pred.html"
            }
        };

        for spesies, files in map_files.items():
            self.maps[spesies] = {};
            for jenis, filename in files.items():
                path = FUNCTION_UTILS.get_file(filename);
                with open(path, "r", encoding="utf-8") as file:
                    self.maps[spesies][jenis] = file.read();

    def load_md(self):
        st.markdown("""
<style>
.wr-pongo-section {
    background: #F0F3EC;
    padding: 42px 6% 36px 6%;
    color: #24312A;
}

.wr-pongo-section h2,
.wr-pongo-section h3 {
    color: #466B43;
}

.wr-pongo-intro {
    display: grid;
    grid-template-columns: 1.1fr 1fr;
    gap: 32px;
    align-items: center;
    margin-bottom: 30px;
}

.wr-pongo-intro h2 {
    font-size: 2.3rem;
    margin-bottom: 12px;
}

.wr-pongo-intro p {
    font-size: 1.08rem;
    line-height: 1.75;
    color: #536052;
    text-align: justify;
}

.wr-pongo-collage {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
}

.wr-pongo-collage img {
    width: 100%;
    height: 155px;
    object-fit: cover;
    border-radius: 13px;
}

.wr-pongo-info {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-bottom: 14px;
}

.wr-pongo-card {
    background: #FFFFFF;
    border-radius: 17px;
    padding: 18px 20px;
}

.wr-pongo-card-title {
    font-size: 1.15rem;
    font-weight: 700;
    margin-bottom: 12px;
    color: #344C35;
}

.wr-pongo-percent {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    text-align: center;
}

.wr-pongo-percent div {
    flex: 1;
    background: #F0F3EC;
    padding: 10px 5px;
    border-radius: 9px;
}

.wr-pongo-percent strong {
    display: block;
    font-size: 1.75rem;
    color: #557C4C;
    line-height: 1.15;
}

.wr-pongo-percent span {
    font-size: 0.85rem;
    color: #687367;
    line-height: 1.35;
}

.wr-pongo-bar {
    height: 6px;
    display: flex;
    overflow: hidden;
    border-radius: 10px;
    margin-top: 13px;
}

.wr-pongo-stats {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 12px;
    margin-bottom: 24px;
}

.wr-pongo-stat {
    background: #E5EBDD;
    padding: 17px 20px;
    border-radius: 15px;
}

.wr-pongo-stat strong {
    display: block;
    font-size: 2.35rem;
    color: #344C35;
    margin-bottom: 6px;
    line-height: 1.1;
}

.wr-pongo-stat span {
    font-size: 0.92rem;
    color: #687367;
    line-height: 1.5;
}

.wr-pongo-species-wrap {
    padding: 0 6%;
}

.wr-pongo-species-title {
    font-size: 1.35rem;
    font-style: italic;
    font-weight: 700;
    color: #344C35;
    margin-bottom: 12px;
}

.wr-pongo-species-title span {
    font-size: 0.95rem;
    font-weight: 400;
    font-style: normal;
    color: #778274;
}

/* Style khusus peta saja */


.wr-pongo-map-label {
    display: inline-block;
    background: #FFFFFF;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 0.88rem;
    color: #40553D;
    font-weight: 600;
    margin-bottom: 8px;
}

.wr-pongo-map-frame iframe {
    border-radius: 12px !important;
    width: 100% !important;
}

@media (max-width: 700px) {
    .wr-pongo-intro,
    .wr-pongo-info,
    .wr-pongo-stats {
        grid-template-columns: 1fr;
    }

    .wr-pongo-percent {
        flex-wrap: wrap;
    }
}
</style>
""", unsafe_allow_html=True);

        st.markdown(f"""
<div id="pongo" class="wr-pongo-section">
<div class="wr-pongo-intro">
<div>
<h2>Tahukah Kamu?</h2>
<p>
Orangutan merupakan salah satu primata arboreal terbesar di dunia. Di Indonesia, terdapat tiga spesies orangutan, yaitu <i>Pongo abelii</i> di Sumatera Utara, <i>Pongo tapanuliensis</i> di Tapanuli, dan <i>Pongo pygmaeus</i> di Kalimantan. Ketiganya memiliki karakteristik serta persebaran habitat yang berbeda, bersifat semi-soliter, dan banyak menghabiskan waktu di atas pohon untuk makan sambil berpindah dari satu pohon ke pohon lainnya (nomadis). Ketersediaan pohon pakan sangat memengaruhi sebaran dan kepadatan populasinya, dengan buah matang sebagai pakan utama yang kaya air, seperti famili Moraceae dan <i>Ficus</i> spp., serta kulit kayu, daun muda, biji, umbut, saripati, serangga, hingga madu saat musim buah minim, sementara degradasi habitat dan alih fungsi lahan mendorong statusnya menjadi kritis (<i>critically endangered</i>)[cite: 15, 16, 17, 21, 22, 23].
</p>
</div>

<div class="wr-pongo-collage">
<img src="{self.images['P1']}" alt="Orangutan 1">
<img src="{self.images['P2']}" alt="Orangutan 2">
<img src="{self.images['P3']}" alt="Orangutan 3">
<img src="{self.images['P4']}" alt="Orangutan 4">
</div>
</div>

<div class="wr-pongo-info">
<div class="wr-pongo-card">
<div class="wr-pongo-card-title">Isi piring orangutan</div>
<div class="wr-pongo-percent">
<div><strong>60%</strong><span>Buah-buahan</span></div>
<div><strong>40%</strong><span>Bagian tumbuhan lainnya</span></div>
</div>
<div class="wr-pongo-bar">
<div style="width:60%;background:#557C4C"></div>
<div style="width:40%;background:#A8BD83"></div>
</div>
</div>

<div class="wr-pongo-card">
<div class="wr-pongo-card-title">Saat bukan musim buah</div>
<div class="wr-pongo-percent">
<div><strong>37%</strong><span>Kulit kayu</span></div>
<div><strong>25%</strong><span>Daun</span></div>
<div><strong>21%</strong><span>Buah</span></div>
<div><strong>10%</strong><span>Saripati</span></div>
<div><strong>7%</strong><span>Lainnya</span></div>
</div>
<div class="wr-pongo-bar">
<div style="width:37%;background:#A45B35"></div>
<div style="width:25%;background:#547C45"></div>
<div style="width:21%;background:#91AD6D"></div>
<div style="width:10%;background:#B7C98D"></div>
<div style="width:7%;background:#735C42"></div>
</div>
</div>
</div>

<div class="wr-pongo-stats">
<div class="wr-pongo-stat">
<strong>7.000-8.500</strong>
<span>Perkiraan kebutuhan kalori harian orangutan saat musim buah.</span>
</div>
<div class="wr-pongo-stat">
<strong>46%</strong>
<span>Proporsi aktivitas makan dalam perilaku harian orangutan.</span>
</div>
<div class="wr-pongo-stat">
<strong>80 jenis</strong>
<span>Informasi jenis pakan yang dapat dimanfaatkan orangutan.</span>
</div>
</div>

<h2>Sebaran tiap spesies</h2>
<p style="font-size:0.82rem;color:#687367;margin-bottom:10px;">
Perbandingan lokasi observasi orangutan dengan wilayah yang diidentifikasi berpotensi sebagai habitat alternatif.
</p>
</div>
""", unsafe_allow_html=True);

        species_list = [
            ("Pongo abelii", "abelii", "Orangutan Sumatera"),
            ("Pongo tapanuliensis", "tapanuliensis", "Orangutan Tapanuli"),
            ("Pongo pygmaeus", "pygmaeus", "Orangutan Kalimantan")
        ];

        for nama, key, keterangan in species_list:
            st.markdown(f"""
<div class="wr-pongo-species-wrap">
<div class="wr-pongo-species-title">
{nama}
<span style="font-size:0.75rem;font-weight:400;font-style:normal;color:#778274;">
&nbsp; {keterangan}
</span>
</div>
</div>
""", unsafe_allow_html=True);

            # Padding kiri-kanan (0.04) + jarak tengah antar peta (gap="large")
            _, col_observasi, col_prediksi, _ = st.columns([0.04, 1, 1, 0.04], gap="large");

            with col_observasi:
                st.markdown('<div class="wr-pongo-map-frame"><div class="wr-pongo-map-label">Peta 1 · Sebaran observasi</div>', unsafe_allow_html=True);
                components.html(
                    self.maps[key]["observasi"],
                    height=350,
                    scrolling=False
                );
                st.markdown('</div>', unsafe_allow_html=True);

            with col_prediksi:
                st.markdown('<div class="wr-pongo-map-frame"><div class="wr-pongo-map-label">Peta 2 · Prediksi habitat</div>', unsafe_allow_html=True);
                components.html(
                    self.maps[key]["prediksi"],
                    height=350,
                    scrolling=False
                );
                st.markdown('</div>', unsafe_allow_html=True);

            st.markdown('<div style="height:28px;"></div>', unsafe_allow_html=True);

    def load(self):
        self.load_img();
        self.load_map();
        self.load_md();

class INPUT_PREDIKSI:
    def __init__(self):
        self.map_indo = None;

    def load_map(self):
        self.map_indo = FUNCTION_UTILS.get_file('map_indo.html');

    def load_font(self):
        st.markdown("""
            <link rel="preconnect" href="https://fonts.googleapis.com">
            <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
            <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Source+Sans+3:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap" rel="stylesheet">
            <style>
            .wr-ip-scope,
            .wr-ip-scope *:not(.wr-ip-serif):not(.wr-ip-pct):not(.wr-ip-status):not(.wr-ip-wval) {
                font-family: 'Source Sans 3', sans-serif !important;
            }
            .wr-ip-serif,
            .wr-ip-title,
            .wr-ip-sub,
            .wr-ip-pct,
            .wr-ip-status,
            .wr-ip-wval {
                font-family: 'Newsreader', Georgia, serif !important;
            }
            </style>
        """, unsafe_allow_html=True);

    def load_img(self):
        pass;

    def load_md(self, col_kiri, col_kanan):
        if "pred_coords" not in st.session_state:
            st.session_state.pred_coords = [];
        if "pred_result" not in st.session_state:
            st.session_state.pred_result = None;
        if "last_input_info" not in st.session_state:
            st.session_state.last_input_info = None;

        st.markdown("""
            <style>
            /* BG section: hijau keputihan */
            [data-testid="stVerticalBlock"]:has(.wr-ip-section-marker) {
                background-color: #EEF1E9 !important;
                border-radius: 24px;
                padding: 12px 20px 32px 20px !important;
            }

            .wr-ip-header {
                padding: 48px 0 18px 0;
                display: flex;
                justify-content: space-between;
                align-items: flex-end;
                gap: 28px;
                flex-wrap: wrap;
                box-sizing: border-box;
            }
            .wr-ip-title {
                font-size: clamp(2.4rem, 4.5vw, 3.6rem);
                font-weight: 400;
                color: #3D6650 !important;
                margin: 0;
                line-height: 1.05;
                letter-spacing: -0.02em;
            }
            .wr-ip-desc {
                max-width: 440px;
                font-size: 0.98rem;
                line-height: 1.6;
                color: #24312A !important;
                opacity: 0.85;
                margin: 0;
            }

            /* BOX Form: putih kehijauan */
            div[data-testid="stForm"] {
                background: #FFFFFF !important;
                border-radius: 18px !important;
                padding: 24px 28px !important;
                border: 1px solid rgba(61, 102, 80, 0.25) !important;
                box-shadow: 0 6px 22px rgba(30, 47, 37, 0.06) !important;
                box-sizing: border-box !important;
            }
            div[data-testid="stForm"] label,
            div[data-testid="stForm"] p:not([data-testid="stFormSubmitButton"] p) {
                color: #24312A !important;
            }

            /* Tombol submit: hijau #3D6650, teks putih */
            div[data-testid="stForm"] [data-testid="stFormSubmitButton"] button {
                background-color: #3D6650 !important;
                color: #FFFFFF !important;
                border-radius: 999px !important;
                padding: 0.5rem 1.75rem !important;
                border: none !important;
                font-weight: 600 !important;
                font-size: 0.92rem !important;
                margin-top: 8px;
                cursor: pointer;
            }
            div[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover {
                background-color: #1E2F25 !important;
            }
            div[data-testid="stForm"] [data-testid="stFormSubmitButton"] button *,
            div[data-testid="stForm"] [data-testid="stFormSubmitButton"] span,
            div[data-testid="stForm"] [data-testid="stFormSubmitButton"] p {
                color: #FFFFFF !important;
            }

            /* BOX dashed (sebelum input): putih kehijauan */
            .wr-ip-dashed {
                background: #FFFFFF;
                border-radius: 18px;
                padding-top: 26px;
                padding-bottom: 26px;
                padding-left: 28px;
                padding-right: 28px;
                border: 1.5px dashed rgba(61, 102, 80, 0.45);
                min-height: 145px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                gap: 6px;
                box-sizing: border-box;
            }

            /* BOX hasil & cuaca (sesudah input): putih kehijauan */
            .wr-ip-card-left {
                background: #FFFFFF;
                border-radius: 18px;
                padding: 26px 28px;
                border: 1.5px solid #3D6650;
                box-shadow: 0 6px 22px rgba(30, 47, 37, 0.06);
                box-sizing: border-box;
            }
            .wr-ip-card-right {
                background: #FFFFFF;
                border-radius: 18px;
                padding: 26px 28px;
                border: 1px solid rgba(61, 102, 80, 0.25);
                box-shadow: 0 6px 22px rgba(30, 47, 37, 0.06);
                box-sizing: border-box;
            }
            .wr-ip-sub {
                font-size: 1.5rem;
                color: #24312A !important;
                margin: 0 0 4px 0;
                font-weight: 400;
            }
            .wr-ip-muted {
                font-size: 0.94rem;
                color: #24312A !important;
                opacity: 0.78;
                line-height: 1.55;
                margin: 0;
            }
            .wr-ip-pct {
                font-size: 3.4rem;
                line-height: 1.05;
                color: #3D6650 !important;
                margin: 8px 0 6px 0;
            }
            .wr-ip-status {
                font-size: 1.3rem;
                color: #8C4F28 !important;
                margin-bottom: 18px;
            }
            .wr-ip-row {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 10px 0;
                border-top: 1px solid rgba(36, 49, 42, 0.12);
                font-size: 0.9rem;
            }
            .wr-ip-row-lbl {
                color: #24312A;
                opacity: 0.75;
            }
            .wr-ip-row-val {
                font-weight: 600;
                color: #24312A;
                text-align: right;
            }
            .wr-ip-w-top {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 16px;
                gap: 12px;
            }
            .wr-ip-w-grid {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                border: 1px solid rgba(36, 49, 42, 0.14);
                border-radius: 12px;
                overflow: hidden;
                margin-bottom: 16px;
                background: #FBFCF9;
            }
            .wr-ip-w-cell {
                padding: 14px 16px;
                border-right: 1px solid rgba(36, 49, 42, 0.14);
                border-bottom: 1px solid rgba(36, 49, 42, 0.14);
            }
            .wr-ip-w-cell:nth-child(3n) {
                border-right: none;
            }
            .wr-ip-w-cell:nth-child(n+7) {
                border-bottom: none;
            }
            .wr-ip-w-lbl {
                font-size: 0.78rem;
                color: #24312A;
                opacity: 0.72;
                margin-bottom: 4px;
            }
            .wr-ip-wval {
                font-size: 1.55rem;
                color: #24312A !important;
                line-height: 1.15;
            }
            [data-testid="stIFrame"] {
                border-radius: 18px !important;
                overflow: hidden !important;
            }

            [data-testid="stIFrame"] iframe {
                border-radius: 18px !important;
            }
            </style>
        """, unsafe_allow_html=True);

        has_result = st.session_state.pred_result is not None;
        btn_label = "Prediksi ulang" if has_result else "Prediksi";

        with col_kiri:
            with st.form("form_koordinat"):
                pngo = st.selectbox(
                    "Pilih spesies pongonya:",
                    ["Pongo Abelii", "Pongo Tapanuliensis", "Pongo Pygmaeus"]
                );
                spesies = pngo;
                model = st.selectbox(
                    "Pilih modelnya:",
                    ["KNeighborsClassifier", "RandomForestClassifier", "SupportVectorMachine", "LogisticRegression", "HistGradientBoostingClassifier"]
                );
                model_pilih = model;
                raw_coord = st.text_input(
                    "Masukkan kordinat dalam latitude dan longitude:",
                    placeholder="lat, long"
                );
                submit = st.form_submit_button(btn_label);

                if not has_result:
                    st.markdown("""
                        <div style="margin-top: 18px; padding-top: 14px; border-top: 1px solid rgba(36, 49, 42, 0.12);">
                            <div style="font-size: 0.86rem; font-weight: 700; color: #24312A; margin-bottom: 8px;">
                                Belum punya koordinat? Coba salah satu
                            </div>
                            <div class="wr-ip-row" style="border-top:none; padding: 5px 0;">
                                <span style="color:#24312A;">Ketambe, Aceh</span>
                                <span style="color:#8C4F28; font-weight:600; font-variant-numeric: tabular-nums;">3.68, 97.65</span>
                            </div>
                            <div class="wr-ip-row" style="padding: 5px 0;">
                                <span style="color:#24312A;">Batang Toru, Sumut</span>
                                <span style="color:#8C4F28; font-weight:600; font-variant-numeric: tabular-nums;">1.55, 99.10</span>
                            </div>
                            <div class="wr-ip-row" style="padding: 5px 0;">
                                <span style="color:#24312A;">Sebangau, Kalteng</span>
                                <span style="color:#8C4F28; font-weight:600; font-variant-numeric: tabular-nums;">-2.30, 113.90</span>
                            </div>
                        </div>
                    """, unsafe_allow_html=True);
                else:
                    info = st.session_state.last_input_info;
                    hl_label = info["hl"] if info.get("hl") else "Wilayah terkoordinat";
                    st.markdown(f"""
                        <div style="margin-top: 18px; padding-top: 14px; border-top: 1px solid rgba(36, 49, 42, 0.12);">
                            <div style="font-size: 0.86rem; font-weight: 700; color: #24312A; margin-bottom: 6px;">
                                Koordinat diproses
                            </div>
                            <div style="display:flex; justify-content:space-between; gap: 12px; font-size:0.86rem; color:#24312A;">
                                <span>{info['lat']:.6f}, {info['lng']:.6f}</span>
                                <span style="text-align:right; color:#8C4F28; font-weight:600;">{hl_label}</span>
                            </div>
                            <div style="font-size: 2.67rem; font-weight: 700; color: #24312A; margin-bottom: 6px;">
                                Elevasi: {info['elevasi']}
                            </div>
                        </div>
                    """, unsafe_allow_html=True);

            if submit and raw_coord.strip():
                try:
                    lat_s, lng_s = [x.strip() for x in raw_coord.split(",")];
                    lat, lng = float(lat_s), float(lng_s);

                    with open(kind_os.path.join(FUNCTION_UTILS.get_file('input', folder=True), "input.json"), "w", encoding="utf-8") as file:
                        json.dump([lat, lng, spesies, model_pilih], file, indent=4);
                    st.session_state.pred_coords = [{"lat": lat, "lng": lng}];

                    PROCESS_BACKEND = MAIN_PREPROCESS();
                    PROCESS_BACKEND.laufen();

                    with open(FUNCTION_UTILS.get_file('output.json'), "r", encoding="utf-8") as file:
                        dict_prednya = json.load(file);

                    probanum = dict_prednya['proba'][0];
                    hl = dict_prednya.get('hl');
                    temperature = dict_prednya['temperature'];
                    surface_pressure = dict_prednya['surface_pressure'];
                    precipitation = dict_prednya['precipitation'];
                    humidity = dict_prednya['humidity'];
                    soil_moisture = dict_prednya['soil_moisture'];
                    wind_speed = dict_prednya['wind_speed'];
                    elevasi = dict_prednya['elevation'];
                    apparent_temperature_mean_mean = dict_prednya['apparent_temperature_mean_mean'];
                    shortwave_radiation_sum_mean = dict_prednya['shortwave_radiation_sum_mean'];
                    et0_fao_evapotranspiration_mean = dict_prednya['et0_fao_evapotranspiration_mean'];

                    probaper = f"{probanum * 100:.2f}%";
                    pred = str(dict_prednya['pred'][0]);

                    if pred == '0':
                        text = "Tempat tersebut tidak berpotensi...";
                        sub_ket = f"Peluang di bawah ambang 80%, jadi lokasi ini kurang cocok sebagai habitat <i>{spesies}</i>.";
                    else:
                        text = "Tempat tersebut berpotensi...";
                        sub_ket = f"Peluang di atas ambang 80%, jadi lokasi ini cocok sebagai habitat <i>{spesies}</i>.";

                    st.session_state.pred_result = {
                        "pred": pred,
                        "probanum": probanum,
                        "probaper": probaper,
                        "hl": hl,
                        "temperature": temperature,
                        "surface_pressure": surface_pressure,
                        "precipitation": precipitation,
                        "humidity": humidity,
                        "soil_moisture": soil_moisture,
                        "wind_speed": wind_speed,
                        "text": text,
                        "sub_ket": sub_ket,
                        "spesies": spesies,
                        "waktu": datetime.now().strftime("%d %b %Y, %H.%M WIB"),
                        "apparent_temperature_mean_mean": apparent_temperature_mean_mean,
                        "shortwave_radiation_sum_mean": shortwave_radiation_sum_mean,
                        "et0_fao_evapotranspiration_mean": et0_fao_evapotranspiration_mean
                    };
                    st.session_state.last_input_info = {
                        "lat": lat,
                        "lng": lng,
                        "hl": hl,
                        "elevasi": elevasi,
                    };
                    st.rerun();

                except ValueError:
                    st.error("Format harus: latitude, longitude (contoh: 1.888899, 123.291112)");

        with col_kanan:
            with open(self.map_indo, "r", encoding="utf-8") as f:
                map_html = f.read();

            pts_json = json.dumps(st.session_state.pred_coords);
            inject_script = f"""
            <style>
            .wr-map-pill {{
                position: fixed;
                bottom: 20px;
                left: 50%;
                transform: translateX(-50%);
                z-index: 9999;
                background: #FFFFFF;
                color: #24312A;
                font-family: 'Source Sans 3', sans-serif;
                font-size: 13px;
                font-weight: 600;
                padding: 10px 22px;
                border-radius: 999px;
                box-shadow: 0 6px 20px rgba(30, 47, 37, 0.14);
                border: 1px solid rgba(61, 102, 80, 0.25);
                pointer-events: none;
            }}
            .wr-coord-badge {{
                background: #FFFFFF;
                padding: 4px 6px 4px 10px;
                border-radius: 8px;
                box-shadow: 0 4px 14px rgba(30, 47, 37, 0.18);
                font-family: 'Source Sans 3', sans-serif;
                font-size: 12px;
                font-weight: 600;
                color: #24312A;
                display: inline-flex;
                align-items: center;
                gap: 8px;
                white-space: nowrap;
                border: 1px solid rgba(61, 102, 80, 0.25);
            }}
            .wr-copy-btn {{
                background: #8C4F28;
                color: #FFFFFF;
                border: none;
                border-radius: 5px;
                padding: 3px 8px;
                font-size: 11px;
                font-weight: 600;
                cursor: pointer;
            }}
            </style>
            <script>
            (function() {{
                const pts = {pts_json};
                function drawPts() {{
                    const mapKey = Object.keys(window).find(k => k.startsWith("map_") && window[k] && typeof window[k].addLayer === "function");
                    if (!mapKey) {{
                        setTimeout(drawPts, 100);
                        return;
                    }}
                    const fMap = window[mapKey];
                    if (window.__wrPredLayer) {{
                        fMap.removeLayer(window.__wrPredLayer);
                    }}
                    window.__wrPredLayer = L.layerGroup().addTo(fMap);

                    if (pts.length === 0) {{
                        const pill = document.createElement("div");
                        pill.className = "wr-map-pill";
                        pill.innerText = "Klik peta untuk mengisi koordinat otomatis";
                        document.body.appendChild(pill);
                    }} else {{
                        pts.forEach(p => {{
                            L.circleMarker([p.lat, p.lng], {{
                                radius: 7,
                                color: "#FFFFFF",
                                weight: 2,
                                fillColor: "#8C4F28",
                                fillOpacity: 1
                            }}).addTo(window.__wrPredLayer);

                            const coordStr = p.lat.toFixed(6) + ", " + p.lng.toFixed(6);
                            const labelIcon = L.divIcon({{
                                className: "",
                                html: `<div class="wr-coord-badge"><span>${{coordStr}}</span><button class="wr-copy-btn" onclick="navigator.clipboard.writeText('${{coordStr}}'); this.innerText='Tersalin';">Salin</button></div>`,
                                iconAnchor: [-14, 14]
                            }});
                            L.marker([p.lat, p.lng], {{ icon: labelIcon }}).addTo(window.__wrPredLayer);
                            fMap.setView([p.lat, p.lng], 8);
                        }});
                    }}

                    fMap.on('click', function(e) {{
                        const cText = e.latlng.lat.toFixed(6) + ", " + e.latlng.lng.toFixed(6);
                        if (navigator.clipboard) {{
                            navigator.clipboard.writeText(cText);
                        }}
                        L.popup()
                            .setLatLng(e.latlng)
                            .setContent("<b>Koordinat disalin:</b><br>" + cText + "<br><small>Tempel (Ctrl+V) ke kolom input</small>")
                            .openOn(fMap);
                    }});
                }}
                drawPts();
            }})();
            </script>
            """;
            if "</body>" in map_html:
                map_html = map_html.replace("</body>", inject_script + "\n</body>");
            else:
                map_html += inject_script;
            components.html(map_html, height=510, scrolling=False);

    def load_hasil(self, res_kiri, res_kanan):
        has_result = st.session_state.pred_result is not None;

        if not has_result:
            with res_kiri:
                st.markdown("""
                    <div class="wr-ip-dashed wr-ip-scope">
                        <h3 class="wr-ip-sub">Hasil prediksi</h3>
                        <p class="wr-ip-muted">Peluang lokasi menjadi habitat akan tampil di sini. Di atas 80% berarti berpotensi.</p>
                    </div>
                """, unsafe_allow_html=True);

            with res_kanan:
                st.markdown("""
                    <div class="wr-ip-dashed wr-ip-scope">
                        <h3 class="wr-ip-sub">Cuaca & iklim lokasi</h3>
                        <p class="wr-ip-muted">Suhu, tekanan udara, kelembapan, curah hujan, kelembapan tanah, dan kecepatan angin di titik yang kamu pilih.</p>
                    </div>
                """, unsafe_allow_html=True);
        else:
            res = st.session_state.pred_result;
            hl_display = res["hl"] if res["hl"] else "Bukan kawasan konservasi";

            with res_kiri:
                st.markdown(f"""
                    <div class="wr-ip-card-left wr-ip-scope">
                        <div style="font-size: 0.82rem; color: #24312A; opacity: 0.72;">Hasil prediksi</div>
                        <div class="wr-ip-pct">{res['probaper']}</div>
                        <div class="wr-ip-status">{res['text']}</div>
                        <div class="wr-ip-row">
                            <span class="wr-ip-row-lbl">Spesies</span>
                            <span class="wr-ip-row-val" style="font-style: italic;">{res['spesies']}</span>
                        </div>
                        <div class="wr-ip-row">
                            <span class="wr-ip-row-lbl">Kelas (Prediksi)</span>
                            <span class="wr-ip-row-val">{res['pred']}</span>
                        </div>
                        <div class="wr-ip-row">
                            <span class="wr-ip-row-lbl">Ambang</span>
                            <span class="wr-ip-row-val">80%</span>
                        </div>
                        <div class="wr-ip-row">
                            <span class="wr-ip-row-lbl">Hutan Lindung / Konservasi</span>
                            <span class="wr-ip-row-val" style="color: #3D6650;">{hl_display}</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True);

            with res_kanan:
                st.markdown(f"""
                    <div class="wr-ip-card-right wr-ip-scope">
                        <div class="wr-ip-w-top">
                            <span style="font-weight: 700; font-size: 0.98rem; color: #24312A;">Rata-rata iklim dalam setahun di koordinat ini</span>
                            <span style="font-size: 0.82rem; color: #24312A; opacity: 0.7;">{res['waktu']}</span>
                        </div>
                        <div class="wr-ip-w-grid">
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Suhu</div>
                                <div class="wr-ip-wval">{res['temperature']:.2f}°C</div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Tekanan udara</div>
                                <div class="wr-ip-wval">{res['surface_pressure']:.2f} <span style="font-size:0.88rem; font-family:'Source Sans 3',sans-serif; color:#24312A; opacity:0.65;">hPa</span></div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Kelembapan</div>
                                <div class="wr-ip-wval">{res['humidity']:.2f}%</div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Curah hujan</div>
                                <div class="wr-ip-wval">{res['precipitation']:.2f} <span style="font-size:0.88rem; font-family:'Source Sans 3',sans-serif; color:#24312A; opacity:0.65;">mm</span></div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Kecepatan angin</div>
                                <div class="wr-ip-wval">{res['wind_speed']:.2f} <span style="font-size:0.88rem; font-family:'Source Sans 3',sans-serif; color:#24312A; opacity:0.65;">km/j</span></div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Kelembapan tanah</div>
                                <div class="wr-ip-wval">{res['soil_moisture']:.2f}</div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Suhu terasa</div>
                                <div class="wr-ip-wval">{res['apparent_temperature_mean_mean']:.2f}°C</div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Radiasi matahari</div>
                                <div class="wr-ip-wval">{res['shortwave_radiation_sum_mean']:.2f} <span style="font-size:0.88rem; font-family:'Source Sans 3',sans-serif; color:#24312A; opacity:0.65;">MJ/m²</span></div>
                            </div>
                            <div class="wr-ip-w-cell">
                                <div class="wr-ip-w-lbl">Tingkat penguapan</div>
                                <div class="wr-ip-wval">{res['et0_fao_evapotranspiration_mean']:.2f} <span style="font-size:0.88rem; font-family:'Source Sans 3',sans-serif; color:#24312A; opacity:0.65;">mm</span></div>
                            </div>
                        </div>
                        <div style="font-size: 0.88rem; color: #24312A; opacity: 0.82;">
                            {res['sub_ket']}
                        </div>
                    </div>
                """, unsafe_allow_html=True);

    def load(self):
        self.load_img();
        self.load_map();
        self.load_font();

        _, col_judul, _ = st.columns([0.08, 2.55, 0.08]);
        with col_judul:
            st.markdown("""
                <div id="prediksi" class="wr-ip-header wr-ip-scope">
                    <h2 class="wr-ip-title">Uji sebuah titik</h2>
                    <p class="wr-ip-desc">Pilih spesies, lalu masukkan koordinat atau klik langsung di peta. Hasil prediksi tampil bersama cuaca lokasinya.</p>
                </div>
            """, unsafe_allow_html=True);

        _, col_kiri, col_kanan, _ = st.columns([0.08, 1, 1.55, 0.08], gap="large");
        self.load_md(col_kiri, col_kanan);

        st.markdown('<div id="hasil" style="height: 22px;"></div>', unsafe_allow_html=True);
        _, res_kiri, res_kanan, _ = st.columns([0.08, 1, 1.55, 0.08], gap="large");
        self.load_hasil(res_kiri, res_kanan);

class TENTANG_KAMI:
    def __init__(self):
        self.bg_uri = None;

    def load_img(self):
        self.bg_uri = to_data_uri(FUNCTION_UTILS.get_file("header_backgrounds.png"));

    def load_md(self):
        st.markdown(f"""
<style>
.stApp {{
    overflow-x: clip;
}}

.wr-tk-wrap {{
    background: #F4F5F0;
    color: #24312A;
    padding: 64px 7% 0 7%;
    box-sizing: border-box;
    font-family: 'Source Sans 3', sans-serif;
}}

.wr-tk-top {{
    display: grid;
    grid-template-columns: 1.15fr 1fr;
    gap: 40px;
    align-items: start;
    padding-bottom: 36px;
    border-bottom: 1px solid rgba(36, 49, 42, 0.14);
}}

.wr-tk-heading {{
    font-family: 'Newsreader', Georgia, serif;
    font-size: clamp(2.6rem, 4.5vw, 3.8rem);
    font-weight: 400;
    color: #24312A;
    margin: 0;
    line-height: 1.08;
    letter-spacing: -0.02em;
}}

.wr-tk-lead {{
    font-size: 0.98rem;
    line-height: 1.65;
    color: #4D5A4E;
    margin: 0;
}}

.wr-tk-pillars {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 32px;
    padding: 28px 0 56px 0;
}}

.wr-tk-pillar-title {{
    font-size: 0.92rem;
    font-weight: 700;
    color: #24312A;
    margin-bottom: 8px;
}}

.wr-tk-pillar-desc {{
    font-size: 0.86rem;
    line-height: 1.55;
    color: #687367;
    margin: 0;
}}

/* Banner CTA full-bleed mentok kiri-kanan */
.wr-tk-cta {{
    width: 100vw;
    position: relative;
    left: 50%;
    transform: translateX(-50%);
    min-height: 290px;
    padding: 68px 7%;
    background-image:
        linear-gradient(180deg, rgba(20, 33, 24, 0.56), rgba(20, 33, 24, 0.72)),
        url("{self.bg_uri}");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    text-align: center;
    color: #FFFFFF;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}}

.wr-tk-cta-title {{
    font-family: 'Newsreader', Georgia, serif;
    font-size: clamp(2.1rem, 3.8vw, 3.1rem);
    font-weight: 400;
    margin: 0 0 10px 0;
    line-height: 1.15;
    color: #FFFFFF;
    text-shadow: 0 2px 14px rgba(0, 0, 0, 0.35);
}}

.wr-tk-cta-sub {{
    font-size: 0.92rem;
    color: rgba(255, 255, 255, 0.88);
    margin: 0 0 22px 0;
}}

.wr-tk-cta-btn {{
    display: inline-block;
    text-decoration: none;
    background: #2C432E;
    color: #FFFFFF !important;
    padding: 9px 22px;
    border-radius: 6px;
    font-size: 0.86rem;
    font-weight: 600;
    border: 1px solid rgba(255, 255, 255, 0.22);
}}

/* Footer full-bleed mentok kiri-kanan */
.block-container {{
    padding-bottom: 0rem !important;
}}

.wr-tk-footer {{
    width: 100vw;
    position: relative;
    left: 50%;
    transform: translateX(-50%);
    background: #233828;
    color: rgba(255, 255, 255, 0.82);
    padding: 52px 7% 28px 7%;
    box-sizing: border-box;
}}

.wr-tk-footer-grid {{
    display: grid;
    grid-template-columns: 1.4fr 1fr 1fr 1fr;
    gap: 32px;
    padding-bottom: 42px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.12);
}}

.wr-tk-brand {{
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.45rem;
    font-weight: 500;
    color: #FFFFFF;
    margin-bottom: 8px;
}}

.wr-tk-brand-desc {{
    font-size: 0.82rem;
    line-height: 1.55;
    color: rgba(255, 255, 255, 0.68);
    margin-bottom: 18px;
    max-width: 300px;
}}

.wr-tk-herbarium {{
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 8px;
    padding: 12px 14px;
    max-width: 310px;
    font-size: 0.78rem;
}}

.wr-tk-herbarium-title {{
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 8px;
}}

.wr-tk-herbarium-row {{
    display: flex;
    justify-content: space-between;
    padding: 5px 0;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    color: rgba(255, 255, 255, 0.72);
}}

.wr-tk-herbarium-row strong {{
    font-weight: 500;
    color: rgba(255, 255, 255, 0.9);
}}

.wr-tk-col-title {{
    font-size: 0.8rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 12px;
}}

.wr-tk-links {{
    list-style: none;
    padding: 0;
    margin: 0;
}}

.wr-tk-links li {{
    margin-bottom: 8px;
    font-size: 0.8rem;
}}

.wr-tk-links a {{
    text-decoration: none;
    color: rgba(255, 255, 255, 0.68);
}}

.wr-tk-links a:hover {{
    color: #FFFFFF;
}}

.wr-tk-bottom {{
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    padding-top: 18px;
    font-size: 0.74rem;
    color: rgba(255, 255, 255, 0.55);
}}

@media (max-width: 900px) {{
    .wr-tk-top,
    .wr-tk-pillars,
    .wr-tk-footer-grid {{
        grid-template-columns: 1fr;
    }}
}}
</style>

<div id="tentang" class="wr-tk-wrap">
<div class="wr-tk-top">
<h2 class="wr-tk-heading">Tentang Kami</h2>
<p class="wr-tk-lead">
WaldRaum adalah proyek pemetaan habitat orangutan. Kami menggabungkan data sebaran Pongo sp., data cuaca, dan model pembelajaran mesin untuk melihat wilayah mana yang masih layak menjadi rumah mereka.
</p>
</div>

<div class="wr-tk-pillars">
<div>
<div class="wr-tk-pillar-title">Apa yang kami lakukan</div>
<p class="wr-tk-pillar-desc">
Memetakan sebaran tiga spesies orangutan dan memprediksi lokasi yang berpotensi menjadi habitatnya.
</p>
</div>
<div>
<div class="wr-tk-pillar-title">Dari mana datanya</div>
<p class="wr-tk-pillar-desc">
Jurnal ilmiah, data sebaran spesies, dan data cuaca berdasarkan koordinat.
</p>
</div>
<div>
<div class="wr-tk-pillar-title">Untuk siapa</div>
<p class="wr-tk-pillar-desc">
Pelajar, peneliti, pegiat konservasi, dan siapa pun yang peduli pada hutan Indonesia.
</p>
</div>
</div>

<div class="wr-tk-cta">
<h3 class="wr-tk-cta-title">Kenali spesiesnya, jaga hutannya</h3>
<p class="wr-tk-cta-sub">Hubungi kami di waldraum@email.com</p>
<a href="mailto:waldraum@email.com" class="wr-tk-cta-btn">Kirim email</a>
</div>

<footer class="wr-tk-footer">
<div class="wr-tk-footer-grid">
<div>
<div class="wr-tk-brand">WaldRaum</div>
<div class="wr-tk-brand-desc">
Peta dan prediksi potensi habitat orangutan (Pongo sp.) di Sumatera dan Kalimantan.
</div>
<div class="wr-tk-herbarium">
<div class="wr-tk-herbarium-title">Herbarium WaldRaum</div>
<div class="wr-tk-herbarium-row"><span>Koleksi</span><strong>Pongo sp.</strong></div>
<div class="wr-tk-herbarium-row"><span>Wilayah</span><strong>Sumatera, Kalimantan</strong></div>
<div class="wr-tk-herbarium-row"><span>Tahun</span><strong>2026</strong></div>
</div>
</div>

<div>
<div class="wr-tk-col-title">Navigasi</div>
<ul class="wr-tk-links">
<li><a href="#tahukah-kamu">Beranda</a></li>
<li><a href="#pongo">Pongo sp</a></li>
<li><a href="#prediksi">Input Prediksi</a></li>
<li><a href="#hasil">Hasil</a></li>
<li><a href="#tentang">Tentang Kami</a></li>
</ul>
</div>

<div>
<div class="wr-tk-col-title">Sumber data</div>
<ul class="wr-tk-links">
<li><a href="#pongo">Munawira dkk. (2024)</a></li>
<li><a href="#pongo">Data sebaran spesies</a></li>
<li><a href="#prediksi">Layanan data cuaca</a></li>
<li><a href="#prediksi">OpenStreetMap</a></li>
</ul>
</div>

<div>
<div class="wr-tk-col-title">Kontak</div>
<ul class="wr-tk-links">
<li><a href="mailto:dorberkw@email.com">dorberkw@email.com</a></li>
<li><a href="#tentang">Instagram</a></li>
<li><a href="#tentang">GitHub</a></li>
<li><a href="#tentang">Kota, Indonesia</a></li>
</ul>
</div>
</div>

<div class="wr-tk-bottom">
<span>© 2026 WaldRaum</span>
<span>Dibuat untuk konservasi Pongo sp.</span>
</div>
</footer>
</div>
""", unsafe_allow_html=True);

    def load(self):
        self.load_img();
        self.load_md();

class APP:
    def __init__(self):
       st.set_page_config(page_title="WaldRaum", layout="wide");

    def run(self):
       BERANDANYA = BERANDA();
       BERANDANYA.load(); 
       PONGOS = PONGO_SP();
       PONGOS.load();
       INPUTPRED = INPUT_PREDIKSI();
       INPUTPRED.load();
       TENTANG = TENTANG_KAMI();
       TENTANG.load();

class MAIN:
    def __init__(self):
        print('SAATNYA MENJALANKANNYA..............................');
   
    def run_app(self):
        APPNYA = APP();
        APPNYA.run();

MAIN_PY = MAIN();
MAIN_PY.run_app();

# streamlit run source/APP.py