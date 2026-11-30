# -*- coding: utf-8 -*-
# Reporte de Aplicación de Ácido Giberélico - Pedregal
# Lee reporte_base.csv (04_calcular.py). Banner opcional: banner.png / banner.jpg en la misma carpeta.
import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("America/Lima")
except Exception:
    TZ = None

st.set_page_config(page_title="Ácido Giberélico · Pedregal", page_icon="🍇", layout="wide")
AQUI = os.path.dirname(os.path.abspath(__file__))

ROJO, ROJO_OSC, VERDE, CREMA = "#a60a17", "#6e0610", "#1e7a34", "#f3e3a6"
COLOR_ANIO = ["#c9c9c9", "#e88a92", "#d0303c", "#a60a17", "#6e0610"]
APP_TXT = {1: "1era", 2: "2da", 3: "3ra", 4: "4ta", 5: "5ta", 6: "6ta"}
UNIDADES = {"Crecisac": "gramos (g)", "Sonar": "L ÷ 0.0312 = g"}
SONAR_L_POR_G = 0.0312   # 1 g de Crecisac equivale a 0.0312 L de Sonar

# medida: (columna, formato, ¿se proyecta?)
VISTAS = {
    "🍇  Calibre de Bayas": {
        "etapa": "Calibre de Bayas", "kicker": "Ácido Giberélico · Aplicación para", "titulo": "Calibre de Bayas",
        "icono": "🍇", "medidas": {"Calibre (mm)": ("Calibre (mm) a fecha apl.", "{:.1f}", True)}},
    "🌱  Crec. Brote y Elongación": {
        "etapa": "Crec. Brote - Elongación", "kicker": "Ácido Giberélico · Aplicación para",
        "titulo": "Crecimiento de Brote y Elongación", "icono": "🌱",
        "medidas": {"Brote (cm)": ("Brote (cm) a fecha apl.", "{:.1f}", True),
                    "Racimo (cm)": ("Racimo (cm) a fecha apl.", "{:.1f}", True),
                    "% Sep. Hombros": ("% Sep. Hombros a fecha apl.", "{:.0%}", False)}},
}

