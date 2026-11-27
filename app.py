# -*- coding: utf-8 -*-
# Reporte de Aplicación de Ácido Giberélico - Pedregal
# Lee reporte_base.csv (generado por 04_calcular.py). Opcional: banner.jpg / banner.png en la misma carpeta.
import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Ácido Giberélico · Pedregal", page_icon="🍇", layout="wide")

ROJO, ROJO_OSC, CREMA = "#a60a17", "#6e0610", "#f3e3a6"
COLOR_ANIO = ["#c9c9c9", "#e88a92", "#d0303c", "#a60a17", "#6e0610"]  # años antiguos -> claros
APP_TXT = {1: "1era", 2: "2da", 3: "3ra", 4: "4ta", 5: "5ta", 6: "6ta"}
UNIDADES = {"Crecisac": "gramos (g)", "Sonar": "litros (l)"}

VISTAS = {
    "🍇  Calibre de Bayas": {
        "etapa": "Calibre de Bayas", "titulo": "APLICACIÓN DE CALIBRE DE BAYAS",
        "medidas": {"Calibre (mm)": ("Calibre (mm) a fecha apl.", "{:.1f}")}},
    "🌱  Crec. Brote y Elongación": {
        "etapa": "Crec. Brote - Elongación", "titulo": "APLICACIÓN DE CREC. BROTE Y ELONGACIÓN",
        "medidas": {"Brote (cm)": ("Brote (cm) a fecha apl.", "{:.1f}"),
                    "Racimo (cm)": ("Racimo (cm) a fecha apl.", "{:.1f}"),
                    "% Sep. Hombros": ("% Sep. Hombros a fecha apl.", "{:.0%}")}},
}

# ======================= estilos =======================
st.markdown(f"""
<style>
.block-container {{padding-top: 1rem; padding-bottom: 1rem;}}
.banner {{background: linear-gradient(100deg, #2f4a1e 0%, #5b7a2a 35%, {ROJO} 65%, {ROJO_OSC} 100%);
  border-radius: 14px; padding: 28px 36px; color: white; display:flex; justify-content:space-between; align-items:center;
  box-shadow: 0 6px 18px rgba(0,0,0,.18); margin-bottom: 14px;}}
.banner h1 {{font-family: Georgia, serif; font-size: 54px; margin:0; line-height:1; color:white;}}
.banner .sub {{font-style: italic; font-size: 16px; opacity:.9; text-align:right;}}
.banner .tag {{font-size: 13px; letter-spacing: 2px; text-transform: uppercase; opacity:.85;}}
.titulo {{display:flex; align-items:center; gap:16px; margin: 6px 0 10px 0;}}
.titulo .ico {{width:56px; height:56px; border-radius:50%; background: radial-gradient(circle at 35% 35%, #d71920, #9f0915);
  display:flex; align-items:center; justify-content:center; font-size:28px; box-shadow:0 2px 6px rgba(0,0,0,.25);}}
.titulo h2 {{margin:0; font-size:28px; font-weight:800; color:#1a1a1a;}}
.prod {{border:2px solid {ROJO}; border-radius:8px; border-collapse:separate; border-spacing:0; overflow:hidden; font-size:13px;}}
.prod th {{background:{ROJO}; color:white; padding:4px 14px; text-transform:uppercase;}}
.prod td {{padding:3px 14px; border-top:1px solid #eee;}}
.badge {{display:flex; border-radius:12px; overflow:hidden; box-shadow:0 2px 6px rgba(0,0,0,.12); font-size:30px; font-weight:800; float:right;}}
.badge div {{padding:8px 26px;}}
.badge .a {{background:white; color:#1a1a1a;}} .badge .b {{background:{ROJO}; color:white;}}
.cards {{display:flex; gap:0; border:1px solid #e2e8f0; border-radius:12px; padding:12px 4px; margin:8px 0 16px 0;
  box-shadow:0 2px 8px rgba(0,0,0,.04); background:white;}}
.card {{flex:1; text-align:left; padding:0 22px; border-right:1px solid #edf2f7;}}
.card:last-child {{border-right:none;}}
.card .l {{font-size:11px; font-weight:900; letter-spacing:.4px; text-transform:uppercase; color:#1a1a1a;}}
.card .v {{font-size:24px; font-weight:700; color:{ROJO};}}
.card .d {{font-size:12px; font-weight:700;}}
.up {{color:#1e8e3e;}} .down {{color:{ROJO};}}
.sec {{background:{CREMA}; border-radius:8px 8px 0 0; text-align:center; font-weight:800; padding:5px; font-size:14px;
  border:1px solid #d9c77a; color:#1a1a1a; margin-top:6px;}}
.tabla-wrap {{max-height:470px; overflow:auto; border:1px solid #d9c77a; border-top:none; border-radius:0 0 8px 8px;}}
table.ap {{width:100%; border-collapse:collapse; font-size:13px;}}
table.ap th {{background:{ROJO}; color:white; padding:6px 6px; position:sticky; top:0; z-index:1; font-size:12px;}}
table.ap td {{padding:5px 6px; border-bottom:1px solid #f0f0f0; text-align:center;}}
table.ap td.g {{font-weight:800; background:#fafafa; vertical-align:top;}}
table.ap td.ddc {{color:#d0303c; font-weight:700;}}
table.ap td.med {{color:#1e8e3e; font-weight:800; background:#f3fbf4;}}
table.ap tr:hover td {{background:#fff6f6;}}
</style>
""", unsafe_allow_html=True)


