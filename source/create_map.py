import folium;
import pandas as pds;
from branca.element import Element;

def create_map(filename, df=None, text=None):
    map_obj = folium.Map(location=[-2.5, 118], zoom_start=5, tiles="OpenStreetMap");
    if df:
        for _, row in df.iterrows():
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=3,
                color='red',
                fill=True,
                fill_color='red',
                fill_opacity=0.7
            ).add_to(map_obj);
    else: map_obj = map_obj;

    if text:
        text = text;
    else: text = "";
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
    map_obj.get_root().html.add_child(Element(title_html));

    map_var = map_obj.get_name();
    right_click_html = f"""
    <div id="wr-coord-box" style="
        display: none;
        position: fixed;
        z-index: 10000;
        background: #ffffff;
        color: #111827;
        padding: 8px 12px;
        border-radius: 10px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22);
        border: 1px solid #e5e7eb;
        font-family: sans-serif;
        font-size: 12px;
        align-items: center;
        gap: 8px;
    ">
        <span id="wr-coord-text" style="font-weight: 600; user-select: all;"></span>
        <button id="wr-copy-btn" type="button" style="
            background: #111827;
            color: #ffffff;
            border: none;
            border-radius: 6px;
            padding: 4px 8px;
            font-size: 11px;
            cursor: pointer;
        ">Salin</button>
        <button id="wr-close-btn" type="button" style="
            background: transparent;
            color: #6b7280;
            border: none;
            font-size: 13px;
            cursor: pointer;
            padding: 0 2px;
        ">✕</button>
    </div>

    <script>
    (function() {{
        const box = document.getElementById("wr-coord-box");
        const coordText = document.getElementById("wr-coord-text");
        const copyBtn = document.getElementById("wr-copy-btn");
        const closeBtn = document.getElementById("wr-close-btn");
        let currentCoord = "";

        function copyToClipboard(text) {{
            if (navigator.clipboard && window.isSecureContext) {{
                return navigator.clipboard.writeText(text).catch(() => fallbackCopy(text));
            }}
            return Promise.resolve(fallbackCopy(text));
        }}

        function fallbackCopy(text) {{
            const ta = document.createElement("textarea");
            ta.value = text;
            ta.style.position = "fixed";
            ta.style.left = "-9999px";
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            document.body.removeChild(ta);
        }}

        copyBtn.addEventListener("click", function(e) {{
            e.stopPropagation();
            if (!currentCoord) return;
            copyToClipboard(currentCoord).then(() => {{
                const prev = copyBtn.textContent;
                copyBtn.textContent = "Tersalin!";
                setTimeout(() => {{ copyBtn.textContent = prev; }}, 1200);
            }});
        }});

        closeBtn.addEventListener("click", function(e) {{
            e.stopPropagation();
            box.style.display = "none";
        }});

        function attachRightClick() {{
            const fMap = window["{map_var}"];
            if (!fMap || typeof fMap.on !== "function") {{
                setTimeout(attachRightClick, 100);
                return;
            }}

            fMap.on("contextmenu", function(e) {{
                const lat = e.latlng.lat.toFixed(6);
                const lng = e.latlng.lng.toFixed(6);
                currentCoord = `${{lat}}, ${{lng}}`;
                coordText.textContent = currentCoord;

                const x = Math.min(e.originalEvent.clientX, window.innerWidth - 230);
                const y = Math.min(e.originalEvent.clientY, window.innerHeight - 60);
                box.style.left = `${{Math.max(10, x)}}px`;
                box.style.top = `${{Math.max(10, y)}}px`;
                box.style.display = "flex";
            }});

            fMap.on("click", function() {{
                box.style.display = "none";
            }});
        }}

        attachRightClick();
    }})();
    </script>
    """;
    map_obj.get_root().html.add_child(Element(right_click_html));
    map_obj.save(filename);

create_map(filename="map_indo.html");