# ======================= estilos =======================
st.markdown(f"""
<style>
.block-container {{padding-top: 3.2rem; padding-bottom: 1rem; max-width: 1500px;}}
.topbtns {{display:flex; flex-direction:column; gap:8px; margin-left:22px; padding-left:22px; border-left:1px solid rgba(255,255,255,.35);}}
.topbtns button {{border:1px solid rgba(255,255,255,.55); border-radius:8px; padding:7px 14px; font-weight:700; font-size:13px;
  color:white; cursor:pointer; background:rgba(255,255,255,.12); white-space:nowrap; transition:all .15s;}}
.topbtns button:hover {{background:white; color:{ROJO};}}
.head .dercol {{display:flex; align-items:center;}}
.head {{display:flex; align-items:center; justify-content:space-between; gap:20px; color:white; border-radius:12px;
  padding:16px 32px; margin-bottom:12px; box-shadow:0 6px 18px rgba(110,6,16,.30);
  background: linear-gradient(90deg, #c4151f 0%, {ROJO} 45%, #5c0a12 100%);}}
.head .logo {{display:flex; align-items:center; gap:18px; min-width:250px;}}
.head .marca {{font-family:Georgia,'Times New Roman',serif; font-size:36px; font-weight:700; line-height:.9; text-align:right;}}
.head .marca i {{display:block; font-size:14px; font-weight:700; margin-top:4px;}}
.head .centro {{text-align:center; flex:1;}}
.head .centro h1 {{margin:0; font-size:30px; font-weight:800; letter-spacing:.5px; color:white; padding:0;}}
.head .centro p {{margin:4px 0 0 0; font-size:15px; opacity:.92;}}
.head .der {{text-align:right; min-width:200px;}}
.head .der .l {{font-size:12px; letter-spacing:1px; text-transform:uppercase; opacity:.9;}}
.head .der .h {{font-size:28px; font-weight:800; line-height:1.15;}}
.head .der .f {{font-size:12.5px; opacity:.9;}}
.banner-css {{background: linear-gradient(100deg,#2f4a1e 0%,#5b7a2a 35%,{ROJO} 65%,{ROJO_OSC} 100%);
  border-radius:14px; padding:26px 36px; color:white; text-align:right; margin-bottom:12px;}}
.banner-css h1 {{font-family:Georgia,serif; font-size:52px; margin:0; color:white;}}
.hero {{position:relative; display:flex; align-items:center; justify-content:space-between; gap:20px;
  background:#ffffff; border:1px solid #eceff3; border-radius:16px; padding:16px 24px; margin:10px 0 14px 0;
  box-shadow:0 4px 16px rgba(0,0,0,.06);}}
.hero .izq {{display:flex; align-items:center; gap:18px;}}
.hero .ico {{width:70px; height:70px; border-radius:50%; font-size:36px; display:flex; align-items:center; justify-content:center;
  background: radial-gradient(circle at 35% 30%, #e5323d, {ROJO_OSC}); box-shadow:0 4px 12px rgba(166,10,23,.35);}}
.hero .k {{font-size:11px; letter-spacing:2.5px; text-transform:uppercase; color:#8a8f98; font-weight:800;}}
.hero h2 {{margin:2px 0 4px 0; font-size:34px; line-height:1.05; font-weight:900; color:#1a1a1a;}}
.hero .chips span {{display:inline-block; background:#f6f7f9; border:1px solid #e6e8ec; color:#3a3f47; border-radius:20px;
  padding:3px 12px; margin:4px 6px 0 0; font-size:12.5px; font-weight:600;}}
.hero .chips span b {{color:{ROJO};}}
.badge {{display:flex; border-radius:14px; overflow:hidden; border:2px solid {ROJO}; font-weight:900;}}
.badge div {{padding:8px 24px; font-size:26px; text-align:center; min-width:110px;}}
.badge small {{display:block; font-size:10px; letter-spacing:2px; font-weight:700; opacity:.75;}}
.badge .a {{background:white; color:#1a1a1a;}} .badge .b {{background:{ROJO}; color:white;}}
.cards {{display:flex; border:1px solid #e2e8f0; border-radius:12px; padding:12px 4px; margin:0 0 16px 0;
  box-shadow:0 2px 8px rgba(0,0,0,.04); background:white;}}
.card {{flex:1; padding:0 20px; border-right:1px solid #edf2f7;}} .card:last-child {{border-right:none;}}
.card .l {{font-size:11px; font-weight:900; letter-spacing:.4px; text-transform:uppercase; color:#1a1a1a;}}
.card .v {{font-size:24px; font-weight:800; color:{ROJO}; white-space:nowrap;}}
.card .d {{font-size:12px; font-weight:700;}} .up {{color:{VERDE};}} .down {{color:{ROJO};}} .nota {{color:#777; font-weight:600;}}
.sec {{background:{CREMA}; border-radius:8px 8px 0 0; text-align:center; font-weight:800; padding:5px; font-size:14px;
  border:1px solid #d9c77a; color:#1a1a1a; margin-top:6px;}}
.tabla-wrap {{max-height:none; overflow-x:auto; background:white; border:1px solid #d9c77a; border-top:none; border-radius:0 0 8px 8px;}}
[class*="st-key-tabla_cap"]:fullscreen {{background:white; padding:24px 28px; overflow:auto;}}
[class*="st-key-tabla_cap"]:fullscreen .solo-export {{display:block !important; font-size:18px !important;}}
[class*="st-key-tabla_cap"]:fullscreen table.ap {{font-size:17px;}}
table.ap {{width:auto; margin:0 auto; border-collapse:collapse; font-size:14px; color:#111; font-weight:600;}}
table.ap th {{background:{ROJO}; color:white; padding:8px 9px; position:sticky; top:0; z-index:1; font-size:12.5px;
  font-weight:800; line-height:1.15; white-space:normal; max-width:90px; text-align:center;
  border-right:1px solid rgba(255,255,255,.25);}}
table.ap td {{padding:6px 9px; border-bottom:1px solid #e6e6e6; border-right:1px solid #eeeeee; text-align:center;
  white-space:nowrap;}}
table.ap tr.anio td {{border-top:2px solid #9aa0a6;}}
table.ap tr.lot td {{border-top:3px solid {ROJO};}}
table.ap td.g {{font-weight:900; background:#fafafa; vertical-align:middle; font-size:17px;}}
table.ap td.g small {{display:block; font-size:12px; color:{ROJO}; font-weight:900;}}
table.ap td.ddc {{color:#c0202c; font-weight:900; font-size:15px;}}
table.ap td.med {{color:{VERDE}; font-weight:900; background:#eef8f0; font-size:15.5px;}}
table.ap td.med small {{display:block; color:#666; font-weight:700; font-size:11px;}}
table.ap td.dos {{font-weight:800;}}
table.ap td small.orig {{display:block; color:#777; font-weight:700; font-size:11px;}}
table.ap td.ctl, table.ap span.ctl {{color:#777; font-size:11.5px; font-weight:700;}}
table.ap tr:hover td {{background:#fff6f6;}}
</style>
""", unsafe_allow_html=True)


