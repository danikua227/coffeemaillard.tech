import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.linear_model import LinearRegression
import time
import json
import io
import base64
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics import renderPDF
import plotly.io as pio
import tempfile
import os

st.set_page_config(
    page_title="CoffeeMaillard Tech",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Share+Tech+Mono&family=Exo+2:wght@300;400;600;800&display=swap');

* { font-family: 'Exo 2', sans-serif; }

/* Fondo principal blanco cálido */
.main { background-color: #faf8f5; }
.stApp { background: linear-gradient(135deg, #faf8f5 0%, #f5f0ea 50%, #faf8f5 100%); }

/* Sidebar claro */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #f5f0ea 100%);
    border-right: 2px solid #e8d5c0;
}

h1, h2, h3, h4 {
    font-family: 'Rajdhani', sans-serif !important;
    letter-spacing: 2px;
    color: #3d1f0a !important;
}

/* Botones */
.stButton>button {
    background: linear-gradient(135deg, #8B4513 0%, #a0522d 100%);
    color: #ffffff;
    border-radius: 6px;
    height: 3em;
    border: none;
    font-size: 14px;
    font-weight: 700;
    font-family: 'Rajdhani', sans-serif;
    letter-spacing: 2px;
    text-transform: uppercase;
    transition: all 0.3s;
    width: 100%;
    box-shadow: 0 2px 8px rgba(139,69,19,0.25);
}
.stButton>button:hover {
    background: linear-gradient(135deg, #a0522d 0%, #c0622d 100%);
    box-shadow: 0 4px 16px rgba(139,69,19,0.35);
    transform: translateY(-1px);
}

/* KPI Box — claro con acento café */
.kpi-box {
    background: #ffffff;
    border: 1px solid #e8d5c0;
    border-left: 4px solid #8B4513;
    border-radius: 8px;
    padding: 18px 20px;
    margin: 6px 0;
    box-shadow: 0 2px 10px rgba(139,69,19,0.08);
    transition: box-shadow 0.2s;
}
.kpi-box:hover {
    box-shadow: 0 4px 18px rgba(139,69,19,0.16);
}
.kpi-title {
    font-family: 'Share Tech Mono', monospace;
    color: #8a6a50;
    font-size: 11px;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.kpi-value {
    font-family: 'Rajdhani', sans-serif;
    color: #5c2d0a;
    font-size: 30px;
    font-weight: 700;
    letter-spacing: 1px;
    line-height: 1;
}
.kpi-unit {
    font-family: 'Share Tech Mono', monospace;
    color: #8B4513;
    font-size: 13px;
}
.kpi-delta {
    font-family: 'Share Tech Mono', monospace;
    font-size: 11px;
    color: #2e7d32;
    margin-top: 4px;
}

/* Panel */
.panel-industrial {
    background: #ffffff;
    border: 1px solid #e8d5c0;
    border-radius: 8px;
    padding: 24px;
    margin: 10px 0;
    box-shadow: 0 2px 12px rgba(139,69,19,0.08);
}

/* Section header */
.section-header {
    font-family: 'Rajdhani', sans-serif;
    color: #5c2d0a;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    padding: 8px 0;
    border-bottom: 2px solid #e8d5c0;
    margin-bottom: 16px;
}

/* History card */
.history-card {
    background: #ffffff;
    border: 1px solid #e8d5c0;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 8px 0;
    transition: all 0.2s;
}
.history-card:hover {
    border-color: #8B4513;
    box-shadow: 0 2px 12px rgba(139,69,19,0.15);
}

/* Sensorial tag */
.sensorial-tag {
    display: inline-block;
    background: #fdf0e6;
    border: 1px solid #c8845a;
    border-radius: 20px;
    padding: 4px 14px;
    font-family: 'Share Tech Mono', monospace;
    font-size: 11px;
    color: #7a3010;
    letter-spacing: 2px;
    margin: 4px;
}

/* Fase badge */
.fase-badge {
    display: inline-block;
    padding: 6px 20px;
    border-radius: 20px;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    letter-spacing: 2px;
    font-size: 14px;
}

/* Override streamlit labels */
.stSelectbox label, .stSlider label, .stRadio label {
    color: #7a5a3a !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
}

.stMetric {
    background: #ffffff !important;
    border: 1px solid #e8d5c0 !important;
    border-radius: 8px !important;
    padding: 12px !important;
    box-shadow: 0 1px 6px rgba(139,69,19,0.08) !important;
}

div[data-testid="stMetricValue"] {
    color: #5c2d0a !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricLabel"] {
    color: #8a6a50 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 2px !important;
}

/* Expander */
.streamlit-expanderHeader {
    background: #fdf8f3 !important;
    border: 1px solid #e8d5c0 !important;
    color: #5c2d0a !important;
    font-family: 'Rajdhani', sans-serif !important;
    border-radius: 6px !important;
}

/* Mono readout — claro */
.mono-readout {
    font-family: 'Share Tech Mono', monospace;
    color: #3d5a3a;
    font-size: 13px;
    background: #f0f7f0;
    padding: 12px 16px;
    border-radius: 6px;
    border: 1px solid #b8d5b8;
    margin: 6px 0;
    letter-spacing: 1px;
    line-height: 1.8;
}

/* Separador */
hr { border-color: #e8d5c0 !important; }

/* Fase log box — fondo claro */
.fase-log-box {
    background: #fdf8f3;
    border: 1px solid #e8d5c0;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 6px 0;
    font-family: 'Share Tech Mono', monospace;
    font-size: 12px;
    line-height: 1.9;
}

/* Tooltip de botón */
.btn-tooltip {
    font-family: 'Share Tech Mono', monospace;
    font-size: 10px;
    color: #8a6a50;
    letter-spacing: 1px;
    margin-top: 2px;
    text-align: center;
}

</style>
""", unsafe_allow_html=True)

if "historial_perfiles" not in st.session_state:
    st.session_state.historial_perfiles = []

if "perfil_preguardado" not in st.session_state:
    st.session_state.perfil_preguardado = None

if "simulacion_finalizada" not in st.session_state:
    st.session_state.simulacion_finalizada = False

if "resultado_simulacion" not in st.session_state:
    st.session_state.resultado_simulacion = None

if "perfil_sensorial" not in st.session_state:
    st.session_state.perfil_sensorial = None

def parametros_base(tostion, peso=250, perfil_sabor=None):
    factor_peso = peso / 250.0
    factor_extra_temp = (factor_peso - 1) * 8
    factor_extra_tiempo = (factor_peso - 1) * 2

    perfiles_sabor_mod = {
        "Frutal":        {"temp": -5,  "hum": +1,   "pres": -0.3, "tiempo": -1},
        "Achocolatado":  {"temp": +5,  "hum": -0.5, "pres": +0.4, "tiempo": +1},
        "Cítrico":       {"temp": -8,  "hum": +1.5, "pres": -0.5, "tiempo": -2},
        "Acaramelado":   {"temp": +3,  "hum": -1,   "pres": +0.3, "tiempo": +0},
        "Floral":        {"temp": -10, "hum": +2,   "pres": -0.6, "tiempo": -1},
    }

    bases = {
        "Clara":  (175, 12.5, 4.8, 9),
        "Media":  (200, 11.0, 5.5, 11),
        "Fuerte": (225, 9.5,  6.3, 13),
    }

    temp, hum, pres, tiempo = bases[tostion]

    temp   += factor_extra_temp
    tiempo += factor_extra_tiempo

    if perfil_sabor and perfil_sabor in perfiles_sabor_mod:
        mod = perfiles_sabor_mod[perfil_sabor]
        temp   += mod["temp"]
        hum    += mod["hum"]
        pres   += mod["pres"]
        tiempo += mod["tiempo"]

    return round(temp, 1), round(hum, 2), round(pres, 2), round(max(6, tiempo), 1)


def simular_avanzado(temp, hum, pres, tiempo_total, peso, cafe, tostion):
    tiempos = np.linspace(0, tiempo_total, int(tiempo_total * 10) + 1)

    factor_peso   = peso / 250.0
    factor_temp   = temp / 200.0
    factor_pres   = pres / 5.5
    factor_tiempo = tiempo_total / 11.0

    cafe_params = {
        "Caturra": {"densidad": 1.0,  "humedad_init": 1.0,  "maillard_k": 0.40},
        "Caturro": {"densidad": 1.0,  "humedad_init": 1.0,  "maillard_k": 0.40},
        "Castillo":{"densidad": 1.05, "humedad_init": 1.02, "maillard_k": 0.38},
    }

    cp = cafe_params.get(cafe, cafe_params["Caturro"])

    temp_data  = []
    hum_data   = []
    pres_data  = []
    comp_data  = []
    color_data = []

    for t in tiempos:
        t_norm = t / tiempo_total

        temp_t = temp * (1 / (1 + np.exp(-8 * (t_norm - 0.4)))) * factor_peso * cp["densidad"]
        temp_t = min(temp_t, temp * 1.08)

        hum_t = hum * cp["humedad_init"] * np.exp(-3.2 * factor_temp * t_norm)
        hum_t = max(hum_t, 0.1)

        pres_t = 1.0 + (pres - 1.0) * factor_pres * (t_norm ** 0.7) * (1 + 0.03 * factor_peso)
        pres_t = min(pres_t, pres * 1.05)

        k_maillard = cp["maillard_k"] * factor_temp * (1 + 0.1 * factor_pres)
        comp_t = 1 - np.exp(-k_maillard * t * (temp_t / temp))

        color_t = 80 - 55 * comp_t * factor_temp

        temp_data.append(round(temp_t, 2))
        hum_data.append(round(hum_t, 3))
        pres_data.append(round(pres_t, 3))
        comp_data.append(round(comp_t, 4))
        color_data.append(round(color_t, 1))

    return tiempos, temp_data, hum_data, pres_data, comp_data, color_data


def ia_recomendar_parametros(cafe, perfil, peso, tostion_base="Media"):
    datos_entrenamiento = {
        "Caturro":  {"Frutal": (178, 4.9, 10), "Achocolatado": (205, 5.8, 12), "Cítrico": (172, 4.5, 9),  "Acaramelado": (210, 6.0, 12), "Floral": (168, 4.3, 9)},
        "Castillo": {"Frutal": (182, 5.1, 10), "Achocolatado": (208, 5.9, 12), "Cítrico": (175, 4.7, 9),  "Acaramelado": (212, 6.1, 13), "Floral": (170, 4.4, 9)},
    }

    base = datos_entrenamiento.get(cafe, datos_entrenamiento["Caturro"])
    temp_b, pres_b, tiempo_b = base.get(perfil, (200, 5.5, 11))

    X_train = np.array([[50, temp_b-10], [150, temp_b-5], [250, temp_b],
                         [350, temp_b+3], [500, temp_b+7]])
    y_temp  = np.array([temp_b-8, temp_b-4, temp_b, temp_b+3, temp_b+6])
    y_pres  = np.array([pres_b-0.4, pres_b-0.2, pres_b, pres_b+0.2, pres_b+0.4])
    y_tiem  = np.array([tiempo_b-2, tiempo_b-1, tiempo_b, tiempo_b+1, tiempo_b+2])

    modelo_t = LinearRegression().fit(X_train, y_temp)
    modelo_p = LinearRegression().fit(X_train, y_pres)
    modelo_ti= LinearRegression().fit(X_train, y_tiem)

    X_pred = np.array([[peso, temp_b]])
    temp_r  = float(modelo_t.predict(X_pred)[0])
    pres_r  = float(modelo_p.predict(X_pred)[0])
    tiem_r  = float(modelo_ti.predict(X_pred)[0])

    hum_b = 11.5
    hum_mod = {"Frutal": 1.0, "Achocolatado": -0.5, "Cítrico": 1.2, "Acaramelado": -0.8, "Floral": 1.4}
    hum_r = hum_b + hum_mod.get(perfil, 0)

    return round(temp_r, 1), round(hum_r, 2), round(pres_r, 2), round(max(7, tiem_r), 1)

def generar_perfil_sensorial(comp_final, temp_max, tiempo_total, perfil_deseado, cafe, peso):
    factor_maillard = comp_final
    factor_temp = temp_max / 225.0
    factor_tiempo = tiempo_total / 12.0
    factor_peso = peso / 250.0

    perfiles_base = {
        "Frutal":       {"Aroma": 88, "Cuerpo": 70, "Acidez": 90, "Dulzor": 80, "Balance": 82, "Amargor": 45},
        "Achocolatado": {"Aroma": 82, "Cuerpo": 90, "Acidez": 55, "Dulzor": 85, "Balance": 88, "Amargor": 72},
        "Cítrico":      {"Aroma": 92, "Cuerpo": 62, "Acidez": 95, "Dulzor": 72, "Balance": 78, "Amargor": 38},
        "Acaramelado":  {"Aroma": 85, "Cuerpo": 88, "Acidez": 60, "Dulzor": 92, "Balance": 86, "Amargor": 68},
        "Floral":       {"Aroma": 95, "Cuerpo": 58, "Acidez": 85, "Dulzor": 78, "Balance": 80, "Amargor": 35},
    }

    base = perfiles_base.get(perfil_deseado, perfiles_base["Achocolatado"])

    sensorial = {}
    for attr, val in base.items():
        ajuste = 0
        if attr == "Amargor":
            ajuste = (factor_maillard * 15 + factor_temp * 10) - 12
        elif attr == "Acidez":
            ajuste = -(factor_temp - 1) * 12
        elif attr == "Cuerpo":
            ajuste = (factor_peso - 1) * 8 + factor_maillard * 5
        elif attr == "Aroma":
            ajuste = factor_maillard * 8 - (factor_tiempo - 1) * 5
        elif attr == "Dulzor":
            ajuste = -(factor_temp - 1) * 8
        elif attr == "Balance":
            ajuste = factor_maillard * 5

        sensorial[attr] = min(100, max(10, val + ajuste))

    notas = []
    if sensorial["Acidez"] > 80: notas.append("Maracuyá")
    if sensorial["Acidez"] > 70: notas.append("Naranja")
    if sensorial["Dulzor"] > 85: notas.append("Panela")
    if sensorial["Dulzor"] > 75: notas.append("Caramelo")
    if sensorial["Aroma"] > 85: notas.append("Jazmín")
    if sensorial["Cuerpo"] > 85: notas.append("Chocolate oscuro")
    if sensorial["Amargor"] > 65: notas.append("Cacao")
    if comp_final > 0.75: notas.append("Nuez tostada")
    if factor_temp < 0.95: notas.append("Flores blancas")

    return sensorial, notas

def generar_mapa_termico(tiempos, temp_data, tiempo_total):
    n_tiempo = min(40, len(tiempos))
    n_zona = 12

    indices = np.linspace(0, len(tiempos)-1, n_tiempo, dtype=int)
    tiempos_r = np.array(tiempos)[indices]
    temp_r = np.array(temp_data)[indices]

    matriz = np.zeros((n_zona, n_tiempo))
    for j, (t, temp) in enumerate(zip(tiempos_r, temp_r)):
        for i in range(n_zona):
            factor_radial = 1.0 - 0.18 * abs(i - n_zona//2) / (n_zona//2)
            ruido = np.random.normal(0, 0.8)
            matriz[i, j] = temp * factor_radial + ruido

    return tiempos_r, matriz, n_zona

def guardar_perfil_historial(nombre, cafe, tostion, peso, temp, hum, pres, tiempo, perfil_sabor, sensorial=None, notas=None):
    perfil = {
        "id": len(st.session_state.historial_perfiles) + 1,
        "nombre": nombre,
        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "cafe": cafe,
        "tostion": tostion,
        "peso": peso,
        "temp": temp,
        "hum": hum,
        "pres": pres,
        "tiempo": tiempo,
        "perfil_sabor": perfil_sabor,
        "sensorial": sensorial,
        "notas": notas,
    }
    st.session_state.historial_perfiles.append(perfil)
    return perfil

def fig_to_image_bytes(fig):
    """Convierte una figura Plotly a bytes PNG para incluir en el PDF."""
    try:
        img_bytes = pio.to_image(fig, format="png", width=700, height=350, scale=2)
        return img_bytes
    except Exception:
        return None

def generar_pdf_perfil(perfil_data, tiempos, temp_data, hum_data, pres_data, comp_data, sensorial, notas, fig_sim=None, fig_radar=None):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             rightMargin=40, leftMargin=40,
                             topMargin=40, bottomMargin=40)

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=colors.HexColor('#8B4513'),
        spaceAfter=6,
        fontName='Helvetica-Bold',
    )
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=colors.HexColor('#5a3010'),
        borderPad=4,
        spaceAfter=6,
        fontName='Helvetica-Bold',
    )
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#333333'),
        spaceAfter=4,
    )
    mono_style = ParagraphStyle(
        'Mono',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#2a5a3a'),
        fontName='Courier',
        spaceAfter=3,
    )
    story = []

    story.append(Paragraph(" CoffeeMaillard Tech", title_style))
    story.append(Paragraph("REPORTE DE PERFIL DE TOSTIÓN", header_style))
    story.append(Spacer(1, 12))

    fecha_str = datetime.now().strftime("%d de %B de %Y — %H:%M")
    story.append(Paragraph(f"Generado: {fecha_str}", body_style))
    story.append(Spacer(1, 20))

    story.append(Paragraph("PARÁMETROS DEL PERFIL", header_style))

    param_data = [
        ["PARÁMETRO", "VALOR"],
        ["Nombre del perfil", perfil_data.get("nombre", "N/A")],
        ["Variedad de café", perfil_data.get("cafe", "N/A")],
        ["Tipo de tostión", perfil_data.get("tostion", "N/A")],
        ["Perfil de sabor", perfil_data.get("perfil_sabor", "N/A")],
        ["Peso del café", f"{perfil_data.get('peso', 0)} g"],
        ["Temperatura objetivo", f"{perfil_data.get('temp', 0)} °C"],
        ["Humedad inicial", f"{perfil_data.get('hum', 0)} %"],
        ["Presión de trabajo", f"{perfil_data.get('pres', 0)} atm"],
        ["Tiempo de tostión", f"{perfil_data.get('tiempo', 0)} min"],
    ]

    t_params = Table(param_data, colWidths=[200, 250])
    t_params.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8B4513')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fdf6ec')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#fdf6ec'), colors.HexColor('#f5e8d5')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#c8a080')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_params)
    story.append(Spacer(1, 16))

    # ---- GRÁFICAS DE SIMULACIÓN ----
    if fig_sim is not None:
        story.append(Paragraph("CURVAS DE TOSTIÓN", header_style))
        img_bytes = fig_to_image_bytes(fig_sim)
        if img_bytes:
            img_buf = io.BytesIO(img_bytes)
            rl_img = RLImage(img_buf, width=5.5*inch, height=2.8*inch)
            story.append(rl_img)
            story.append(Spacer(1, 12))

    story.append(Paragraph("TABLA DE CURVA DE TOSTIÓN", header_style))

    if tiempos is not None and len(tiempos) > 0:
        curva_data = [["Tiempo (min)", "Temperatura (°C)", "Humedad (%)", "Presión (atm)", "Maillard (%)"]]
        step = max(1, len(tiempos) // 15)
        for i in range(0, len(tiempos), step):
            curva_data.append([
                f"{tiempos[i]:.1f}",
                f"{temp_data[i]:.1f}",
                f"{hum_data[i]:.2f}",
                f"{pres_data[i]:.2f}",
                f"{comp_data[i]*100:.1f}",
            ])

        t_curva = Table(curva_data, colWidths=[80, 95, 80, 85, 90])
        t_curva.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#5a3010')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTNAME', (0, 1), (-1, -1), 'Courier'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#fdf6ec'), colors.white]),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#c8a080')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(t_curva)
    story.append(Spacer(1, 16))

    # ---- PERFIL SENSORIAL ----
    story.append(PageBreak())
    story.append(Paragraph("PERFIL SENSORIAL", header_style))

    # Gráfica radar si viene
    if fig_radar is not None:
        img_bytes_r = fig_to_image_bytes(fig_radar)
        if img_bytes_r:
            img_buf_r = io.BytesIO(img_bytes_r)
            rl_img_r = RLImage(img_buf_r, width=3.5*inch, height=3.5*inch)
            story.append(rl_img_r)
            story.append(Spacer(1, 12))

    if sensorial:
        sens_data = [["ATRIBUTO", "PUNTUACIÓN", "CALIFICACIÓN"]]
        for attr, val in sensorial.items():
            if val >= 85:
                cal = "EXCELENTE"
            elif val >= 70:
                cal = "BUENO"
            elif val >= 55:
                cal = "REGULAR"
            else:
                cal = "BAJO"
            sens_data.append([attr, f"{val:.0f} / 100", cal])

        t_sens = Table(sens_data, colWidths=[150, 130, 150])
        t_sens.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8B4513')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#fdf6ec'), colors.HexColor('#f0e0cc')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#c8a080')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(t_sens)
        story.append(Spacer(1, 12))

    if notas:
        story.append(Paragraph("NOTAS DE CATA", header_style))
        notas_text = " · ".join(notas)
        story.append(Paragraph(notas_text, body_style))
        story.append(Spacer(1, 12))

    story.append(Paragraph("INDICADORES CLAVE DE TOSTIÓN", header_style))

    if comp_data:
        kpi_data = [
            ["KPI", "VALOR", "REFERENCIA"],
            ["Compuestos Maillard",   f"{comp_data[-1]*100:.1f} %",       "> 70% óptimo"],
            ["Temperatura máxima",    f"{max(temp_data):.1f} °C",          f"Objetivo: {perfil_data.get('temp',0)} °C"],
            ["Humedad final",         f"{min(hum_data):.2f} %",            "< 2% ideal"],
            ["Tiempo total",          f"{perfil_data.get('tiempo',0)} min", ""],
            ["Color L* estimado",     "34 (Medio oscuro)",                  "L* 28-45"],
        ]

        t_kpi = Table(kpi_data, colWidths=[160, 130, 150])
        t_kpi.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#5a3010')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Courier'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#fdf6ec'), colors.white]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#c8a080')),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(t_kpi)

    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Reporte generado automáticamente por CoffeeMaillard Tech v2.0 · Software Industrial de Tostión Inteligente",
        ParagraphStyle('footer', parent=styles['Normal'], fontSize=8, textColor=colors.gray)
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer

with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 16px 0;">
        <div style="font-family:'Rajdhani',sans-serif; font-size:24px; font-weight:700;
                    color:#5c2d0a; letter-spacing:4px;"> COFFEE</div>
        <div style="font-family:'Rajdhani',sans-serif; font-size:24px; font-weight:700;
                    color:#8B4513; letter-spacing:4px;">MAILLARD</div>
        <div style="font-family:'Share Tech Mono',monospace; font-size:10px;
                    color:#a0825a; letter-spacing:3px; margin-top:2px;">TECH v2.0</div>
        <div style="height:2px; background:linear-gradient(90deg,transparent,#c8845a,transparent); margin:12px 0;"></div>
    </div>
    """, unsafe_allow_html=True)

    pagina = st.radio(
        "MÓDULOS",
        [" Introducción", " Simulador", " Historial de Perfiles"],
        label_visibility="visible"
    )

    st.markdown("""
    <div style="font-family:'Rajdhani',sans-serif; color:#5c2d0a; font-size:13px;
                letter-spacing:3px; font-weight:700; margin: 12px 0 6px;">
         COFFEE ASSISTANT
    </div>
    """, unsafe_allow_html=True)

    pregunta = st.selectbox(
        "CONSULTA",
        ["¿Qué es la reacción de Maillard?",
         "¿Cómo funciona la IA?",
         "¿Qué hace el simulador?",
         "¿Qué perfil me conviene?",
         "¿Qué significa la eficiencia térmica?",
         "¿Cómo interpretar el mapa térmico?"],
        label_visibility="collapsed"
    )

    respuestas = {
        "¿Qué es la reacción de Maillard?":
            "Reacción química entre aminoácidos y azúcares que ocurre entre 140-165°C. Genera aromas, sabores y el color café del grano tostado.",
        "¿Cómo funciona la IA?":
            "El modelo de regresión multivariada analiza variedad, peso y perfil deseado para calcular temperatura, humedad, presión y tiempo óptimos.",
        "¿Qué hace el simulador?":
            "Simula dinámicamente el proceso de tostión con ecuaciones físicas reales: transferencia de calor, pérdida de humedad y formación de compuestos Maillard.",
        "¿Qué perfil me conviene?":
            "Castillo + Achocolatado para espresso. Caturro + Cítrico para filtrado. Caturro + Floral para café de especialidad de alta acidez.",
        "¿Qué significa la eficiencia térmica?":
            "Relación entre energía útil transferida al grano vs energía total consumida. > 90% indica proceso optimizado.",
        "¿Cómo interpretar el mapa térmico?":
            "Muestra la distribución de temperatura en el tambor. El centro debe ser más caliente (10-15°C) que los bordes para tostión uniforme.",
    }
    st.info(respuestas.get(pregunta, ""))


if pagina == " Introducción":

    st.markdown("""
    <div style="font-family:'Rajdhani',sans-serif; font-size:36px; font-weight:800;
                color:#5c2d0a; letter-spacing:6px; margin-bottom:4px;">
         COFFEEMAILLARD TECH
    </div>
    <div style="font-family:'Share Tech Mono',monospace; font-size:13px; color:#a0825a;
                letter-spacing:4px; margin-bottom:20px;">
        SOFTWARE INDUSTRIAL DE TOSTIÓN INTELIGENTE v2.0
    </div>
    """, unsafe_allow_html=True)

    try:
        st.image("https://images.unsplash.com/photo-1495474472287-4d71bcdd2085",
                 use_container_width=True)
    except:
        pass

    st.markdown("---")

    with st.expander(" KPIs DEL SISTEMA", expanded=True):
        kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

        kpis = [
            ("EFICIENCIA TÉRMICA", "92", "%", "▲ +2.4% vs referencia"),
            ("PRECISIÓN IA", "95", "%", "▲ +1.1% última calibración"),
            ("CALIDAD PERFIL", "88", "pts", "▲ Óptimo"),
            ("PERFILES ACTIVOS", str(len(st.session_state.historial_perfiles)), "perfiles", "↻ En sesión"),
        ]

        for col, (titulo, valor, unidad, delta) in zip([kpi_col1, kpi_col2, kpi_col3, kpi_col4], kpis):
            with col:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-title">{titulo}</div>
                    <div class="kpi-value">{valor} <span class="kpi-unit">{unidad}</span></div>
                    <div class="kpi-delta">{delta}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    with st.expander(" INDICADORES DETALLADOS", expanded=False):
        col1, col2, col3 = st.columns(3)

        gauges = [
            (col1, 92, "Eficiencia Térmica", "Energía útil / Energía total × 100. > 90% indica proceso optimizado.", "#8B4513"),
            (col2, 95, "Precisión IA", "Comparación entre perfiles reales y predicciones del modelo ML.", "#2e7d32"),
            (col3, 88, "Calidad del Perfil", "Evalúa estabilidad térmica, caramelización y compuestos aromáticos.", "#1565c0"),
        ]

        for col, val, titulo, desc, color in gauges:
            with col:
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=val,
                    title={'text': titulo, 'font': {'size': 14, 'color': '#5c2d0a', 'family': 'Rajdhani'}},
                    number={'font': {'size': 32, 'color': '#5c2d0a', 'family': 'Rajdhani'}},
                    gauge={
                        'axis': {'range': [0, 100], 'tickcolor': '#a0825a', 'tickwidth': 1},
                        'bar': {'color': color},
                        'bgcolor': '#fdf8f3',
                        'borderwidth': 1,
                        'bordercolor': '#e8d5c0',
                        'steps': [
                            {'range': [0, 60], 'color': '#f5ece0'},
                            {'range': [60, 80], 'color': '#eeddc8'},
                            {'range': [80, 100], 'color': '#e8d0b0'},
                        ],
                        'threshold': {'line': {'color': '#8B4513', 'width': 2}, 'thickness': 0.75, 'value': val}
                    }
                ))
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    height=220,
                    margin=dict(t=30, b=10, l=10, r=10)
                )
                st.plotly_chart(fig, use_container_width=True)
                st.markdown(f"""
                <div style="font-family:'Share Tech Mono',monospace; font-size:10px;
                            color:#8a6a50; line-height:1.6; padding:0 4px;">{desc}</div>
                """, unsafe_allow_html=True)

    with st.expander(" ¿QUÉ ES COFFEEMAILLARD TECH?"):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("""
            **CoffeeMaillard Tech** es un software industrial que integra:
            -  Física de transferencia de calor
            -  Inteligencia Artificial (Regresión ML)
            -  Simulación dinámica en tiempo real
            -  Mapa térmico del tambor
            -  Generación de reportes PDF
            """)
        with c2:
            st.markdown("""
            Diseñado para:
            - Tostadores de especialidad
            - Laboratorios de calidad
            - Exportadores certificados
            - Escuelas de barismo
            - Empresas de café de origen
            """)

    with st.expander(" MERCADO OBJETIVO"):
        clientes = pd.DataFrame({
            "Segmento": ["Tostadores", "Cafeterías", "Exportadores", "Baristas/Escuelas"],
            "Demanda": [40, 30, 20, 10]
        })
        fig_pie = px.pie(clientes, values="Demanda", names="Segmento",
                         hole=0.55, color_discrete_sequence=['#8B4513', '#a0522d', '#c68642', '#deb887'])
        fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                               font_color='#5c2d0a', height=280, margin=dict(t=20, b=20))
        st.plotly_chart(fig_pie, use_container_width=True)

    with st.expander(" PLANES Y LICENCIAS"):
        planes = pd.DataFrame({
            "Plan": ["Mensual", "Trimestral", "Empresarial"],
            "Precio": [35, 95, 400],
            "Perfiles": [20, 100, 9999],
            "IA": ["Estándar", "Premium", "Avanzada"]
        })
        fig_bar = px.bar(planes, x="Plan", y="Precio", color="Plan",
                          color_discrete_sequence=['#8B4513', '#c68642', '#e8a050'],
                          title="Comparación de Precios (USD)")
        fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(245,240,234,1)',
                               font_color='#5c2d0a', height=280, showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

        opciones_plan = ["Mensual ($35)", "Trimestral ($90)", "Empresarial ($250)"]
        plan = st.selectbox("SELECCIONAR PLAN", opciones_plan)
        precios = {"Mensual ($35)": 35, "Trimestral ($90)": 90, "Empresarial ($250)": 250}
        total = precios.get(plan, 35)  # fallback seguro
        iva = total * 0.19
        st.markdown(f"""
        <div class="mono-readout">
        > PLAN: {plan}<br>
        > SUBTOTAL: ${total} USD<br>
        > IVA (19%): ${iva:.2f} USD<br>
        > TOTAL: ${total + iva:.2f} USD
        </div>
        """, unsafe_allow_html=True)

        metodo = st.radio("MÉTODO DE PAGO", ["Visa", "Mastercard", "PayPal"], horizontal=True)
        if st.button(f" PROCEDER AL PAGO — {plan}"):
            st.success(f" Pago procesado con {metodo}. Bienvenido a CoffeeMaillard Tech ")

elif pagina == " Simulador":

    st.markdown("""
    <div style="font-family:'Rajdhani',sans-serif; font-size:28px; font-weight:800;
                color:#5c2d0a; letter-spacing:5px; margin-bottom:4px;">
         SIMULADOR INTELIGENTE DE TOSTIÓN
    </div>
    <div style="font-family:'Share Tech Mono',monospace; font-size:11px; color:#a0825a;
                letter-spacing:2px; margin-bottom:16px;">
        Configura los parámetros, ejecuta la simulación y descarga tu perfil de tostión
    </div>
    """, unsafe_allow_html=True)

    modo = st.radio(
        "MODO DE SIMULACIÓN",
        [" Simulación con IA", " Simulación Manual"],
        horizontal=True
    )

    # Descripción del modo seleccionado
    if modo == " Simulación con IA":
        st.markdown("""
        <div style="background:#fdf6ec; border:1px solid #e8d5c0; border-left:3px solid #8B4513;
                    border-radius:6px; padding:10px 16px; margin-bottom:12px;
                    font-family:'Share Tech Mono',monospace; font-size:11px; color:#7a5a3a; line-height:1.8;">
        La IA analiza la variedad de cafe, el peso y el perfil de sabor que quieres
        y calcula automaticamente la temperatura, humedad, presion y tiempo ideales.
        Solo selecciona tus preferencias y deja que el modelo haga el trabajo.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:#fdf6ec; border:1px solid #e8d5c0; border-left:3px solid #8B4513;
                    border-radius:6px; padding:10px 16px; margin-bottom:12px;
                    font-family:'Share Tech Mono',monospace; font-size:11px; color:#7a5a3a; line-height:1.8;">
        Controla tu mismo cada parametro del proceso. Puedes elegir un tipo de tostacion
        predefinido (Clara, Media, Fuerte) o seleccionar Personalizada para ajustar
        temperatura, humedad, presion y tiempo manualmente.
        </div>
        """, unsafe_allow_html=True)

    if modo == " Simulación con IA":

        st.markdown('<div class="section-header"> CONFIGURACIÓN IA</div>', unsafe_allow_html=True)

        col_ia1, col_ia2 = st.columns([1, 1])

        with col_ia1:
            cafe_ia = st.selectbox("VARIEDAD DE CAFÉ", ["Caturro", "Castillo"])
            st.markdown('<div class="btn-tooltip">Elige la variedad de cafe verde que vas a tostar</div>', unsafe_allow_html=True)
            perfil_ia = st.selectbox("PERFIL DESEADO", ["Frutal", "Achocolatado", "Cítrico", "Acaramelado", "Floral"])
            st.markdown('<div class="btn-tooltip">El sabor final que quieres lograr en la taza</div>', unsafe_allow_html=True)
            tostion_ia = st.selectbox("BASE DE TOSTIÓN", ["Clara", "Media", "Fuerte"])
            st.markdown('<div class="btn-tooltip">Intensidad general del tueste: Clara es suave y acida, Fuerte es intensa y amarga</div>', unsafe_allow_html=True)

        with col_ia2:
            peso_ia = st.slider("PESO DEL CAFÉ (g)", 50, 500, 250, step=10)
            st.markdown('<div class="btn-tooltip">Cantidad de cafe verde en gramos que va al tambor</div>', unsafe_allow_html=True)

            st.markdown(f"""
            <div class="mono-readout">
            > VARIEDAD: {cafe_ia}<br>
            > PERFIL: {perfil_ia}<br>
            > TOSTION BASE: {tostion_ia}<br>
            > PESO: {peso_ia} g
            </div>
            """, unsafe_allow_html=True)

        temp_ia, hum_ia, pres_ia, tiempo_ia = ia_recomendar_parametros(cafe_ia, perfil_ia, peso_ia, tostion_ia)

        st.markdown('<div class="section-header"> RECOMENDACIÓN IA</div>', unsafe_allow_html=True)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric(" TEMPERATURA", f"{temp_ia} °C")
        m2.metric(" TIEMPO", f"{tiempo_ia} min")
        m3.metric(" PRESIÓN", f"{pres_ia} atm")
        m4.metric(" HUMEDAD", f"{hum_ia} %")

        perfiles_radar = {
            "Frutal":       [88, 70, 90, 80, 82, 45],
            "Achocolatado": [82, 90, 55, 85, 88, 72],
            "Cítrico":      [92, 62, 95, 72, 78, 38],
            "Acaramelado":  [85, 88, 60, 92, 86, 68],
            "Floral":       [95, 58, 85, 78, 80, 35],
        }
        attrs = ['Aroma', 'Cuerpo', 'Acidez', 'Dulzor', 'Balance', 'Amargor']
        vals = perfiles_radar.get(perfil_ia, [80]*6)

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=vals + [vals[0]], theta=attrs + [attrs[0]],
            fill='toself', name=perfil_ia,
            line=dict(color='#8B4513', width=2),
            fillcolor='rgba(139,69,19,0.2)'
        ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100], gridcolor='#e8d5c0', color='#8a6a50'),
                angularaxis=dict(gridcolor='#e8d5c0', color='#5c2d0a'),
                bgcolor='rgba(253,248,243,1)'
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#5c2d0a',
            title=dict(text=f"Perfil sensorial esperado — {perfil_ia}", font=dict(color='#5c2d0a', family='Rajdhani', size=14)),
            height=340,
            margin=dict(t=50, b=20)
        )

        st.markdown('<div class="section-header">IA COMPARATIVA — PERFILES</div>', unsafe_allow_html=True)

        comp_col1, comp_col2 = st.columns([1, 1])
        with comp_col1:
            st.plotly_chart(fig_radar, use_container_width=True)

        with comp_col2:
            fig_comp = go.Figure()
            colores_comp = ['#8B4513', '#3a9a5c', '#3a6aaa', '#c8a030', '#8a3a8a']
            for idx, (pf, rv) in enumerate(perfiles_radar.items()):
                fig_comp.add_trace(go.Scatterpolar(
                    r=rv + [rv[0]], theta=attrs + [attrs[0]],
                    fill='toself', name=pf,
                    line=dict(color=colores_comp[idx % len(colores_comp)], width=1.5),
                    fillcolor=f'rgba({",".join(str(int(c,16)) for c in [colores_comp[idx%len(colores_comp)][1:3], colores_comp[idx%len(colores_comp)][3:5], colores_comp[idx%len(colores_comp)][5:7]])},0.1)',
                    opacity=0.85
                ))
            fig_comp.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor='#e8d5c0', color='#8a6a50'),
                    angularaxis=dict(gridcolor='#e8d5c0', color='#5c2d0a'),
                    bgcolor='rgba(253,248,243,1)'
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#5c2d0a',
                title=dict(text="Comparativa todos los perfiles", font=dict(color='#5c2d0a', family='Rajdhani', size=14)),
                height=340,
                margin=dict(t=50, b=20),
                legend=dict(bgcolor='rgba(255,255,255,0.9)', bordercolor='#e8d5c0')
            )
            st.plotly_chart(fig_comp, use_container_width=True)

        st.markdown("---")
        st.markdown('<div class="section-header"> PRE-GUARDAR PERFIL IA</div>', unsafe_allow_html=True)

        nombre_perfil_ia = st.text_input("NOMBRE DEL PERFIL", f"{cafe_ia}_{perfil_ia}_{peso_ia}g")

        col_pg1, col_pg2 = st.columns(2)
        with col_pg1:
            if st.button(" PRE-GUARDAR Y PREVISUALIZAR"):
                st.session_state.perfil_preguardado = {
                    "nombre": nombre_perfil_ia,
                    "cafe": cafe_ia,
                    "tostion": tostion_ia,
                    "peso": peso_ia,
                    "temp": temp_ia,
                    "hum": hum_ia,
                    "pres": pres_ia,
                    "tiempo": tiempo_ia,
                    "perfil_sabor": perfil_ia,
                    "modo": "IA"
                }
                st.success(f" Perfil '{nombre_perfil_ia}' preguardado. Aparece en el Simulador Manual para ejecutar.")
            st.markdown('<div class="btn-tooltip">Guarda temporalmente los parametros recomendados por la IA para usarlos luego en el Simulador Manual</div>', unsafe_allow_html=True)

        with col_pg2:
            if st.button(" GUARDAR EN HISTORIAL"):
                guardar_perfil_historial(
                    nombre_perfil_ia, cafe_ia, tostion_ia, peso_ia,
                    temp_ia, hum_ia, pres_ia, tiempo_ia, perfil_ia
                )
                st.success(" Guardado en historial.")
            st.markdown('<div class="btn-tooltip">Registra el perfil en el historial permanente de la sesion sin ejecutar la simulacion</div>', unsafe_allow_html=True)

        if st.session_state.perfil_preguardado:
            pg = st.session_state.perfil_preguardado
            st.markdown(f"""
            <div class="panel-industrial">
            <div class="section-header"> PREVISUALIZACIÓN DEL PERFIL</div>
            <div class="mono-readout">
            > NOMBRE: {pg['nombre']}<br>
            > CAFÉ: {pg['cafe']} | TOSTIÓN: {pg['tostion']} | SABOR: {pg['perfil_sabor']}<br>
            > TEMP: {pg['temp']} °C | TIEMPO: {pg['tiempo']} min<br>
            > PRESIÓN: {pg['pres']} atm | HUMEDAD: {pg['hum']} %<br>
            > PESO: {pg['peso']} g | MODO: {pg['modo']}
            </div>
            </div>
            """, unsafe_allow_html=True)

    if modo == " Simulación Manual":

        st.markdown('<div class="section-header"> PARÁMETROS DE TOSTIÓN</div>', unsafe_allow_html=True)

        if st.session_state.perfil_preguardado:
            pg = st.session_state.perfil_preguardado
            if st.button(f" CARGAR PERFIL PREGUARDADO: {pg['nombre']}"):
                st.info(f"Perfil '{pg['nombre']}' cargado automáticamente abajo.")
            st.markdown('<div class="btn-tooltip">Carga los parametros guardados previamente desde la pestana de Simulacion con IA</div>', unsafe_allow_html=True)

        col_m1, col_m2 = st.columns([1, 1])

        with col_m1:
            cafe = st.selectbox("VARIEDAD", ["Caturro", "Castillo"])
            st.markdown('<div class="btn-tooltip">Variedad de cafe verde que vas a tostar</div>', unsafe_allow_html=True)
            peso = st.slider("PESO (g)", 50, 500, 250, step=10)
            st.markdown('<div class="btn-tooltip">Cantidad en gramos de cafe verde que ingresa al tambor</div>', unsafe_allow_html=True)
            tostion = st.selectbox("TIPO DE TOSTIÓN", ["Clara", "Media", "Fuerte", "Personalizada"])
            st.markdown('<div class="btn-tooltip">Clara: suave y acida | Media: equilibrada | Fuerte: intensa | Personalizada: tu controlas todo</div>', unsafe_allow_html=True)
            perfil_sabor = st.selectbox("PERFIL DE SABOR", ["Frutal", "Achocolatado", "Cítrico", "Acaramelado", "Floral"])
            st.markdown('<div class="btn-tooltip">Caracteristica de sabor predominante que quieres lograr en la taza</div>', unsafe_allow_html=True)

        with col_m2:
            pg = st.session_state.perfil_preguardado

            if tostion == "Personalizada":
                temp = st.slider("TEMPERATURA (°C)", 150, 250, 200)
                st.markdown('<div class="btn-tooltip">Temperatura maxima del tambor. Valores altos generan tuestes mas oscuros y amargos</div>', unsafe_allow_html=True)
                hum = st.slider("HUMEDAD (%)", 8.0, 15.0, 11.0, step=0.1)
                st.markdown('<div class="btn-tooltip">Porcentaje de humedad inicial del grano. Granos mas humedos necesitan mas tiempo de secado</div>', unsafe_allow_html=True)
                pres = st.slider("PRESIÓN (atm)", 1.0, 9.0, 5.5, step=0.1)
                st.markdown('<div class="btn-tooltip">Presion de trabajo en el tambor. Afecta la velocidad de formacion de compuestos Maillard</div>', unsafe_allow_html=True)
                tiempo_total = st.slider("TIEMPO (min)", 5, 20, 11)
                st.markdown('<div class="btn-tooltip">Duracion total del proceso de tostacion en minutos</div>', unsafe_allow_html=True)
            else:
                temp, hum, pres, tiempo_total = parametros_base(tostion, peso, perfil_sabor)

                st.markdown(f"""
                <div class="mono-readout">
                > TEMP CALCULADA: {temp} °C<br>
                > HUMEDAD CALC: {hum} %<br>
                > PRESIÓN CALC: {pres} atm<br>
                > TIEMPO CALC: {tiempo_total} min<br>
                > (ajustado por peso {peso}g y perfil {perfil_sabor})
                </div>
                """, unsafe_allow_html=True)

            barra = (temp - 150) / (250 - 150)
            st.progress(min(1.0, max(0.0, barra)))

            if temp < 185:
                st.warning(" PERFIL SUAVE — Posible subdesarrollo")
            elif temp < 215:
                st.success(" PERFIL ÓPTIMO — Rango industrial")
            else:
                st.error(" RIESGO SOBRE-TOSTIÓN — Reducir temp")

        st.markdown("---")

        nombre_perfil_m = st.text_input("NOMBRE DEL PERFIL", f"{cafe}_{tostion}_{perfil_sabor}_{peso}g")
        st.markdown('<div class="btn-tooltip">Asigna un nombre unico a este perfil para identificarlo en el historial y en el PDF exportado</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col_btns = st.columns(3)
        with col_btns[0]:
            btn_iniciar = st.button(" INICIAR SIMULACIÓN")
            st.markdown('<div class="btn-tooltip">Ejecuta la simulacion fisica del proceso de tostacion con los parametros actuales. Las graficas se actualizan en tiempo real</div>', unsafe_allow_html=True)
        with col_btns[1]:
            btn_preguardar = st.button(" PRE-GUARDAR PERFIL")
            st.markdown('<div class="btn-tooltip">Guarda temporalmente los parametros sin ejecutar la simulacion. Puedes cargarlo de nuevo mas tarde</div>', unsafe_allow_html=True)
        with col_btns[2]:
            btn_guardar_hist = st.button(" GUARDAR EN HISTORIAL")
            st.markdown('<div class="btn-tooltip">Registra el perfil actual en el historial de la sesion para consultarlo o exportarlo despues</div>', unsafe_allow_html=True)

        if btn_preguardar:
            st.session_state.perfil_preguardado = {
                "nombre": nombre_perfil_m, "cafe": cafe, "tostion": tostion,
                "peso": peso, "temp": temp, "hum": hum, "pres": pres,
                "tiempo": tiempo_total, "perfil_sabor": perfil_sabor, "modo": "Manual"
            }
            st.success(f" Perfil '{nombre_perfil_m}' preguardado.")

        if btn_guardar_hist:
            guardar_perfil_historial(nombre_perfil_m, cafe, tostion, peso, temp, hum, pres, tiempo_total, perfil_sabor)
            st.success(" Guardado en historial.")

        if btn_iniciar:

            st.markdown('<div class="section-header"> SIMULACIÓN EN VIVO</div>', unsafe_allow_html=True)

            progress_bar = st.progress(0)
            estado_box   = st.empty()

            # Contenedor para el log acumulativo de fases
            fase_log_container = st.empty()

            col_live1, col_live2 = st.columns([2, 1])
            grafica_live  = col_live1.empty()
            heatmap_live  = col_live2.empty()

            (tiempos, temp_data, hum_data, pres_data,
             comp_data, color_data) = simular_avanzado(temp, hum, pres, tiempo_total, peso, cafe, tostion)

            fases = [
                (0.00, 0.25, "SECADO",
                 "En esta fase el grano pierde la humedad libre. El agua se evapora y el grano se vuelve mas ligero y quebradizo. ",
                 "#3a6aaa"),
                (0.25, 0.50, "MAILLARD",
                 "Reaccion quimica entre aminoacidos y azucares que genera los aromas y el color dorado caracteristico del cafe. ",
                 "#8B4513"),
                (0.50, 0.75, "PRIMER CRACK",
                 "Expansion celular por CO2 acumulado. Se escucha un sonido de crujido. El grano duplica su volumen y empieza el desarrollo del perfil. ",
                 "#c8a030"),
                (0.75, 1.01, "DESARROLLO",
                 "Fase final donde se define el sabor, el color y el cuerpo del cafe. El tostador decide cuanto tiempo mas dejar el grano segun el perfil deseado. ",
                 "#3a9a5c"),
            ]

            fases_vistas = []  # acumula las fases que ya se mostraron
            fase_actual_nombre = ""

            for i in range(len(tiempos)):

                pct = int((i / (len(tiempos)-1)) * 100)
                t_norm = tiempos[i] / tiempos[-1]
                progress_bar.progress(pct)

                restante = round(tiempos[-1] - tiempos[i], 1)
                estado_box.markdown(
                    f'<div class="mono-readout">'
                    f' {tiempos[i]:.1f} min &nbsp;|&nbsp;'
                    f' {temp_data[i]:.1f}°C &nbsp;|&nbsp;'
                    f' {hum_data[i]:.2f}% &nbsp;|&nbsp;'
                    f' {pres_data[i]:.2f} atm &nbsp;|&nbsp;'
                    f' Maillard: {comp_data[i]*100:.1f}% &nbsp;|&nbsp;'
                    f' Restante: {restante:.1f} min'
                    f'</div>',
                    unsafe_allow_html=True
                )

                # Detectar fase actual
                fase_actual = fases[-1]
                for f0, f1, nombre, desc, color_fase in fases:
                    if f0 <= t_norm < f1:
                        fase_actual = (f0, f1, nombre, desc, color_fase)
                        break
                _, _, fase_nombre, fase_desc, fase_color = fase_actual

                # Si la fase cambió, agregar al log
                if fase_nombre != fase_actual_nombre:
                    fase_actual_nombre = fase_nombre
                    variables_en_fase = (
                        f"T={temp_data[i]:.1f}C | "
                        f"Hum={hum_data[i]:.2f}% | "
                        f"Pres={pres_data[i]:.2f}atm | "
                        f"Maillard={comp_data[i]*100:.1f}%"
                    )
                    fases_vistas.append((fase_nombre, fase_desc + variables_en_fase, fase_color))

                # Construir el log HTML acumulativo — concatenación segura sin f-strings anidados complejos
                bloques = []
                for idx_f, (fn, fd, fc) in enumerate(reversed(fases_vistas)):
                    if idx_f == 0:
                        bloque = (
                            '<div style="border-left:4px solid ' + fc + ';padding:8px 14px;'
                            'margin-bottom:8px;background:#ffffff;border-radius:4px;">'
                            '<div style="font-family:Rajdhani,sans-serif;color:' + fc + ';'
                            'font-size:15px;font-weight:700;letter-spacing:3px;">'
                            + fn + ' - EN CURSO'
                            '</div>'
                            '<div style="font-family:monospace;color:#5a6a70;'
                            'font-size:11px;margin-top:4px;line-height:1.7;">'
                            + fd +
                            '</div></div>'
                        )
                    else:
                        bloque = (
                            '<div style="border-left:2px solid ' + fc + ';padding:5px 14px;'
                            'margin-bottom:5px;opacity:0.55;border-radius:4px;">'
                            '<div style="font-family:Rajdhani,sans-serif;color:' + fc + ';'
                            'font-size:13px;font-weight:700;letter-spacing:2px;">'
                            + fn + ' - COMPLETADA'
                            '</div>'
                            '<div style="font-family:monospace;color:#8a9a9a;'
                            'font-size:10px;margin-top:2px;line-height:1.6;">'
                            + fd +
                            '</div></div>'
                        )
                    bloques.append(bloque)

                log_html = (
                    '<div style="background:#fdf8f3;border:1px solid #e8d5c0;'
                    'border-radius:8px;padding:14px 18px;margin:6px 0;">'
                    + ''.join(bloques) +
                    '</div>'
                )
                fase_log_container.markdown(log_html, unsafe_allow_html=True)

                # Gráficas acumulativas (no desaparecen, solo crecen)
                if i > 0:
                    fig_live = make_subplots(
                        rows=2, cols=2,
                        subplot_titles=["Temperatura (°C)", "Humedad (%)", "Presión (atm)", "Maillard (%)"],
                        vertical_spacing=0.12, horizontal_spacing=0.08
                    )
                    t_slice = tiempos[:i+1]

                    trazas = [
                        (temp_data[:i+1], 1, 1, '#e87a30', 'Temperatura'),
                        (hum_data[:i+1],  1, 2, '#3a9adf', 'Humedad'),
                        (pres_data[:i+1], 2, 1, '#3a9a5c', 'Presión'),
                        ([c*100 for c in comp_data[:i+1]], 2, 2, '#c8a030', 'Maillard'),
                    ]
                    for data_t, row, col_idx, color_t, name_t in trazas:
                        fig_live.add_trace(
                            go.Scatter(x=t_slice, y=data_t, mode='lines',
                                       line=dict(color=color_t, width=2),
                                       name=name_t, showlegend=False),
                            row=row, col=col_idx
                        )

                    fig_live.update_layout(
                        template="plotly_white",
                        paper_bgcolor='rgba(253,248,243,1)',
                        plot_bgcolor='rgba(250,248,245,1)',
                        font=dict(color='#5c2d0a', family='Rajdhani'),
                        height=380,
                        margin=dict(t=40, b=20, l=20, r=20),
                        uirevision="simulacion_live"  # evita que la gráfica "salte" al actualizarse
                    )
                    grafica_live.plotly_chart(fig_live, use_container_width=True, key=f"graf_{i}")

                    if i > 5:
                        _, matriz_calor, n_zona = generar_mapa_termico(
                            tiempos[:i+1], temp_data[:i+1], tiempo_total
                        )
                        fig_heat = go.Figure(go.Heatmap(
                            z=matriz_calor,
                            colorscale=[
                                [0.0, '#fdf0e0'], [0.3, '#f5c880'],
                                [0.6, '#c86420'], [0.8, '#8B2500'], [1.0, '#5c1000']
                            ],
                            showscale=True,
                            colorbar=dict(
                                title=dict(text="°C", font=dict(color='#5c2d0a')),
                                tickfont=dict(color='#5c2d0a'),
                                bgcolor='rgba(253,248,243,0.8)'
                            )
                        ))
                        fig_heat.update_layout(
                            title=dict(text="MAPA TÉRMICO TAMBOR",
                                       font=dict(color='#5c2d0a', family='Rajdhani', size=13)),
                            paper_bgcolor='rgba(253,248,243,1)',
                            plot_bgcolor='rgba(250,245,238,1)',
                            xaxis=dict(title="Tiempo →", color='#8a6a50', showgrid=False),
                            yaxis=dict(title="Zona radial", color='#8a6a50', showgrid=False),
                            height=380,
                            margin=dict(t=40, b=30, l=40, r=20),
                            font=dict(color='#5c2d0a'),
                            uirevision="heatmap_live"
                        )
                        heatmap_live.plotly_chart(fig_heat, use_container_width=True, key=f"heat_{i}")

                time.sleep(0.05)

            progress_bar.progress(100)

            # Gráfica final completa (para guardar en PDF)
            fig_final = make_subplots(
                rows=2, cols=2,
                subplot_titles=["Temperatura (°C)", "Humedad (%)", "Presión (atm)", "Maillard (%)"],
                vertical_spacing=0.12, horizontal_spacing=0.08
            )
            trazas_final = [
                (temp_data, 1, 1, '#e87a30', 'Temperatura'),
                (hum_data,  1, 2, '#3a9adf', 'Humedad'),
                (pres_data, 2, 1, '#3a9a5c', 'Presión'),
                ([c*100 for c in comp_data], 2, 2, '#c8a030', 'Maillard'),
            ]
            for data_t, row, col_idx, color_t, name_t in trazas_final:
                fig_final.add_trace(
                    go.Scatter(x=tiempos, y=data_t, mode='lines',
                               line=dict(color=color_t, width=2),
                               name=name_t, showlegend=False),
                    row=row, col=col_idx
                )
            fig_final.update_layout(
                template="plotly_white",
                paper_bgcolor='rgba(255,255,255,1)',
                plot_bgcolor='rgba(250,248,245,1)',
                font=dict(color='#5c2d0a', family='Rajdhani'),
                height=380,
                margin=dict(t=40, b=20, l=20, r=20)
            )

            st.markdown("""
            <div style="background:linear-gradient(135deg,#f0faf0,#e8f5e8);
                        border:1px solid #a8d8a8; border-radius:8px; padding:20px;
                        text-align:center; margin:16px 0;">
                <div style="font-family:'Rajdhani',sans-serif; color:#2e7d32;
                             font-size:22px; font-weight:700; letter-spacing:4px;">
                     TOSTIÓN FINALIZADA CORRECTAMENTE
                </div>
            </div>
            """, unsafe_allow_html=True)

            kf1, kf2, kf3, kf4 = st.columns(4)
            kf1.metric(" TIEMPO TOTAL", f"{tiempo_total} min")
            kf2.metric(" TEMP. MÁXIMA", f"{max(temp_data):.1f} °C")
            kf3.metric(" MAILLARD", f"{comp_data[-1]*100:.1f} %")
            kf4.metric(" HUM. FINAL", f"{min(hum_data):.2f} %")

            sensorial, notas = generar_perfil_sensorial(
                comp_data[-1], max(temp_data), tiempo_total, perfil_sabor, cafe, peso
            )
            st.session_state.perfil_sensorial = (sensorial, notas)

            # Radar sensorial final para PDF
            attrs_s = list(sensorial.keys())
            vals_s = list(sensorial.values())
            fig_radar_final = go.Figure()
            fig_radar_final.add_trace(go.Scatterpolar(
                r=vals_s + [vals_s[0]], theta=attrs_s + [attrs_s[0]],
                fill='toself',
                line=dict(color='#e87a30', width=2),
                fillcolor='rgba(232,122,48,0.2)'
            ))
            fig_radar_final.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor='#e8d5c0', color='#8a6a50'),
                    angularaxis=dict(gridcolor='#e8d5c0', color='#5c2d0a'),
                    bgcolor='rgba(255,255,255,1)'
                ),
                paper_bgcolor='rgba(255,255,255,1)',
                font_color='#5c2d0a',
                title=dict(text="Perfil Sensorial Real", font=dict(color='#5c2d0a', family='Rajdhani')),
                height=320, margin=dict(t=50, b=20)
            )

            st.session_state.resultado_simulacion = {
                "perfil": {
                    "nombre": nombre_perfil_m, "cafe": cafe, "tostion": tostion,
                    "peso": peso, "temp": temp, "hum": hum, "pres": pres,
                    "tiempo": tiempo_total, "perfil_sabor": perfil_sabor
                },
                "tiempos": list(tiempos), "temp_data": temp_data, "hum_data": hum_data,
                "pres_data": pres_data, "comp_data": comp_data, "color_data": color_data,
                "sensorial": sensorial, "notas": notas,
                "fig_sim": fig_final,
                "fig_radar": fig_radar_final,
            }
            st.session_state.simulacion_finalizada = True

            guardar_perfil_historial(
                nombre_perfil_m, cafe, tostion, peso, temp, hum, pres,
                tiempo_total, perfil_sabor, sensorial, notas
            )

        if st.session_state.simulacion_finalizada and st.session_state.resultado_simulacion:

            res = st.session_state.resultado_simulacion

            st.markdown("---")
            if st.button(" VER PERFIL SENSORIAL FINAL"):
                st.markdown('<div class="btn-tooltip">Muestra el radar sensorial generado automaticamente a partir de los datos de la simulacion</div>', unsafe_allow_html=True)

                st.markdown('<div class="section-header"> PERFIL SENSORIAL AUTOMÁTICO</div>',
                            unsafe_allow_html=True)

                s_col1, s_col2 = st.columns([1, 1])

                with s_col1:
                    sensorial = res["sensorial"]
                    attrs_s = list(sensorial.keys())
                    vals_s = list(sensorial.values())

                    fig_s = go.Figure()
                    fig_s.add_trace(go.Scatterpolar(
                        r=vals_s + [vals_s[0]], theta=attrs_s + [attrs_s[0]],
                        fill='toself',
                        line=dict(color='#e87a30', width=2),
                        fillcolor='rgba(232,122,48,0.2)'
                    ))
                    fig_s.update_layout(
                        polar=dict(
                            radialaxis=dict(visible=True, range=[0, 100], gridcolor='#e8d5c0', color='#8a6a50'),
                            angularaxis=dict(gridcolor='#e8d5c0', color='#5c2d0a'),
                            bgcolor='rgba(253,248,243,1)'
                        ),
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#5c2d0a',
                        title=dict(text="Perfil Sensorial Real", font=dict(color='#5c2d0a', family='Rajdhani')),
                        height=320, margin=dict(t=50, b=20)
                    )
                    st.plotly_chart(fig_s, use_container_width=True)

                with s_col2:
                    st.markdown("""
                    <div style="font-family:'Rajdhani',sans-serif; color:#5c2d0a;
                                font-size:14px; font-weight:700; letter-spacing:3px; margin-bottom:10px;">
                        NOTAS DE CATA DETECTADAS
                    </div>
                    """, unsafe_allow_html=True)

                    for nota in res["notas"]:
                        st.markdown(f'<span class="sensorial-tag">{nota}</span>', unsafe_allow_html=True)

                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("""
                    <div style="font-family:'Rajdhani',sans-serif; color:#5c2d0a;
                                font-size:14px; font-weight:700; letter-spacing:3px; margin-bottom:10px;">
                        PUNTUACIONES
                    </div>
                    """, unsafe_allow_html=True)
                    for attr, val in res["sensorial"].items():
                        nivel = "verde" if val >= 80 else "amarillo" if val >= 60 else "rojo"
                        st.markdown(f"""
                        <div class="mono-readout" style="padding:6px 12px; margin:3px 0;">
                        {attr}: {val:.0f}/100
                        </div>
                        """, unsafe_allow_html=True)

            # Botón PDF
            st.markdown("---")
            if st.button(" DESCARGAR PERFIL EN PDF"):
                st.markdown('<div class="btn-tooltip">Genera un PDF completo con los parametros, tablas de datos, graficas de simulacion y perfil sensorial</div>', unsafe_allow_html=True)

                with st.spinner("Generando PDF con gráficas..."):
                    pdf_buffer = generar_pdf_perfil(
                        res["perfil"],
                        res["tiempos"], res["temp_data"], res["hum_data"],
                        res["pres_data"], res["comp_data"],
                        res["sensorial"], res["notas"],
                        fig_sim=res.get("fig_sim"),
                        fig_radar=res.get("fig_radar"),
                    )
                    pdf_b64 = base64.b64encode(pdf_buffer.read()).decode()
                    nombre_archivo = f"CoffeeMaillard_{res['perfil']['nombre'].replace(' ','_')}.pdf"

                st.markdown(f"""
                <a href="data:application/pdf;base64,{pdf_b64}"
                   download="{nombre_archivo}"
                   style="display:block; background:linear-gradient(135deg,#8B4513,#5c2d0a);
                          color:#f5deb3; padding:14px 24px; border-radius:4px; text-align:center;
                          font-family:'Rajdhani',sans-serif; font-weight:700; font-size:16px;
                          letter-spacing:3px; border:1px solid #b8640a; text-decoration:none;
                          margin:10px 0;">
                    DESCARGAR PDF — {nombre_archivo}
                </a>
                """, unsafe_allow_html=True)

