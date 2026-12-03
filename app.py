# ==============================================================================
# DASHBOARD INTERACTIVO - PROYECTO SENTINEL AI (app.py)
# ==============================================================================

import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Configuración general de la página web
st.set_page_config(
    page_title="Proyecto Sentinel AI | Ética de IA y Clonación de Voz",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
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
# BARRA LATERAL: FILTROS GLOBALES Y CONTEXTO
# ==============================================================================
st.sidebar.title("🛡️ Sentinel AI")
st.sidebar.caption("Observatorio Ético sobre Clonación de Voz y Deepfakes")

st.sidebar.markdown("---")
st.sidebar.subheader("Filtros de Exploración")

idiomas_disp = sorted(df["idioma_video"].dropna().unique().tolist())
idiomas_sel = st.sidebar.multiselect(
    "Idioma del video:",
    options=idiomas_disp,
    default=idiomas_disp,
    format_func=lambda x: "Español (es)" if x == "es" else "Inglés (en)",
)

tipos_disp = sorted(df["macro_tipo_video"].unique().tolist())
tipos_sel = st.sidebar.multiselect(
    "Enfoque del video:",
    options=tipos_disp,
    default=tipos_disp,
)

sent_disp = ["negativo", "neutro", "positivo"]
sent_sel = st.sidebar.multiselect(
    "Polaridad emocional:",
    options=sent_disp,
    default=sent_disp,
    format_func=lambda x: x.capitalize(),
)

# Aplicar filtros dinámicos sobre el dataset
df_filtrado = df[
    (df["idioma_video"].isin(idiomas_sel))
    & (df["macro_tipo_video"].isin(tipos_sel))
    & (df["sentimiento"].isin(sent_sel))
].copy()

st.sidebar.markdown("---")
st.sidebar.info(
    f"Mostrando **{len(df_filtrado):,}** de **{len(df):,}** comentarios"
    f" analizados en **{df_filtrado['video_id'].nunique()}** videos."
)

# ==============================================================================
# ENCABEZADO Y MÉTRICAS CLAVE (KPIs)
# ==============================================================================
st.title("🛡️ Proyecto Sentinel AI: Percepción Ciudadana y Ética de la IA")
st.markdown(
    "Análisis de Procesamiento de Lenguaje Natural (**XLM-RoBERTa** +"
    " clasificación temática bilingüe) sobre reacciones frente a **clonación de"
    " voz, deepfakes y suplantación**, evaluado bajo la **Recomendación sobre la"
    " Ética de la Inteligencia Artificial de la UNESCO**."
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Comentarios Analizados", f"{len(df_filtrado):,}")
col2.metric(
    "Tasa de Negatividad",
    f"{(df_filtrado['sentimiento'] == 'negativo').mean() * 100:.1f}%"
    if len(df_filtrado)
    else "0%",
)
col3.metric(
    "Polaridad Media (Score)",
    f"{df_filtrado['sentiment_score'].mean():.3f}" if len(df_filtrado) else "0",
)
col4.metric(
    "Intensidad Emocional Media",
    f"{df_filtrado['sentiment_magnitude'].mean():.3f}"
    if len(df_filtrado)
    else "0",
)

st.markdown("---")

# ==============================================================================
# PESTAÑAS DE NAVEGACIÓN POR DIMENSIÓN Y PREGUNTA DE INVESTIGACIÓN
# ==============================================================================
tab0, tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🌍 Problemática y UNESCO",
    "📊 P1: Tipo de Video",
    "🔍 P2: Escepticismo y Autenticidad",
    "⚠️ P3: Riesgos Percibidos",
    "⚡ P4: Polarización e Intensidad",
    "💬 Explorador de Comentarios",
])

# ------------------------------------------------------------------------------
# TAB 0: PROBLEMÁTICA Y MARCO ÉTICO UNESCO
# ------------------------------------------------------------------------------
with tab0:
  st.subheader("Planteamiento de la Problemática")
  st.write(
      "La democratización de modelos generativos de síntesis de voz y video"
      " (deepfakes) ha reducido a segundos el tiempo necesario para clonar la"
      " identidad biométrica de una persona. Esto ha detonado estafas"
      " telefónicas, secuestros virtuales, desinformación y una crisis de"
      " confianza sobre qué contenidos digitales son auténticos."
  )

  st.subheader("Alineación con los Valores y Principios de la UNESCO")
  c_u1, c_u2 = st.columns(2)
  with c_u1:
    st.markdown("""
        * **Seguridad y Protección (P3):** Los sistemas de IA no deben causar daños físicos, psicológicos ni patrimoniales. Evaluamos el impacto del fraude y la extorsión por voz sintética.
        * **Transparencia y Explicabilidad (P2):** Las personas tienen derecho a saber cuándo interactúan con contenido generado por IA. Medimos la duda y el escepticismo ciudadano.
        """)
  with c_u2:
    st.markdown("""
        * **Sensibilización y Alfabetización Digital (P1):** Comparamos cómo los contenidos educativos frente a los casos reales moldean la comprensión y capacidad de defensa del público.
        * **Gobernanza Democrática y Cohesión Social (P4):** Identificamos los focos de mayor polarización emocional donde urge regulación y responsabilidad.
        """)