# ======================= datos =======================
@st.cache_data(ttl=3600)
def cargar():
    d = pd.read_csv(os.path.join(AQUI, "reporte_base.csv"))
    for c in ["Fecha Aplicación", "Fecha Cianamida (BD)", "Hombros - fecha eval."]:
        if c in d.columns:
            d[c] = pd.to_datetime(d[c], errors="coerce")
    d["Año"] = d["Año"].astype(int)
    d["N° Aplicación"] = d["N° Aplicación"].astype(int)
    d["Aplicación"] = d["N° Aplicación"].map(APP_TXT).fillna(d["N° Aplicación"].astype(str) + "ta")
    es_sonar = d["Producto"].astype(str).str.strip().str.lower().eq("sonar")
    d["Dosis (g)"] = d["Dosis Activo (gr)"].where(~es_sonar, d["Dosis Activo (gr)"] / SONAR_L_POR_G).round(1)
    d["Dosis original"] = d["Dosis Activo (gr)"].map(lambda v: f"{v:g}") + es_sonar.map({True: " L", False: " g"})
    d["Lote N"] = d["Lote"].astype(str).str.replace("L", "", regex=False).str.zfill(3)
    d["Lote filtro"] = d["Lote N"] + " · " + d["Fundo"].str.title()
    return d


def por_lote(data, medidas):
    """Una fila por Lote / Año / Aplicación / Producto-Dosis (2026 calibre se aplicó por cuartel)."""
    llave = ["Fundo", "Lote N", "Abrev. Variedad", "Variedad", "Año", "N° Aplicación", "Aplicación",
             "Fecha Aplicación", "Producto", "Dosis (g)", "Dosis original", "Modo Aplicación", "Mojamiento (lts/ha)"]
    agg = {"DDC": ("DDC Aplicación", "mean"),
           "Cuarteles": ("Cuartel", "nunique")}
    for nom, (col, _, _) in medidas.items():
        agg[nom] = (col, "mean")
    if "% Sep. Hombros" in medidas and "Hombros - días eval→apl." in data.columns:
        agg["hom_dias"] = ("Hombros - días eval→apl.", "mean")
    return data.groupby(llave, dropna=False, as_index=False).agg(**agg)


df_all = cargar()
anios_all = sorted(df_all["Año"].unique())
color_anio = {a: COLOR_ANIO[-len(anios_all):][i] for i, a in enumerate(anios_all)}

# ======================= encabezado =======================
UVA = """<svg width='58' height='66' viewBox='0 0 58 66'><path d='M30 10 C30 4 35 2 41 2' stroke='#6b8e23' stroke-width='3' fill='none'/>
<path d='M33 6 C40 0 50 3 49 10 C42 12 36 10 33 6Z' fill='#7cb342'/>""" + "".join(
    f"<circle cx='{x}' cy='{y}' r='7' fill='url(#gu)' stroke='#5f8f1f' stroke-width='.8'/>" for x, y in
    [(17, 18), (29, 16), (41, 18), (11, 29), (23, 28), (35, 28), (47, 29), (17, 39), (29, 39), (41, 39),
     (23, 49), (35, 49), (29, 59)]) + """<defs><radialGradient id='gu' cx='35%' cy='30%'><stop offset='0%' stop-color='#f1ffb0'/>
<stop offset='100%' stop-color='#8bc34a'/></radialGradient></defs></svg>"""
_ruta = os.path.join(AQUI, "reporte_base.csv")
_act = datetime.fromtimestamp(os.path.getmtime(_ruta), TZ) if os.path.exists(_ruta) else datetime.now(TZ)
_dias = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
_hora = f"{_act.hour % 12 or 12:02d}:{_act:%M} {'a. m.' if _act.hour < 12 else 'p. m.'}"
_fecha = f"{_dias[_act.weekday()]} {_act:%d/%m/%Y}"