elif pagina == " Historial de Perfiles":

    st.markdown("""
    <div style="font-family:'Rajdhani',sans-serif; font-size:28px; font-weight:800;
                color:#5c2d0a; letter-spacing:5px; margin-bottom:16px;">
         HISTORIAL DE PERFILES
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.historial_perfiles:
        st.markdown("""
        <div style="background:#ffffff; border:1px solid #e8d5c0; border-radius:8px;
                    padding:40px; text-align:center; color:#a0825a;
                    box-shadow:0 2px 10px rgba(139,69,19,0.08);">
            <div style="font-family:'Rajdhani',sans-serif; font-size:20px; letter-spacing:3px; color:#8B4513;">
                NO HAY PERFILES GUARDADOS
            </div>
            <div style="font-family:'Share Tech Mono',monospace; font-size:12px; margin-top:8px;">
                Ejecuta una simulación para guardar perfiles.
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        hist_df = pd.DataFrame(st.session_state.historial_perfiles)

        st.markdown(f"""
        <div class="mono-readout">
        > TOTAL PERFILES: {len(st.session_state.historial_perfiles)} &nbsp;|&nbsp;
        CAFÉS: {hist_df['cafe'].nunique()} variedades &nbsp;|&nbsp;
        PESO PROMEDIO: {hist_df['peso'].mean():.0f}g &nbsp;|&nbsp;
        TEMP PROMEDIO: {hist_df['temp'].mean():.1f}°C
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if len(hist_df) > 1:
            fig_hist = px.scatter(
                hist_df, x="temp", y="tiempo", size="peso",
                color="tostion", hover_name="nombre",
                hover_data=["cafe", "perfil_sabor", "peso"],
                color_discrete_sequence=['#8B4513', '#3a9a5c', '#3a6aaa'],
                title="Mapa de Perfiles — Temperatura vs Tiempo"
            )
            fig_hist.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(13,21,32,1)',
                font_color='#e8c07a',
                font=dict(family='Rajdhani'),
                height=320
            )
            st.plotly_chart(fig_hist, use_container_width=True)

        st.markdown('<div class="section-header"> REGISTRO DE PERFILES</div>', unsafe_allow_html=True)

        for perfil in reversed(st.session_state.historial_perfiles):
            with st.expander(f"#{perfil['id']} — {perfil['nombre']} | {perfil['fecha']}"):
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(f"""
                    <div class="mono-readout">
                    > CAFÉ: {perfil['cafe']}<br>
                    > TOSTIÓN: {perfil['tostion']}<br>
                    > SABOR: {perfil['perfil_sabor']}<br>
                    > PESO: {perfil['peso']} g
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    st.markdown(f"""
                    <div class="mono-readout">
                    > TEMPERATURA: {perfil['temp']} °C<br>
                    > HUMEDAD: {perfil['hum']} %<br>
                    > PRESIÓN: {perfil['pres']} atm<br>
                    > TIEMPO: {perfil['tiempo']} min
                    </div>
                    """, unsafe_allow_html=True)
                with c3:
                    if perfil.get("notas"):
                        st.markdown("**NOTAS DE CATA:**")
                        for nota in perfil["notas"]:
                            st.markdown(f'<span class="sensorial-tag">{nota}</span>', unsafe_allow_html=True)

                if st.button(f" PDF — {perfil['nombre']}", key=f"pdf_hist_{perfil['id']}"):
                    with st.spinner("Generando PDF..."):
                        sensorial_h = perfil.get("sensorial") or {}
                        notas_h = perfil.get("notas") or []

                        if perfil['tostion'] == "Personalizada":
                            t_h = perfil['temp']
                            hum_h = perfil['hum']
                            p_h = perfil['pres']
                            ti_h = perfil['tiempo']
                        else:
                            t_h, hum_h, p_h, ti_h = parametros_base(
                                perfil['tostion'], perfil['peso'], perfil['perfil_sabor']
                            )
                        tiempos_h, temp_h, hum_d_h, pres_h, comp_h, _ = simular_avanzado(
                            t_h, hum_h, p_h, ti_h, perfil['peso'], perfil['cafe'], perfil['tostion']
                        )

                        # Gráfica para el PDF del historial
                        fig_h = make_subplots(rows=2, cols=2,
                            subplot_titles=["Temperatura (°C)", "Humedad (%)", "Presión (atm)", "Maillard (%)"],
                            vertical_spacing=0.12, horizontal_spacing=0.08)
                        trazas_h = [
                            (temp_h, 1, 1, '#e87a30', 'Temperatura'),
                            (hum_d_h, 1, 2, '#3a9adf', 'Humedad'),
                            (pres_h, 2, 1, '#3a9a5c', 'Presión'),
                            ([c*100 for c in comp_h], 2, 2, '#c8a030', 'Maillard'),
                        ]
                        for data_t, row, col_idx, color_t, name_t in trazas_h:
                            fig_h.add_trace(
                                go.Scatter(x=tiempos_h, y=data_t, mode='lines',
                                           line=dict(color=color_t, width=2), showlegend=False),
                                row=row, col=col_idx)
                        fig_h.update_layout(
                            template="plotly_white",
                            paper_bgcolor='rgba(255,255,255,1)',
                            plot_bgcolor='rgba(250,248,245,1)',
                            font=dict(color='#5c2d0a', family='Rajdhani'),
                            height=380, margin=dict(t=40, b=20, l=20, r=20))

                        # Radar para historial
                        fig_radar_h = None
                        if sensorial_h:
                            attrs_h = list(sensorial_h.keys())
                            vals_h = list(sensorial_h.values())
                            fig_radar_h = go.Figure()
                            fig_radar_h.add_trace(go.Scatterpolar(
                                r=vals_h + [vals_h[0]], theta=attrs_h + [attrs_h[0]],
                                fill='toself',
                                line=dict(color='#e87a30', width=2),
                                fillcolor='rgba(232,122,48,0.2)'
                            ))
                            fig_radar_h.update_layout(
                                polar=dict(
                                    radialaxis=dict(visible=True, range=[0, 100], gridcolor='#e8d5c0'),
                                    bgcolor='rgba(255,255,255,1)'
                                ),
                                paper_bgcolor='rgba(255,255,255,1)',
                                font_color='#5c2d0a',
                                height=320, margin=dict(t=50, b=20))

                        pdf_buf = generar_pdf_perfil(
                            perfil, list(tiempos_h), temp_h, hum_d_h, pres_h, comp_h,
                            sensorial_h, notas_h,
                            fig_sim=fig_h,
                            fig_radar=fig_radar_h,
                        )
                        pdf_b64 = base64.b64encode(pdf_buf.read()).decode()
                        nombre_pdf = f"CoffeeMaillard_{perfil['nombre'].replace(' ','_')}.pdf"

                    st.markdown(f"""
                    <a href="data:application/pdf;base64,{pdf_b64}" download="{nombre_pdf}"
                       style="display:block; background:linear-gradient(135deg,#8B4513,#5c2d0a);
                              color:#f5deb3; padding:12px 20px; border-radius:4px; text-align:center;
                              font-family:'Rajdhani',sans-serif; font-weight:700; font-size:14px;
                              letter-spacing:3px; border:1px solid #b8640a; text-decoration:none; margin:8px 0;">
                         DESCARGAR {nombre_pdf}
                    </a>
                    """, unsafe_allow_html=True)

        st.markdown("---")
        if st.button(" LIMPIAR HISTORIAL"):
            st.session_state.historial_perfiles = []
            st.rerun()