# ------------------------------------------------------------------------------
# TAB 1: PREGUNTA 1 - PERCEPCIÓN SEGÚN TIPO DE VIDEO
# ------------------------------------------------------------------------------
with tab1:
  st.subheader(
      "Pregunta 1: ¿Cómo varían la polaridad y la intensidad emocional según"
      " el tipo de video?"
  )
  st.caption(
      "Marco UNESCO: Sensibilización y Alfabetización Mediática e"
      " Informacional."
  )

  if len(df_filtrado) > 0:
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
      fig_p1_scatter = px.bar(
          p1_df,
          x="macro_tipo_video",
          y=["Polaridad_Media", "Intensidad_Media"],
          barmode="group",
          title="Polaridad Neta vs. Intensidad Emocional por Tipo de Video",
          labels={
              "value": "Puntuación (-1 a +1)",
              "macro_tipo_video": "Enfoque del Video",
              "variable": "Métrica",
          },
          color_discrete_sequence=["#e74c3c", "#2980b9"],
      )
      st.plotly_chart(fig_p1_scatter, use_container_width=True)

    with c2:
      fig_p1_stack = px.bar(
          p1_df,
          x="macro_tipo_video",
          y=["Negativo_Pct", "Neutro_Pct", "Positivo_Pct"],
          title="Distribución Porcentual de Sentimiento por Tipo de Video",
          labels={
              "value": "Porcentaje (%)",
              "macro_tipo_video": "Enfoque del Video",
              "variable": "Sentimiento",
          },
          color_discrete_map={
              "Negativo_Pct": "#d9534f",
              "Neutro_Pct": "#95a5a6",
              "Positivo_Pct": "#2ecc71",
          },
      )
      st.plotly_chart(fig_p1_stack, use_container_width=True)

    st.dataframe(p1_df, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 2: PREGUNTA 2 - ESCEPTICISMO, CONFIANZA Y AUTENTICIDAD
# ------------------------------------------------------------------------------
with tab2:
  st.subheader(
      "Pregunta 2: ¿Qué patrones de escepticismo o confianza aparecen frente a"
      " la autenticidad de voces/videos por IA?"
  )
  st.caption(
      "Marco UNESCO: Transparencia, Explicabilidad y Derecho a la Información"
      " Veraz."
  )

  if len(df_filtrado) > 0:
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
          hole=0.4,
          title="Distribución de Posturas frente a la Autenticidad",
      )
      st.plotly_chart(fig_p2_pie, use_container_width=True)

    with c2:
      fig_p2_box = px.box(
          df_filtrado,
          x="postura_autenticidad",
          y="sentiment_score",
          color="postura_autenticidad",
          title="Dispersión de Polaridad Emocional según Postura Epistémica",
          labels={
              "postura_autenticidad": "Postura",
              "sentiment_score": "Sentiment Score (-1 a +1)",
          },
      )
      fig_p2_box.update_layout(showlegend=False)
      st.plotly_chart(fig_p2_box, use_container_width=True)

    st.dataframe(p2_df, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 3: PREGUNTA 3 - DIMENSIONES DE RIESGO PERCIBIDO Y COOCURRENCIA
# ------------------------------------------------------------------------------
with tab3:
  st.subheader(
      "Pregunta 3: ¿Cuáles son los principales riesgos percibidos y cómo"
      " coocurren entre sí?"
  )
  st.caption(
      "Marco UNESCO: Seguridad, Protección y Derecho a la Privacidad y"
      " Dignidad Humana."
  )

  if len(df_filtrado) > 0:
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
          title="Polaridad por Dimensión de Riesgo Percibido",
          color_discrete_map={
              "Negativo (%)": "#d9534f",
              "Neutro (%)": "#95a5a6",
              "Positivo (%)": "#2ecc71",
          },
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
          color_continuous_scale="YlOrRd",
          title="Matriz de Coocurrencia entre Riesgos y Temáticas",
      )
      st.plotly_chart(fig_p3_heat, use_container_width=True)

    st.dataframe(
        df_r.sort_values(by="Menciones", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

# ------------------------------------------------------------------------------
# TAB 4: PREGUNTA 4 - POLARIZACIÓN E INTENSIDAD DE LA CONVERSACIÓN
# ------------------------------------------------------------------------------
with tab4:
  st.subheader(
      "Pregunta 4: ¿Qué videos o subtemas generan conversaciones más polarizadas"
      " y de alta intensidad?"
  )
  st.caption(
      "Marco UNESCO: Gobernanza Democrática, Cohesión Social y"
      " Responsabilidad."
  )

  if len(df_filtrado) > 0:
    filas_v = []
    for (vid, titulo, macro, idioma), sub in df_filtrado.groupby(
        ["video_id", "titulo_video", "macro_tipo_video", "idioma_video"]
    ):
      p_pos = (sub["sentimiento"] == "positivo").mean()
      p_neg = (sub["sentimiento"] == "negativo").mean()
      balance = 2.0 * min(p_pos, p_neg)
      intensidad = float(sub["sentiment_magnitude"].mean())
      filas_v.append({
          "Video": titulo[:48] + "..." if len(titulo) > 48 else titulo,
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
        color_continuous_scale="Turbo",
        title=(
            "Mapa de Polarización por Video (Posturas Opuestas vs. Volumen)"
        ),
    )
    st.plotly_chart(fig_p4, use_container_width=True)
    st.dataframe(df_v, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 5: EXPLORADOR DE COMENTARIOS REALES
# ------------------------------------------------------------------------------
with tab5:
  st.subheader("Explorador de Evidencia Cualitativa (Comentarios Reales)")
  busqueda = st.text_input(
      "Buscar palabra o frase en los comentarios (ej. 'voz', 'clon', 'fake',"
      " 'banco', 'palabra clave'):"
  )
  df_muestra = df_filtrado
  if busqueda.strip():
    df_muestra = df_muestra[
        df_muestra["comentario_limpio"].str.contains(
            busqueda.strip(), case=False, na=False
        )
    ]

  st.write(f"Coincidencias encontradas: **{len(df_muestra):,}**")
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