def encabezado(subtitulo, nombre_png):
    """Franja roja + botones. Se dibuja dentro de un componente HTML para que los botones
    funcionen (Streamlit limpia los id/eventos del HTML normal)."""
    components.html(f"""
<!DOCTYPE html><html><head>
<script src="https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.js"></script>
<script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
<style>
 body {{margin:0; font-family:'Source Sans Pro','Segoe UI',Arial,sans-serif;}}
 .head {{display:flex; align-items:center; justify-content:space-between; gap:18px; color:white; border-radius:12px;
   padding:14px 26px; height:118px; box-sizing:border-box; box-shadow:0 6px 18px rgba(110,6,16,.30);
   background:linear-gradient(90deg,#c4151f 0%,{ROJO} 45%,#5c0a12 100%);}}
 .logo {{display:flex; align-items:center; gap:14px; min-width:240px;}}
 .marca {{font-family:Georgia,'Times New Roman',serif; font-size:38px; font-weight:700; line-height:.9; text-align:right;}}
 .marca i {{display:block; font-size:15px; font-weight:700; margin-top:4px;}}
 .centro {{text-align:center; flex:1;}}
 .centro h1 {{margin:0; font-size:30px; font-weight:800; letter-spacing:.5px;}}
 .centro p {{margin:5px 0 0 0; font-size:15px; opacity:.92;}}
 .dercol {{display:flex; align-items:center;}}
 .der {{text-align:right;}}
 .der .l {{font-size:12px; letter-spacing:1px; text-transform:uppercase; opacity:.9;}}
 .der .h {{font-size:28px; font-weight:800; line-height:1.15;}}
 .der .f {{font-size:12.5px; opacity:.9;}}
 .btns {{display:flex; flex-direction:column; gap:8px; margin-left:20px; padding-left:20px; border-left:1px solid rgba(255,255,255,.35);}}
 button {{border:1px solid rgba(255,255,255,.6); border-radius:8px; padding:7px 14px; font-weight:700; font-size:13px;
   color:white; cursor:pointer; background:rgba(255,255,255,.12); white-space:nowrap; font-family:inherit;}}
 button:hover {{background:white; color:{ROJO};}}
</style></head><body>
<div class='head'>
  <div class='logo'><div class='marca'>Pedregal<i>the fruit company</i></div>{UVA}</div>
  <div class='centro'><h1>APLICACIÓN DE ÁCIDO GIBERÉLICO</h1><p>{subtitulo}</p></div>
  <div class='dercol'>
    <div class='der'><div class='l'>Última actualización</div><div class='h'>{_hora}</div><div class='f'>{_fecha}</div></div>
    <div class='btns'><button id='png'>📷 Descargar imagen HD</button><button id='full'>⤢ Pantalla completa</button></div>
  </div>
</div>
<script>
const W = window.parent, P = W.document;
document.getElementById('png').onclick = async function() {{
  const b = this, txt = b.innerHTML; b.innerHTML = '⏳ Generando...';
  try {{
    const el = P.querySelector('[class*="st-key-captura"]') || P.querySelector('[data-testid="stMain"]') || P.body;
    let url;
    try {{
      url = await htmlToImage.toPng(el, {{pixelRatio: 2.5, backgroundColor: '#ffffff', skipFonts: true, cacheBust: true,
                                          filter: n => n.tagName !== 'IFRAME'}});
    }} catch (e1) {{
      const c = await html2canvas(el, {{scale: 2.5, backgroundColor: '#ffffff', useCORS: true, logging: false,
        onclone: d => {{ const st = d.createElement('style');
          st.textContent = '*{{letter-spacing:normal!important;word-spacing:normal!important;font-variant-ligatures:none!important}}';
          d.head.appendChild(st); }} }});
      url = c.toDataURL('image/png');
    }}
    const a = P.createElement('a'); a.download = '{nombre_png}.png'; a.href = url;
    P.body.appendChild(a); a.click(); a.remove();
  }} catch (e) {{ alert('No se pudo generar la imagen: ' + e); }}
  b.innerHTML = txt;
}};
document.getElementById('full').onclick = function() {{
  const d = P.documentElement;
  const sal = () => (P.exitFullscreen || P.webkitExitFullscreen).call(P);
  const ent = (d.requestFullscreen || d.webkitRequestFullscreen);
  if (P.fullscreenElement || P.webkitFullscreenElement) {{ sal(); return; }}
  try {{ const r = ent.call(d); if (r && r.catch) r.catch(() => W.open(W.location.href.split('?')[0] + '?embed=true', '_blank')); }}
  catch (e) {{ W.open(W.location.href.split('?')[0] + '?embed=true', '_blank'); }}
}};
</script></body></html>""", height=128)


# ======================= vista + filtros =======================
encabezado("Área de Control de Calidad · Proyección a la fecha de aplicación",
           f"Giberelico_{datetime.now(TZ):%Y%m%d_%H%M}")
nombres = list(VISTAS.keys())
if hasattr(st, "segmented_control"):
    vista_n = st.segmented_control("Vista", nombres, default=nombres[0], label_visibility="collapsed") or nombres[0]
else:
    vista_n = st.radio("Vista", nombres, horizontal=True, label_visibility="collapsed")
V = VISTAS[vista_n]
medidas = V["medidas"]
dv = df_all[df_all["Etapa"] == V["etapa"]]

if st.session_state.get("_reset"):
    for k in ["f_fundo", "f_var", "f_app", "f_lote", "f_anio"]:
        st.session_state.pop(k, None)
    st.session_state["_reset"] = False