# ======================= datos =======================
@st.cache_data(ttl=3600)
def cargar():
    d = pd.read_csv("reporte_base.csv")
    for c in ["Fecha Aplicación", "Fecha Cianamida (BD)"]:
        d[c] = pd.to_datetime(d[c], errors="coerce")
    d["Lote"] = d["Lote"].astype(str)
    d["Año"] = d["Año"].astype(int)
    d["N° Aplicación"] = d["N° Aplicación"].astype(int)
    d["Aplicación"] = d["N° Aplicación"].map(APP_TXT).fillna(d["N° Aplicación"].astype(str) + "ta")
    d["Lote corto"] = d["Lote"].str.replace("L", "", regex=False).str.zfill(3)
    d["Lote / Cuartel"] = d["Lote corto"] + "." + d["Cuartel"].astype(str)
    return d


df_all = cargar()
anios_all = sorted(df_all["Año"].unique())
color_anio = {a: COLOR_ANIO[-len(anios_all):][i] for i, a in enumerate(anios_all)}

# ======================= banner =======================
banner = next((b for b in ["banner.jpg", "banner.png"] if os.path.exists(b)), None)
if banner:
    st.image(banner, use_container_width=True)
else:
    st.markdown("""<div class='banner'><div><div class='tag'>Calidad de Campo · Vid</div>
      <h1>Ácido Giberélico</h1></div><div><h1>Pedregal</h1><div class='sub'>the fruit company</div></div></div>""",
                unsafe_allow_html=True)

# ======================= vista + filtros =======================
nombres = list(VISTAS.keys())
if hasattr(st, "segmented_control"):
    vista_n = st.segmented_control("Vista", nombres, default=nombres[0], label_visibility="collapsed") or nombres[0]
else:
    vista_n = st.radio("Vista", nombres, horizontal=True, label_visibility="collapsed")
V = VISTAS[vista_n]
dv = df_all[df_all["Etapa"] == V["etapa"]]

if st.session_state.get("_reset"):
    for k in ["f_fundo", "f_var", "f_app", "f_lote", "f_anio"]:
        st.session_state.pop(k, None)
    st.session_state["_reset"] = False

c1, c2, c3, c4, c5, c6 = st.columns([1.1, 1.3, 1.3, 1.6, 1.3, .7])
fundo = c1.multiselect("FUNDO", sorted(dv["Fundo"].unique()), key="f_fundo", placeholder="Todos")
d = dv[dv["Fundo"].isin(fundo)] if fundo else dv
var = c2.multiselect("VARIEDAD", sorted(d["Variedad"].dropna().unique()), key="f_var", placeholder="Todas")
d = d[d["Variedad"].isin(var)] if var else d
apps = c3.multiselect("N° APLICACIÓN", sorted(d["N° Aplicación"].unique()), key="f_app", placeholder="Todas",
                      format_func=lambda n: APP_TXT.get(n, str(n)))
