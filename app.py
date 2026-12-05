# ==============================================================================
# DASHBOARD INTERACTIVO EDITORIAL (DATA STORYTELLING) - PROYECTO SENTINEL AI
# ==============================================================================

import os
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# Configuración general de la página web
st.set_page_config(
    page_title="Sentinel AI | Percepción Pública y Ética de la IA",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# ESTILOS CSS PERSONALIZADOS (DISEÑO EDITORIAL Y TARJETAS MODERNAS)
# ==============================================================================
st.markdown(
    """
<style>
    /* Portada / Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #1d4ed8 100%);
        padding: 2.4rem 2.6rem;
        border-radius: 16px;
        color: #f8fafc;
        margin-bottom: 1.8rem;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    .hero-tag {
        display: inline-block;
        background: rgba(56, 189, 248, 0.18);
        color: #7dd3fc;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        margin-bottom: 0.9rem;
    }
    .hero-title {
        font-size: 2.25rem;
        font-weight: 800;
        line-height: 1.2;
        margin: 0 0 0.75rem 0;
        color: #ffffff;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        line-height: 1.6;
        color: #cbd5e1;
        margin: 0;
        max-width: 920px;
    }

    /* Tarjetas de Métricas (KPIs) */
    .kpi-card {
        background-color: #ffffff;
        border-radius: 14px;
        padding: 1.25rem 1.4rem;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #2563eb;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        margin-bottom: 1rem;
    }
    .kpi-card.danger { border-top-color: #dc2626; }
    .kpi-card.amber  { border-top-color: #d97706; }
    .kpi-card.teal   { border-top-color: #0d9488; }

    .kpi-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.9rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.1;
    }
    .kpi-foot {
        font-size: 0.8rem;
        color: #64748b;
        margin-top: 0.35rem;
    }

    /* Bloques Narrativos (Storytelling) */
    .narrative-lead {
        font-size: 1.07rem;
        line-height: 1.72;
        color: #334155;
        background: #f8fafc;
        border-left: 4px solid #3b82f6;
        padding: 1.15rem 1.4rem;
        border-radius: 0 12px 12px 0;
        margin-bottom: 1.4rem;
    }

    /* Tarjetas de Pilares UNESCO */
    .unesco-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.15rem 1.3rem;
        height: 100%;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        margin-bottom: 0.8rem;
    }
    .unesco-card h4 {
        margin: 0 0 0.45rem 0;
        font-size: 1.02rem;
        color: #1e3a8a;
    }
    .unesco-card p {
        margin: 0;
        font-size: 0.93rem;
        line-height: 1.55;
        color: #475569;
    }

    /* Modo oscuro automático si el usuario tiene tema oscuro en Streamlit */
    @media (prefers-color-scheme: dark) {
        .kpi-card, .unesco-card {
            background-color: #1e293b;
            border-color: #334155;
        }
        .kpi-value { color: #f8fafc; }
        .kpi-label, .kpi-foot { color: #94a3b8; }
        .unesco-card h4 { color: #93c5fd; }
        .unesco-card p { color: #cbd5e1; }
        .narrative-lead {
            background: #1e293b;
            color: #e2e8f0;
            border-left-color: #60a5fa;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)

MAPA_MACRO_TIPO = {
    "estafa_prevencion": "Informativo / Educativo / Prevención",
    "explicacion_tecnica_etica": "Informativo / Educativo / Prevención",
    "analisis_etico_legal": "Informativo / Educativo / Prevención",
    "deteccion_cientifica": "Informativo / Educativo / Prevención",
    "estafa_caso_real": "Noticia / Caso Real",
    "estafa_video_suplantacion": "Noticia / Caso Real",
    "demostracion_estafa": "Demostración / Entretenimiento",
    "demostracion_tecnica": "Demostración / Entretenimiento",
    "demostracion_social": "Demostración / Entretenimiento",
}

NOMBRES_TEMAS = {
    "clonacion_voz_video": "Clonación de Voz/Video",
    "suplantacion_fraude": "Suplantación y Fraude",
    "prevencion_verificacion": "Prevención y Verificación",
    "etica_impacto_social": "Ética e Impacto Social",
    "duda_escepticismo": "Duda y Escepticismo",
}


@st.cache_data
def cargar_datos():
  ruta_base = "datos/comentarios_procesados.csv"
  if not os.path.exists(ruta_base):
    return None
  df = pd.read_csv(ruta_base)
  df["macro_tipo_video"] = (
      df["tipo_video"].map(MAPA_MACRO_TIPO).fillna("Otros")
  )

  def postura(row):
    esc = row.get("tema_duda_escepticismo", 0) == 1
    ver = row.get("tema_prevencion_verificacion", 0) == 1
    if esc and ver:
      return "Escepticismo + Verificación crítica"
    if esc:
      return "Escepticismo / Duda de autenticidad"
    if ver:
      return "Confianza cautelosa / Verificación"
    return "Aceptación implícita (sin duda explícita)"

  df["postura_autenticidad"] = df.apply(postura, axis=1)
  return df


df = cargar_datos()

if df is None:
  st.error(
      "No se encontró `datos/comentarios_procesados.csv`. Ejecuta primero el"
      " pipeline (`python main.py`)."
  )
  st.stop()

# ==============================================================================
# BARRA LATERAL: ÍNDICE EDITORIAL SIN NUMERACIÓN Y FILTROS TRANSVERSALES
# ==============================================================================
st.sidebar.markdown("## 🛡️ Sentinel AI")
st.sidebar.caption("Observatorio Ético de IA Generativa")

st.sidebar.markdown("### Recorrido de Lectura")
st.sidebar.markdown("""
- [El escenario ético y la mirada UNESCO](#el-escenario-etico-y-la-mirada-de-la-unesco)
- [El peso del formato comunicativo](#el-peso-del-formato-comunicativo-en-la-reaccion-ciudadana)
- [La grieta en la confianza digital](#la-grieta-en-la-confianza-digital-escepticismo-y-verificacion)
- [Anatomía de los riesgos percibidos](#anatomia-de-los-riesgos-percibidos-y-su-interconexion)
- [Focos de polarización del debate](#donde-se-fractura-el-debate-polarizacion-e-intensidad)
- [Archivo vivo de testimonios](#archivo-vivo-de-testimonios)
""")

st.sidebar.markdown("---")
st.sidebar.markdown("### Filtros del Corpus")

idiomas_disp = sorted(df["idioma_video"].dropna().unique().tolist())
idiomas_sel = st.sidebar.multiselect(
    "Idioma del contenido:",
    options=idiomas_disp,
    default=idiomas_disp,
    format_func=lambda x: "Español (es)" if x == "es" else "Inglés (en)",
)

tipos_disp = sorted(df["macro_tipo_video"].unique().tolist())
tipos_sel = st.sidebar.multiselect(
    "Enfoque comunicativo:",
    options=tipos_disp,
    default=tipos_disp,
)

sent_disp = ["negativo", "neutro", "positivo"]
sent_sel = st.sidebar.multiselect(
    "Tono emocional:",
    options=sent_disp,
    default=sent_disp,
    format_func=lambda x: x.capitalize(),
)

df_filtrado = df[
    (df["idioma_video"].isin(idiomas_sel))
    & (df["macro_tipo_video"].isin(tipos_sel))
    & (df["sentimiento"].isin(sent_sel))
].copy()

st.sidebar.markdown("---")
st.sidebar.info(
    f"Muestra activa: **{len(df_filtrado):,}** de **{len(df):,}** comentarios"
    f" en **{df_filtrado['video_id'].nunique()}** videos."
)

# ==============================================================================
# PORTADA (HERO BANNER) Y MÉTRICAS DE CONTEXTO
# ==============================================================================
st.markdown(
    """
<div class="hero-box">
    <div class="hero-tag">Investigación en Ciencia de Datos &amp; Ética de IA</div>
    <h1 class="hero-title">Sentinel AI: Cuando la voz y el rostro dejan de ser prueba de identidad</h1>
    <p class="hero-subtitle">
        Un análisis narrativo basado en Procesamiento de Lenguaje Natural (<strong>XLM-RoBERTa</strong> y clasificación temática bilingüe) sobre cómo las audiencias perciben, cuestionan y enfrentan la <strong>clonación de voz y los deepfakes</strong>, contrastado con la <em>Recomendación sobre la Ética de la Inteligencia Artificial</em> de la UNESCO.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

total_com = len(df_filtrado)
tasa_neg = (
    (df_filtrado["sentimiento"] == "negativo").mean() * 100 if total_com else 0
)
pol_media = df_filtrado["sentiment_score"].mean() if total_com else 0
int_media = df_filtrado["sentiment_magnitude"].mean() if total_com else 0

k1, k2, k3, k4 = st.columns(4)
with k1:
  st.markdown(
      f"""
    <div class="kpi-card">
        <div class="kpi-label">Voces Analizadas</div>
        <div class="kpi-value">{total_com:,}</div>
        <div class="kpi-foot">Comentarios públicos procesados</div>
    </div>
    """,
      unsafe_allow_html=True,
  )
with k2:
  st.markdown(
      f"""
    <div class="kpi-card danger">
        <div class="kpi-label">Alarma y Rechazo</div>
        <div class="kpi-value">{tasa_neg:.1f}%</div>
        <div class="kpi-foot">Proporción de tono negativo</div>
    </div>
    """,
      unsafe_allow_html=True,
  )
with k3:
  st.markdown(
      f"""
    <div class="kpi-card amber">
        <div class="kpi-label">Polaridad Neta</div>
        <div class="kpi-value">{pol_media:.3f}</div>
        <div class="kpi-foot">Escala continua de -1.0 a +1.0</div>
    </div>
    """,
      unsafe_allow_html=True,
  )
with k4:
  st.markdown(
      f"""
    <div class="kpi-card teal">
        <div class="kpi-label">Intensidad Emocional</div>
        <div class="kpi-value">{int_media:.3f}</div>
        <div class="kpi-foot">Fuerza expresiva del discurso</div>
    </div>
    """,
      unsafe_allow_html=True,
  )

st.markdown("<br>", unsafe_allow_html=True)

# ==============================================================================
# CAPÍTULO I: EL ESCENARIO ÉTICO Y LA MIRADA DE LA UNESCO
# ==============================================================================
st.header("El escenario ético y la mirada de la UNESCO")
st.markdown(
    """
<div class="narrative-lead">
    La democratización de modelos generativos capaces de sintetizar voces y rostros humanos con apenas unos segundos de muestra ha reducido drásticamente las barreras para suplantar la identidad de una persona. Frente a estafas telefónicas, secuestros virtuales y desinformación, la conversación ciudadana revela una tensión constante entre el asombro tecnológico y la vulnerabilidad cotidiana. Para interpretar estas reacciones más allá de los números, observamos los datos a través de cuatro principios fundamentales de la <strong>UNESCO</strong>:
</div>
""",
    unsafe_allow_html=True,
)

u1, u2, u3, u4 = st.columns(4)
with u1:
  st.markdown(
      """
    <div class="unesco-card">
        <h4>Sensibilización Digital</h4>
        <p>Evalúa cómo el enfoque de los contenidos —educativos frente a casos reales de estafa— moldea la comprensión y alerta del público.</p>
    </div>
    """,
      unsafe_allow_html=True,
  )
with u2:
  st.markdown(
      """
    <div class="unesco-card">
        <h4>Transparencia</h4>
        <p>Analiza la erosión de la confianza epistémica: hasta qué punto las personas dudan de lo que ven y oyen o exigen trazabilidad.</p>
    </div>
    """,
      unsafe_allow_html=True,
  )
with u3:
  st.markdown(
      """
    <div class="unesco-card">
        <h4>Seguridad y Privacidad</h4>
        <p>Dimensiona el temor ciudadano ante daños patrimoniales, extorsión y el uso no consentido de rasgos biométricos.</p>
    </div>
    """,
      unsafe_allow_html=True,
  )
with u4:
  st.markdown(
      """
    <div class="unesco-card">
        <h4>Gobernanza Democrática</h4>
        <p>Identifica los focos donde el debate se fractura con mayor intensidad y donde urge regulación y rendición de cuentas.</p>
    </div>
    """,
      unsafe_allow_html=True,
  )

st.markdown("---")

# ==============================================================================
# CAPÍTULO II: EL PESO DEL FORMATO COMUNICATIVO
# ==============================================================================
st.header("El peso del formato comunicativo en la reacción ciudadana")
st.markdown(
    """
<div class="narrative-lead">
    La manera en que una persona descubre el alcance de la inteligencia artificial generativa condiciona su respuesta emocional. No es lo mismo encontrar una demostración creativa o técnica que enfrentarse al testimonio de una víctima de estafa real o a una cápsula preventiva. Al comparar la polaridad y la intensidad de los comentarios según el enfoque del video, se observa cómo cambia la temperatura emocional de la audiencia:
</div>
""",
    unsafe_allow_html=True,
)

if total_com > 0:
  p1_df = (
      df_filtrado.groupby("macro_tipo_video", as_index=False)
      .agg(
          Comentarios=("comment_id", "count"),
          Polaridad_Media=("sentiment_score", "mean"),
          Intensidad_Media=("sentiment_magnitude", "mean"),
          Negativo_Pct=(
              "sentimiento",
              lambda s: (s == "negativo").mean() * 100,
          ),
          Neutro_Pct=("sentimiento", lambda s: (s == "neutro").mean() * 100),
          Positivo_Pct=(
              "sentimiento",
              lambda s: (s == "positivo").mean() * 100,
          ),
      )
      .round(3)
  )

  c1, c2 = st.columns(2)
  with c1:
    fig_p1_bar = px.bar(
        p1_df,
        x="macro_tipo_video",
        y=["Polaridad_Media", "Intensidad_Media"],
        barmode="group",
        title="Polaridad Neta frente a Intensidad Emocional según Enfoque",
        labels={
            "value": "Puntuación (-1 a +1)",
            "macro_tipo_video": "",
            "variable": "Indicador",
        },
        color_discrete_sequence=["#ef4444", "#2563eb"],
    )
    fig_p1_bar.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
    )
    st.plotly_chart(fig_p1_bar, use_container_width=True)

  with c2:
    fig_p1_stack = px.bar(
        p1_df,
        x="macro_tipo_video",
        y=["Negativo_Pct", "Neutro_Pct", "Positivo_Pct"],
        title="Composición Emocional por Tipo de Contenido (%)",
        labels={
            "value": "Porcentaje (%)",
            "macro_tipo_video": "",
            "variable": "Tono",
        },
        color_discrete_map={
            "Negativo_Pct": "#e11d48",
            "Neutro_Pct": "#94a3b8",
            "Positivo_Pct": "#10b981",
        },
    )
    fig_p1_stack.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
    )
    st.plotly_chart(fig_p1_stack, use_container_width=True)

  with st.expander("Explorar datos detallados por enfoque comunicativo"):
    st.dataframe(p1_df, use_container_width=True, hide_index=True)

st.markdown("---")

# ==============================================================================
# CAPÍTULO III: LA GRIETA EN LA CONFIANZA DIGITAL
# ==============================================================================
st.header("La grieta en la confianza digital: escepticismo y verificación")
st.markdown(
    """
<div class="narrative-lead">
    Cuando el público comprueba que una voz o un rostro pueden fabricarse con realismo, surge de inmediato una segunda consecuencia: la erosión de la confianza. En los comentarios aflora una duda constante sobre qué es auténtico y qué es sintético. Mientras un sector expresa escepticismo abierto o desconfianza generalizada, otro grupo responde proponiendo hábitos de verificación crítica —como establecer palabras clave familiares o contrastar fuentes— modificando sustancialmente la carga emocional de su discurso:
</div>
""",
    unsafe_allow_html=True,
)

if total_com > 0:
  p2_df = (
      df_filtrado.groupby("postura_autenticidad", as_index=False)
      .agg(
          Comentarios=("comment_id", "count"),
          Polaridad_Media=("sentiment_score", "mean"),
          Intensidad_Media=("sentiment_magnitude", "mean"),
          Negativo_Pct=(
              "sentimiento",
              lambda s: (s == "negativo").mean() * 100,
          ),
          Positivo_Pct=(
              "sentimiento",
              lambda s: (s == "positivo").mean() * 100,
          ),
      )
      .round(3)
      .sort_values(by="Comentarios", ascending=False)
  )

  c1, c2 = st.columns(2)
  with c1:
    fig_p2_pie = px.pie(
        p2_df,
        names="postura_autenticidad",
        values="Comentarios",
        hole=0.48,
        title="Distribución de Posturas frente a la Autenticidad",
        color_discrete_sequence=["#3b82f6", "#f59e0b", "#10b981", "#8b5cf6"],
    )
    fig_p2_pie.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig_p2_pie, use_container_width=True)

  with c2:
    fig_p2_box = px.box(
        df_filtrado,
        x="postura_autenticidad",
        y="sentiment_score",
        color="postura_autenticidad",
        title="Comportamiento de la Polaridad según Actitud ante la Evidencia",
        labels={
            "postura_autenticidad": "",
            "sentiment_score": "Polaridad (-1 a +1)",
        },
        color_discrete_sequence=["#3b82f6", "#f59e0b", "#10b981", "#8b5cf6"],
    )
    fig_p2_box.update_layout(
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_p2_box, use_container_width=True)

  with st.expander("Explorar métricas de escepticismo y verificación"):
    st.dataframe(p2_df, use_container_width=True, hide_index=True)

st.markdown("---")

# ==============================================================================
# CAPÍTULO IV: ANATOMÍA DE LOS RIESGOS PERCIBIDOS
# ==============================================================================
st.header("Anatomía de los riesgos percibidos y su interconexión")
st.markdown(
    """
<div class="narrative-lead">
    Esa incertidumbre sobre lo que es real pronto aterriza en preocupaciones concretas sobre la seguridad personal. Al desagregar las temáticas presentes en la conversación, el temor al fraude financiero y la suplantación de identidad destacan como los principales detonantes de alarma. Más aún, la matriz de coocurrencia revela que estos riesgos rara vez aparecen aislados: quienes advierten sobre el robo de identidad suelen enlazarlo directamente con dilemas éticos, ausencia de marcos legales y la urgencia de mecanismos de protección:
</div>
""",
    unsafe_allow_html=True,
)

if total_com > 0:
  filas_r = []
  for clave, etiqueta in NOMBRES_TEMAS.items():
    sub = df_filtrado[df_filtrado[f"tema_{clave}"] == 1]
    filas_r.append({
        "Dimensión": etiqueta,
        "Menciones": len(sub),
        "Negativo (%)": round((sub["sentimiento"] == "negativo").mean() * 100, 2)
        if len(sub)
        else 0,
        "Neutro (%)": round((sub["sentimiento"] == "neutro").mean() * 100, 2)
        if len(sub)
        else 0,
        "Positivo (%)": round((sub["sentimiento"] == "positivo").mean() * 100, 2)
        if len(sub)
        else 0,
        "Polaridad Media": round(float(sub["sentiment_score"].mean()), 3)
        if len(sub)
        else 0,
    })
  df_r = pd.DataFrame(filas_r).sort_values(by="Menciones", ascending=True)

  c1, c2 = st.columns(2)
  with c1:
    fig_p3_bar = px.bar(
        df_r,
        y="Dimensión",
        x=["Negativo (%)", "Neutro (%)", "Positivo (%)"],
        orientation="h",
        title="Carga Emocional por Dimensión Temática (%)",
        labels={"value": "Porcentaje (%)", "Dimensión": "", "variable": "Tono"},
        color_discrete_map={
            "Negativo (%)": "#e11d48",
            "Neutro (%)": "#94a3b8",
            "Positivo (%)": "#10b981",
        },
    )
    fig_p3_bar.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
    )
    st.plotly_chart(fig_p3_bar, use_container_width=True)

  with c2:
    cols_b = [f"tema_{k}" for k in NOMBRES_TEMAS.keys()]
    mat = df_filtrado[cols_b].values
    cooc = np.dot(mat.T, mat)
    etiquetas = list(NOMBRES_TEMAS.values())
    fig_p3_heat = px.imshow(
        cooc,
        x=etiquetas,
        y=etiquetas,
        text_auto=True,
        color_continuous_scale="Blues",
        title="Coocurrencia entre Riesgos y Narrativas",
    )
    fig_p3_heat.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig_p3_heat, use_container_width=True)

  with st.expander("Explorar tabla comparativa de dimensiones de riesgo"):
    st.dataframe(
        df_r.sort_values(by="Menciones", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

st.markdown("---")

# ==============================================================================
# CAPÍTULO V: FOCOS DE POLARIZACIÓN DEL DEBATE
# ==============================================================================
st.header("Dónde se fractura el debate: polarización e intensidad")
st.markdown(
    """
<div class="narrative-lead">
    No todas las piezas audiovisuales despiertan un rechazo uniforme. Mientras los casos documentados de estafa generan un consenso casi unánime de alarma, ciertas demostraciones técnicas y debates éticos dividen profundamente a la audiencia: coexisten posturas de fascinación por el avance tecnológico frente a juicios de rechazo contundente, ambas expresadas con alta intensidad emocional. Identificar estos nodos de polarización permite señalar dónde se requiere mayor mediación educativa y gobernanza:
</div>
""",
    unsafe_allow_html=True,
)

if total_com > 0:
  filas_v = []
  for (vid, titulo, macro, idioma), sub in df_filtrado.groupby(
      ["video_id", "titulo_video", "macro_tipo_video", "idioma_video"]
  ):
    p_pos = (sub["sentimiento"] == "positivo").mean()
    p_neg = (sub["sentimiento"] == "negativo").mean()
    balance = 2.0 * min(p_pos, p_neg)
    intensidad = float(sub["sentiment_magnitude"].mean())
    filas_v.append({
        "Video": titulo[:54] + "..." if len(titulo) > 54 else titulo,
        "Enfoque": macro,
        "Idioma": idioma,
        "Comentarios": len(sub),
        "Negativo (%)": round(p_neg * 100, 1),
        "Positivo (%)": round(p_pos * 100, 1),
        "Intensidad Media": round(intensidad, 3),
        "Índice Polarización": round(balance * intensidad, 3),
    })
  df_v = pd.DataFrame(filas_v).sort_values(
      by="Índice Polarización", ascending=False
  )

  fig_p4 = px.scatter(
      df_v,
      x="Negativo (%)",
      y="Positivo (%)",
      size="Comentarios",
      color="Índice Polarización",
      hover_name="Video",
      hover_data=["Enfoque", "Idioma", "Intensidad Media"],
      color_continuous_scale="Viridis",
      title=(
          "Mapa de Polarización por Contenido (Posturas Opuestas, Volumen e"
          " Intensidad)"
      ),
  )
  fig_p4.update_layout(
      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)"
  )
  st.plotly_chart(fig_p4, use_container_width=True)

  with st.expander("Explorar ranking de polarización por video"):
    st.dataframe(df_v, use_container_width=True, hide_index=True)

st.markdown("---")

# ==============================================================================
# CAPÍTULO VI: ARCHIVO VIVO DE TESTIMONIOS
# ==============================================================================
st.header("Archivo vivo de testimonios")
st.markdown(
    """
<div class="narrative-lead">
    Detrás de cada tendencia estadística hay experiencias, advertencias y debates reales de usuarios. Utiliza el buscador interactivo para consultar directamente los comentarios procesados y contrastar los patrones cuantitativos con la evidencia textual:
</div>
""",
    unsafe_allow_html=True,
)

col_b1, col_b2 = st.columns([2, 1])
with col_b1:
  busqueda = st.text_input(
      "Buscar por palabra o expresión en el corpus (ej. 'voz', 'clon', 'fake',"
      " 'banco'):"
  )
with col_b2:
  videos_lista = ["Todos los videos"] + sorted(
      df_filtrado["titulo_video"].dropna().unique().tolist()
  )
  video_sel = st.selectbox("Filtrar por video específico:", videos_lista)

df_muestra = df_filtrado
if video_sel != "Todos los videos":
  df_muestra = df_muestra[df_muestra["titulo_video"] == video_sel]

if busqueda.strip():
  df_muestra = df_muestra[
      df_muestra["comentario_limpio"].str.contains(
          busqueda.strip(), case=False, na=False
      )
  ]

# Ordenar por likes para mostrar comentarios destacados de distintos videos primero
df_muestra = df_muestra.sort_values(by="likes_comentario", ascending=False)

st.caption(f"Mostrando hasta 100 de **{len(df_muestra):,}** coincidencias.")
cols_mostrar = [
    "idioma_video",
    "macro_tipo_video",
    "titulo_video",
    "tema_principal",
    "sentimiento",
    "sentiment_score",
    "sentiment_magnitude",
    "likes_comentario",
    "comentario_limpio",
]
st.dataframe(
    df_muestra[cols_mostrar].head(100),
    use_container_width=True,
    hide_index=True,
)