c1, c2, c3, c4, c5, c6 = st.columns([1.1, 1.3, 1.3, 1.5, 1.2, .8])
fundo = c1.multiselect("FUNDO", sorted(dv["Fundo"].unique()), key="f_fundo", placeholder="Todos")
d = dv[dv["Fundo"].isin(fundo)] if fundo else dv
var = c2.multiselect("VARIEDAD", sorted(d["Variedad"].dropna().unique()), key="f_var", placeholder="Todas")
d = d[d["Variedad"].isin(var)] if var else d
lotes = c3.multiselect("LOTE", sorted(d["Lote filtro"].unique()), key="f_lote", placeholder="Todos")
d = d[d["Lote filtro"].isin(lotes)] if lotes else d
apps = c4.multiselect("N° APLICACIÓN", sorted(d["N° Aplicación"].unique()), key="f_app", placeholder="Todas",
                      format_func=lambda n: APP_TXT.get(n, str(n)))
d = d[d["N° Aplicación"].isin(apps)] if apps else d
anios = c5.multiselect("CAMPAÑA", sorted(d["Año"].unique(), reverse=True), key="f_anio", placeholder="Todas")
d = d[d["Año"].isin(anios)] if anios else d
c6.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
if c6.button("🧹 Borrar filtros", use_container_width=True):
    st.session_state["_reset"] = True
    st.rerun()

if d.empty:
    st.warning("No hay aplicaciones con estos filtros.")
    st.stop()

L = por_lote(d, medidas)            # nivel lote para tabla, gráficos y comparativo
anio_act = int(d["Año"].max())


def uno_o_varios(serie, plural):
    u = pd.Series(serie).dropna().unique()
    return str(u[0]) if len(u) == 1 else f"{len(u)} {plural}"


# ======================= hero (título) =======================
prods = sorted(d["Producto"].dropna().unique())
chips = "".join(f"<span>🧪 <b>{p}</b> · {UNIDADES.get(p, '')}</span>" for p in prods)
chips += f"<span>📅 Campañas <b>{', '.join(str(a) for a in sorted(d['Año'].unique()))}</b></span>"
chips += f"<span>🎯 <b>{L['Lote N'].nunique()}</b> lotes · <b>{len(L)}</b> aplicaciones</span>"
abre = uno_o_varios(d["Abrev. Variedad"], "VAR")
lote_b = uno_o_varios(d["Lote N"], "LOTES")
st.markdown(f"""
<div class='hero'>
  <div class='izq'><div class='ico'>{V['icono']}</div>
    <div><div class='k'>{V['kicker']}</div><h2>{V['titulo']}</h2><div class='chips'>{chips}</div></div></div>
  <div class='badge'><div class='a'><small>VARIEDAD</small>{abre}</div><div class='b'><small>LOTE</small>{lote_b}</div></div>
</div>""", unsafe_allow_html=True)


# ======================= tarjetas =======================
def delta_html(nom):
    act = L[L["Año"] == anio_act]
    ant = por_lote(dv[(dv["Año"] == anio_act - 1)], medidas)
    ant = ant[ant["Lote N"].isin(act["Lote N"]) & ant["N° Aplicación"].isin(act["N° Aplicación"])]
    a, b = act[nom].mean(), ant[nom].mean()
    if pd.isna(a) or pd.isna(b) or b == 0:
        return "<div class='d nota'>sin comparativo</div>"
    p = a / b - 1
    cls, fl = ("up", "▲") if p >= 0 else ("down", "▼")
    return f"<div class='d {cls}'>{fl} {p:+.1%} vs {anio_act - 1}</div>"


cards = [("Fundo", uno_o_varios(d["Fundo"].str.title(), "fundos"), ""),
         ("Variedad", uno_o_varios(d["Variedad"], "variedades"), ""),
         ("Campaña actual", f"{anio_act}", ""),
         ("Último registro", f"{d['Fecha Aplicación'].max():%d/%m/%Y}", "")]
for nom, (col, f, proy) in medidas.items():
    v = L[L["Año"] == anio_act][nom].mean()
    cards.append((f"{nom} {anio_act}", "-" if pd.isna(v) else f.format(v), delta_html(nom)))
st.markdown("<div class='cards'>" + "".join(
    f"<div class='card'><div class='l'>{l}</div><div class='v'>{v}</div>{dl}</div>" for l, v, dl in cards) + "</div>",
    unsafe_allow_html=True)