d = d[d["N° Aplicación"].isin(apps)] if apps else d
lotes = c4.multiselect("LOTE / CUARTEL", sorted(d["Lote ID (plataforma)"].unique()), key="f_lote", placeholder="Todos")
d = d[d["Lote ID (plataforma)"].isin(lotes)] if lotes else d
anios = c5.multiselect("CAMPAÑA", sorted(d["Año"].unique(), reverse=True), key="f_anio", placeholder="Todas")
d = d[d["Año"].isin(anios)] if anios else d
c6.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
if c6.button("🧹 Borrar filtros", use_container_width=True):
    st.session_state["_reset"] = True
    st.rerun()

if d.empty:
    st.warning("No hay aplicaciones con estos filtros.")
    st.stop()

medidas = V["medidas"]
anio_act = int(d["Año"].max())


def uno_o_varios(serie, plural):
    u = serie.dropna().unique()
    return str(u[0]) if len(u) == 1 else f"{len(u)} {plural}"


# ======================= título + producto + badge =======================
prods = sorted(d["Producto"].dropna().unique())
filas_prod = "".join(f"<tr><td><b>{p}</b></td><td>{UNIDADES.get(p, '')}</td></tr>" for p in prods)
abre = uno_o_varios(d["Abrev. Variedad"], "var.")
lote_b = uno_o_varios(d["Lote corto"], "lotes")
t1, t2, t3 = st.columns([3.2, 1.6, 1.6])
t1.markdown(f"<div class='titulo'><div class='ico'>🍇</div><h2>{V['titulo']}</h2></div>", unsafe_allow_html=True)
t2.markdown(f"<table class='prod'><tr><th>Producto</th><th>Unidad</th></tr>{filas_prod}</table>", unsafe_allow_html=True)
t3.markdown(f"<div class='badge'><div class='a'>{abre}</div><div class='b'>{lote_b}</div></div>", unsafe_allow_html=True)

# ======================= tarjetas (con comparativo vs año anterior) =======================
def delta_html(col):
    """Promedio campaña actual vs anterior en las mismas aplicaciones y lotes."""
    act = d[d["Año"] == anio_act]
    ant = dv[(dv["Año"] == anio_act - 1) & dv["Lote ID (plataforma)"].str.split(".").str[:2].str.join(".").isin(
        act["Lote ID (plataforma)"].str.split(".").str[:2].str.join(".")) & dv["N° Aplicación"].isin(act["N° Aplicación"])]
    a, b = act[col].mean(), ant[col].mean()
    if pd.isna(a) or pd.isna(b) or b == 0:
        return ""
    p = (a - b) / b
    cls, fl = ("up", "▲") if p >= 0 else ("down", "▼")
    return f"<div class='d {cls}'>{fl} {p:+.1%} vs {anio_act - 1}</div>"


cards = [("Fundo", uno_o_varios(d["Fundo"], "fundos"), ""),
         ("Variedad", uno_o_varios(d["Variedad"], "variedades"), ""),
         ("Campaña actual", f"{anio_act}", ""),
         ("Último registro", f"{d['Fecha Aplicación'].max():%d/%m/%Y}", "")]
for nom, (col, f) in medidas.items():
    v = d[d["Año"] == anio_act][col].mean()
    cards.append((f"{nom} prom. {anio_act}", "-" if pd.isna(v) else f.format(v), delta_html(col)))
st.markdown("<div class='cards'>" + "".join(
    f"<div class='card'><div class='l'>{l}</div><div class='v'>{v}</div>{dl}</div>" for l, v, dl in cards) + "</div>",
    unsafe_allow_html=True)


# ======================= tabla estilo Power BI =======================
def tabla_html(data):
    cols_m = list(medidas.items())
    head = ["Lote", "Año", "N° Aplicación", "Fecha Aplicación", "Producto", "Modo Aplicación", "DDC"] + \
           [n for n, _ in cols_m] + ["Dosis Activo", "Mojamiento (lts/ha)"]
    h = "<table class='ap'><tr>" + "".join(f"<th>{x}</th>" for x in head) + "</tr>"
    data = data.sort_values(["Lote ID (plataforma)", "Año", "N° Aplicación"], ascending=[True, False, True])
    for lote, gl in data.groupby("Lote ID (plataforma)", sort=False):
        first_l = True
        for anio, ga in gl.groupby("Año", sort=False):
            first_a = True
            for _, r in ga.iterrows():
                h += "<tr>"
                if first_l:
                    h += f"<td class='g' rowspan='{len(gl)}'>{r['Lote / Cuartel']}<br><small>{r['Abrev. Variedad']}</small></td>"
                    first_l = False
                if first_a:
                    h += f"<td class='g' rowspan='{len(ga)}'>{anio}</td>"
                    first_a = False
                ddc = "-" if pd.isna(r["DDC Aplicación"]) else int(r["DDC Aplicación"])
                h += (f"<td>{r['Aplicación']}</td><td>{r['Fecha Aplicación']:%d %b}</td><td>{r['Producto']}</td>"
                      f"<td>{r['Modo Aplicación']}</td><td class='ddc'>{ddc}</td>")
                for _, (col, f) in cols_m:
                    h += f"<td class='med'>{'-' if pd.isna(r[col]) else f.format(r[col])}</td>"
                h += f"<td>{r['Dosis Activo (gr)']:.2f}</td><td>{r['Mojamiento (lts/ha)']:.0f}</td></tr>"
    return h + "</table>"