# ======================= tabla por lote =======================
def tabla_html(data):
    head = ["Lote", "Año", "N° Apl.", "Fecha Apl.", "Producto", "Modo Apl.", "DDC"] + list(medidas) + \
           ["Dosis (g)", "Mojam. (L/ha)"]
    h = "<table class='ap'><tr>" + "".join(f"<th>{x}</th>" for x in head) + "</tr>"
    data = data.sort_values(["Fundo", "Lote N", "Año", "N° Aplicación", "Fecha Aplicación"], ascending=[True, True, False, True, True])
    for _, gl in data.groupby(["Fundo", "Lote N"], sort=False):
        first_l = True
        for anio, ga in gl.groupby("Año", sort=False):
            first_a = True
            for _, r in ga.iterrows():
                cls = "lot" if first_l else ("anio" if first_a else "")
                h += f"<tr class='{cls}'>"
                if first_l:
                    h += f"<td class='g' rowspan='{len(gl)}'>{r['Lote N']}<small>{r['Abrev. Variedad']}</small></td>"
                    first_l = False
                if first_a:
                    h += f"<td class='g' rowspan='{len(ga)}'>{anio}</td>"
                    first_a = False
                ddc = "-" if pd.isna(r["DDC"]) else f"{r['DDC']:.0f}"
                ctl = f"<br><span class='ctl'>{int(r['Cuarteles'])} cuarteles</span>" if r["Cuarteles"] > 1 else ""
                h += (f"<td>{r['Aplicación']}{ctl}</td><td>{r['Fecha Aplicación']:%d %b}</td><td>{r['Producto']}</td>"
                      f"<td>{r['Modo Aplicación']}</td><td class='ddc'>{ddc}</td>")
                for nom, (col, f, proy) in medidas.items():
                    v = "-" if pd.isna(r[nom]) else f.format(r[nom])
                    sub = ""
                    if not proy and "hom_dias" in r and pd.notna(r["hom_dias"]):
                        dd = r["hom_dias"]
                        sub = "<small>eval. mismo día</small>" if abs(dd) < .5 else \
                              f"<small>eval. {abs(dd):.0f}d {'antes' if dd > 0 else 'después'}</small>"
                    h += f"<td class='med'>{v}{sub}</td>"
                dos = f"{r['Dosis (g)']:g}"
                if r["Producto"] == "Sonar":
                    dos += f"<small class='orig'>{r['Dosis original']}</small>"
                h += f"<td class='dos'>{dos}</td><td>{r['Mojamiento (lts/ha)']:.0f}</td></tr>"
    return h + "</table>"


def botones_tabla(clave, nombre, alto=50):
    """Botones sobre la tabla: exportar SOLO la tabla a PNG HD y ver la tabla en pantalla completa."""
    components.html(f"""
<script src="https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.js"></script>
<style>body{{margin:0;display:flex;justify-content:flex-end;gap:10px;font-family:'Source Sans Pro','Segoe UI',Arial,sans-serif}}
button{{border:none;border-radius:8px;padding:9px 18px;font-weight:800;font-size:14px;color:white;cursor:pointer;
box-shadow:0 2px 6px rgba(0,0,0,.18)}} #b{{background:{ROJO}}} #f{{background:#16806f}} button:hover{{filter:brightness(1.15)}}</style>
<button id='f'>⤢ Ver tabla en pantalla completa</button><button id='b'>📋 Exportar solo tabla (PNG)</button>
<script>
const W = window.parent, P = W.document;
const bloque = () => P.querySelector('[class*="st-key-{clave}"]');
document.getElementById('b').onclick = async function() {{
  const b = this, t = b.innerHTML; b.innerHTML = '⏳ Generando...';
  try {{
    const el = bloque();
    const ctx = el.querySelector('.solo-export'); if (ctx) ctx.style.display = 'block';
    const url = await htmlToImage.toPng(el, {{pixelRatio: 3, backgroundColor: '#ffffff', skipFonts: true, cacheBust: true,
                                             width: el.scrollWidth, height: el.scrollHeight}});
    if (ctx) ctx.style.display = 'none';
    const a = P.createElement('a'); a.download = '{nombre}.png'; a.href = url; P.body.appendChild(a); a.click(); a.remove();
  }} catch (e) {{ alert('No se pudo generar la imagen: ' + e); }}
  b.innerHTML = t;
}};
function verEnCapa() {{   // respaldo si el navegador no permite pantalla completa
  const el = bloque(); const capa = P.createElement('div');
  capa.style.cssText = 'position:fixed;inset:0;z-index:999999;background:white;overflow:auto;padding:24px 28px';
  const cerrar = P.createElement('button'); cerrar.innerHTML = '✕ Cerrar (Esc)';
  cerrar.style.cssText = 'position:fixed;top:14px;right:22px;z-index:1000000;border:none;border-radius:8px;padding:9px 18px;' +
                         'font-weight:800;font-size:14px;color:white;background:{ROJO};cursor:pointer';
  const copia = el.cloneNode(true); const ctx = copia.querySelector('.solo-export'); if (ctx) ctx.style.display = 'block';
  copia.querySelectorAll('table').forEach(t => t.style.fontSize = '17px');
  capa.appendChild(copia); P.body.appendChild(capa); P.body.appendChild(cerrar);
  const salir = () => {{ capa.remove(); cerrar.remove(); P.removeEventListener('keydown', tecla); }};
  const tecla = e => {{ if (e.key === 'Escape') salir(); }};
  cerrar.onclick = salir; P.addEventListener('keydown', tecla);
}}
document.getElementById('f').onclick = function() {{
  const el = bloque();
  const ir = el.requestFullscreen || el.webkitRequestFullscreen;
  try {{ const r = ir.call(el); if (r && r.catch) r.catch(verEnCapa); }} catch (e) {{ verEnCapa(); }}
}};
</script>""", height=alto)


def bloque_tabla():
    botones_tabla("tabla_cap", "Tabla_" + V["titulo"].replace(" ", "_") + f"_{datetime.now(TZ):%Y%m%d_%H%M}")
    try:
        cont = st.container(key="tabla_cap")
    except TypeError:
        cont = st.container()
    with cont:
        st.markdown(f"<div class='solo-export' style='display:none;font-weight:800;color:{ROJO};font-size:14px;"
                    f"margin:0 0 4px 2px'>🍇 {_ctx}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='sec'>Aplicación de {V['titulo']} · por lote · dosis en gramos</div>",
                    unsafe_allow_html=True)
        st.markdown(f"<div class='tabla-wrap'>{tabla_html(L)}</div>", unsafe_allow_html=True)


def barras(data, nom, f, alto=430):
    g = (data.groupby(["Año", "N° Aplicación", "Aplicación"], as_index=False)[nom].mean()
             .dropna().sort_values(["Año", "N° Aplicación"]))
    fig = go.Figure()
    for anio, ga in g.groupby("Año"):
        fig.add_bar(x=[[str(anio)] * len(ga), ga["Aplicación"]], y=ga[nom], name=str(anio),
                    marker=dict(color=color_anio.get(anio, ROJO), line=dict(width=0)),
                    text=[f.format(v) for v in ga[nom]], textposition="outside",
                    textfont=dict(color=ROJO_OSC, size=13, family="Arial Black"))
    fig.update_layout(height=alto, margin=dict(l=10, r=10, t=20, b=10), showlegend=False, plot_bgcolor="white",
                      bargap=.25, yaxis=dict(gridcolor="#eee", tickformat=".0%" if "%" in f else None,
                                             range=[0, (g[nom].max() if len(g) else 1) * 1.2], title=nom))
    return fig


try:
    captura = st.container(key="captura")   # zona que se exporta a PNG
except TypeError:
    captura = st.container()
with captura:
    _ctx = " · ".join(x for x in [V["titulo"], uno_o_varios(d["Fundo"].str.title(), "fundos"),
                                  ("Lote " if d["Lote N"].nunique() == 1 else "") + uno_o_varios(d["Lote N"], "lotes"), uno_o_varios(d["Variedad"], "variedades"),
                                  "Campañas " + ", ".join(str(x) for x in sorted(d["Año"].unique()))])
    st.markdown(f"<div style='font-weight:800;color:#a60a17;font-size:15px;margin:2px 0 4px 2px'>🍇 {_ctx}</div>",
                unsafe_allow_html=True)
    st.write("")
    if len(medidas) == 1:
        nom, (col, f, _) = next(iter(medidas.items()))
        A, B = st.columns([1.12, 1], gap="medium")
        with A:
            bloque_tabla()
        with B:
            st.markdown("<div style='height:50px'></div>", unsafe_allow_html=True)   # alinear con la tabla
            st.markdown(f"<div class='sec'>Tamaño {nom} a la fecha de aplicación</div>", unsafe_allow_html=True)
            st.plotly_chart(barras(L, nom, f, alto=470), use_container_width=True)
    else:
        bloque_tabla()
        cols = st.columns(len(medidas))
        for c, (nom, (col, f, proy)) in zip(cols, medidas.items()):
            with c:
                tit = f"{nom} a la fecha de aplicación" if proy else f"{nom} · evaluación más cercana"
                st.markdown(f"<div class='sec'>{tit}</div>", unsafe_allow_html=True)
                st.plotly_chart(barras(L, nom, f, alto=380), use_container_width=True)

# ======================= comparativo por campaña =======================
st.markdown("<div class='sec' style='margin-top:18px'>📊 Comparativo por campaña</div>", unsafe_allow_html=True)
nom_c = st.radio("Medida", list(medidas.keys()), horizontal=True, label_visibility="collapsed") \
    if len(medidas) > 1 else next(iter(medidas))
col_c, f_c, _ = medidas[nom_c]
k1, k2 = st.columns([1, 1.2])