def barras(data, col, f, nom, alto=430):
    """Barras agrupadas Año -> Aplicación con etiquetas (como el Power BI)."""
    g = (data.groupby(["Año", "N° Aplicación", "Aplicación"], as_index=False)[col].mean()
             .dropna().sort_values(["Año", "N° Aplicación"]))
    fig = go.Figure()
    for anio, ga in g.groupby("Año"):
        fig.add_bar(x=[[str(anio)] * len(ga), ga["Aplicación"]], y=ga[col], name=str(anio),
                    marker_color=color_anio.get(anio, ROJO),
                    text=[f.format(v) for v in ga[col]], textposition="outside",
                    textfont=dict(color=ROJO_OSC, size=13, family="Arial Black"))
    fig.update_layout(height=alto, margin=dict(l=10, r=10, t=40, b=10), showlegend=False, plot_bgcolor="white",
                      title=dict(text=nom, x=.5, font=dict(size=14)), bargap=.25,
                      yaxis=dict(gridcolor="#eee", tickformat=".0%" if "%" in f else None,
                                 range=[0, g[col].max() * 1.18 if len(g) else 1]))
    return fig


st.write("")
if len(medidas) == 1:
    nom, (col, f) = next(iter(medidas.items()))
    L, R = st.columns([1.25, 1])
    with L:
        st.markdown(f"<div class='sec'>{V['titulo'].title()}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='tabla-wrap'>{tabla_html(d)}</div>", unsafe_allow_html=True)
    with R:
        st.markdown(f"<div class='sec'>Tamaño {nom}</div>", unsafe_allow_html=True)
        st.plotly_chart(barras(d, col, f, ""), use_container_width=True)
else:
    st.markdown(f"<div class='sec'>{V['titulo'].title()}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='tabla-wrap'>{tabla_html(d)}</div>", unsafe_allow_html=True)
    cols = st.columns(len(medidas))
    for c, (nom, (col, f)) in zip(cols, medidas.items()):
        with c:
            st.markdown(f"<div class='sec'>{nom}</div>", unsafe_allow_html=True)
            st.plotly_chart(barras(d, col, f, "", alto=380), use_container_width=True)

# ======================= comparativo por año =======================
st.markdown("<div class='sec' style='margin-top:18px'>📊 Comparativo por campaña</div>", unsafe_allow_html=True)
nom_c = st.radio("Medida", list(medidas.keys()), horizontal=True, label_visibility="collapsed") \
    if len(medidas) > 1 else next(iter(medidas))
col_c, f_c = medidas[nom_c]
k1, k2 = st.columns([1, 1.2])