with k1:
    piv = L.pivot_table(index="N° Aplicación", columns="Año", values=nom_c, aggfunc="mean").sort_index()
    ddc = L.pivot_table(index="N° Aplicación", columns="Año", values="DDC", aggfunc="mean").sort_index()
    ys, filas = list(piv.columns), []
    for n in piv.index:
        fila = {"Aplicación": APP_TXT.get(n, str(n))}
        for y in ys:
            v, dd = piv.loc[n, y], ddc.loc[n, y]
            fila[str(y)] = "-" if pd.isna(v) else f"{f_c.format(v)}  (DDC {dd:.0f})"
        if len(ys) >= 2 and pd.notna(piv.loc[n, ys[-1]]) and pd.notna(piv.loc[n, ys[-2]]) and piv.loc[n, ys[-2]]:
            p = piv.loc[n, ys[-1]] / piv.loc[n, ys[-2]] - 1
            fila[f"Δ {ys[-1]} vs {ys[-2]}"] = f"{'▲' if p >= 0 else '▼'} {p:+.1%}"
        filas.append(fila)
    st.markdown(f"**{nom_c} promedio por aplicación y campaña**")
    st.dataframe(pd.DataFrame(filas).fillna(""), hide_index=True, use_container_width=True)
    res = (L.groupby("Año").agg(Lotes=("Lote N", "nunique"), Aplicaciones=(nom_c, "size"),
                                 DDC=("DDC", "mean"), Promedio=(nom_c, "mean"))
             .reset_index().sort_values("Año", ascending=False))
    res["DDC"] = res["DDC"].round(0)
    res["Promedio"] = res["Promedio"].map(lambda v: "-" if pd.isna(v) else f_c.format(v))
    st.dataframe(res.rename(columns={"DDC": "DDC prom."}), hide_index=True, use_container_width=True)

with k2:
    fig = go.Figure()
    for anio, ga in L.dropna(subset=[nom_c, "DDC"]).groupby("Año"):
        g = ga.groupby("N° Aplicación").agg(ddc=("DDC", "mean"), v=(nom_c, "mean")).reset_index()
        fig.add_scatter(x=ga["DDC"], y=ga[nom_c], mode="markers", showlegend=False,
                        marker=dict(color=color_anio.get(anio), size=7, opacity=.35),
                        hovertext="Lote " + ga["Lote N"] + " · " + ga["Aplicación"] + " · " + str(anio))
        fig.add_scatter(x=g["ddc"], y=g["v"], mode="lines+markers+text", name=str(anio),
                        line=dict(color=color_anio.get(anio), width=3), marker=dict(size=10),
                        text=[APP_TXT.get(n, n) for n in g["N° Aplicación"]], textposition="top center")
    fig.update_layout(height=430, plot_bgcolor="white", margin=dict(l=10, r=10, t=40, b=10),
                      title=dict(text=f"{nom_c} vs DDC (línea = promedio por aplicación)", x=.5, font=dict(size=14)),
                      xaxis=dict(title="DDC", gridcolor="#eee"),
                      yaxis=dict(title=nom_c, gridcolor="#eee", tickformat=".0%" if "%" in f_c else None),
                      legend=dict(orientation="h", y=-.15))
    st.plotly_chart(fig, use_container_width=True)

# ======================= detalle =======================
with st.expander("🔎 Detalle de cálculo por cuartel (evaluación usada, crecimiento diario, fuente, foto)"):
    base = ["Campaña", "Fundo", "Variedad", "Lote N", "Cuartel", "N° Aplicación", "Fecha Aplicación",
            "Fecha Cianamida (BD)", "DDC Aplicación", "Producto", "Dosis Activo (gr)", "Dosis (g)", "Modo Aplicación",
            "Mojamiento (lts/ha)"]
    extra = []
    for nom, (col, _, _) in medidas.items():
        pref = "Hombros" if nom.startswith("%") else nom.split()[0]
        extra += [col] + [c for c in d.columns if c.startswith(f"{pref} - ")]
    det = d[base + extra + ["Foto", "Observación/ Comentario"]].sort_values(["Campaña", "Lote N", "N° Aplicación"])
    st.dataframe(det.rename(columns={"Lote N": "Lote"}), use_container_width=True, hide_index=True,
                 column_config={"Foto": st.column_config.LinkColumn("Foto", display_text="Ver"),
                                "Fecha Aplicación": st.column_config.DateColumn(format="DD/MM/YYYY"),
                                "Fecha Cianamida (BD)": st.column_config.DateColumn(format="DD/MM/YYYY"),
                                "Hombros - fecha eval.": st.column_config.DateColumn(format="DD/MM/YYYY")})
    st.download_button("⬇️ Descargar (CSV)", det.to_csv(index=False).encode("utf-8-sig"),
                       file_name="giberelico_filtrado.csv", mime="text/csv")
    st.caption("Calibre, brote y racimo = evaluación más cercana ± (días × crecimiento diario). "
               "% Sep. Hombros = valor de la evaluación más cercana (no se proyecta, no tiene crecimiento diario). "
               "En la tabla principal, los lotes con varios cuarteles (2026) se muestran promediados.")