with k1:  # matriz aplicación x año con variación
    piv = d.pivot_table(index="N° Aplicación", columns="Año", values=col_c, aggfunc="mean").sort_index()
    ddc = d.pivot_table(index="N° Aplicación", columns="Año", values="DDC Aplicación", aggfunc="mean").sort_index()
    filas = []
    ys = list(piv.columns)
    for n in piv.index:
        fila = {"Aplicación": APP_TXT.get(n, str(n))}
        for y in ys:
            v = piv.loc[n, y]
            dd = ddc.loc[n, y] if n in ddc.index and y in ddc.columns else None
            fila[str(y)] = "-" if pd.isna(v) else f"{f_c.format(v)}  (DDC {dd:.0f})"
        if len(ys) >= 2 and pd.notna(piv.loc[n, ys[-1]]) and pd.notna(piv.loc[n, ys[-2]]) and piv.loc[n, ys[-2]]:
            p = piv.loc[n, ys[-1]] / piv.loc[n, ys[-2]] - 1
            fila[f"Δ {ys[-1]} vs {ys[-2]}"] = f"{'▲' if p >= 0 else '▼'} {p:+.1%}"
        filas.append(fila)
    st.markdown(f"**{nom_c} promedio por aplicación y campaña**")
    st.dataframe(pd.DataFrame(filas), hide_index=True, use_container_width=True)
    res = (d.groupby("Año").agg(Lotes=("Lote ID (plataforma)", "nunique"), Aplicaciones=(col_c, "size"),
                                 DDC_prom=("DDC Aplicación", "mean"), Promedio=(col_c, "mean"))
             .reset_index().sort_values("Año", ascending=False))
    res["DDC_prom"] = res["DDC_prom"].round(0)
    res["Promedio"] = res["Promedio"].map(lambda v: "-" if pd.isna(v) else f_c.format(v))
    st.dataframe(res.rename(columns={"DDC_prom": "DDC prom."}), hide_index=True, use_container_width=True)

with k2:  # curva medida vs DDC por campaña
    fig = go.Figure()
    for anio, ga in d.dropna(subset=[col_c, "DDC Aplicación"]).groupby("Año"):
        g = ga.groupby("N° Aplicación").agg(ddc=("DDC Aplicación", "mean"), v=(col_c, "mean")).reset_index()
        fig.add_scatter(x=ga["DDC Aplicación"], y=ga[col_c], mode="markers", name=f"{anio} (cuarteles)",
                        marker=dict(color=color_anio.get(anio), size=7, opacity=.35), showlegend=False,
                        hovertext=ga["Lote ID (plataforma)"] + " · " + ga["Aplicación"])
        fig.add_scatter(x=g["ddc"], y=g["v"], mode="lines+markers+text", name=str(anio),
                        line=dict(color=color_anio.get(anio), width=3), marker=dict(size=10),
                        text=[APP_TXT.get(n, n) for n in g["N° Aplicación"]], textposition="top center")
    fig.update_layout(height=430, plot_bgcolor="white", margin=dict(l=10, r=10, t=40, b=10),
                      title=dict(text=f"{nom_c} vs DDC a la aplicación (línea = promedio por aplicación)",
                                 x=.5, font=dict(size=14)),
                      xaxis=dict(title="DDC", gridcolor="#eee"),
                      yaxis=dict(title=nom_c, gridcolor="#eee", tickformat=".0%" if "%" in f_c else None),
                      legend=dict(orientation="h", y=-.15))
    st.plotly_chart(fig, use_container_width=True)

# ======================= detalle =======================
with st.expander("🔎 Ver detalle de cálculo (evaluación usada, crecimiento diario, fuente, foto)"):
    base = ["Campaña", "Fundo", "Variedad", "Lote ID (plataforma)", "N° Aplicación", "Fecha Aplicación",
            "Fecha Cianamida (BD)", "DDC Aplicación", "Producto", "Dosis Activo (gr)", "Modo Aplicación",
            "Mojamiento (lts/ha)"]
    extra = []
    for nom, (col, _) in medidas.items():
        pref = "Hombros" if nom.startswith("%") else nom.split()[0]
        extra += [col] + [c for c in d.columns if c.startswith(f"{pref} - ")]
    det = d[base + extra + ["Foto", "Observación/ Comentario"]].sort_values(
        ["Campaña", "Lote ID (plataforma)", "N° Aplicación"])
    st.dataframe(det, use_container_width=True, hide_index=True,
                 column_config={"Foto": st.column_config.LinkColumn("Foto", display_text="Ver"),
                                "Fecha Aplicación": st.column_config.DateColumn(format="DD/MM/YYYY"),
                                "Fecha Cianamida (BD)": st.column_config.DateColumn(format="DD/MM/YYYY")})
    st.download_button("⬇️ Descargar (CSV)", det.to_csv(index=False).encode("utf-8-sig"),
                       file_name="giberelico_filtrado.csv", mime="text/csv")
    st.caption("Medida a la fecha de aplicación = evaluación más cercana ± (días × crecimiento diario). "
               "Fuente 'Histórico Excel' = sin evaluaciones en la base para ese cuartel/campaña.")
