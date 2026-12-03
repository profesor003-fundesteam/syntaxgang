# ==============================================================================
# MÓDULO DE ANÁLISIS DE PREGUNTAS 1, 2 Y 4 (src/analisis_preguntas.py)
# ==============================================================================

import os  # Para verificar archivos y construir rutas en la carpeta datos/
import numpy as np  # Para cálculos estadísticos (desviación estándar, índices compuestos)
import pandas as pd  # Para agrupar, cruzar variables y exportar tablas CSV resumen

# Mapeo de los tipos específicos del catálogo hacia las 3 macro-categorías de la Pregunta 1
MAPA_MACRO_TIPO_VIDEO = {
    'estafa_prevencion': 'Informativo / Educativo / Prevención',
    'explicacion_tecnica_etica': 'Informativo / Educativo / Prevención',
    'analisis_etico_legal': 'Informativo / Educativo / Prevención',
    'deteccion_cientifica': 'Informativo / Educativo / Prevención',
    'estafa_caso_real': 'Noticia / Caso Real',
    'estafa_video_suplantacion': 'Noticia / Caso Real',
    'demostracion_estafa': 'Demostración / Entretenimiento',
    'demostracion_tecnica': 'Demostración / Entretenimiento',
    'demostracion_social': 'Demostración / Entretenimiento',
}

# Nombres legibles de los subtemas para la Pregunta 4
NOMBRES_SUBTEMAS = {
    'clonacion_voz_video': 'Clonación de Voz/Video',
    'suplantacion_fraude': 'Suplantación y Fraude',
    'prevencion_verificacion': 'Prevención y Verificación',
    'etica_impacto_social': 'Ética e Impacto Social',
    'duda_escepticismo': 'Duda y Escepticismo',
}


def calcular_indice_polarizacion(sub_df):
  """Calcula un índice de polarización (0 a 1) combinando:

  1. Equilibrio entre posturas opuestas: 2 * min(%Positivo, %Negativo),
     que alcanza 1.0 cuando hay 50% positivos y 50% negativos.
  2. Intensidad emocional media (sentiment_magnitude).
  """
  if len(sub_df) == 0:
    return 0.0, 0.0
  pct_pos = (sub_df['sentimiento'] == 'positivo').mean()
  pct_neg = (sub_df['sentimiento'] == 'negativo').mean()
  # Balance de oposición (0 si todos opinan igual, 1 si están divididos 50/50)
  balance_oposicion = 2.0 * min(pct_pos, pct_neg)
  intensidad_media = float(sub_df['sentiment_magnitude'].mean())
  # Índice combinado de polarización con alta intensidad
  indice = round(balance_oposicion * intensidad_media, 4)
  return round(balance_oposicion, 4), indice


def ejecutar_analisis_preguntas_1_2_4(ruta_datos='datos'):
  """Genera las tablas resumen para las Preguntas 1, 2 y 4 a partir de

  datos/comentarios_procesados.csv.
  """
  ruta_entrada = os.path.join(ruta_datos, 'comentarios_procesados.csv')
  if not os.path.exists(ruta_entrada):
    raise FileNotFoundError(
        f'No se encontró {ruta_entrada}. Ejecuta primero el pipeline base.'
    )

  df = pd.read_csv(ruta_entrada)

  # ============================================================================
  # PREGUNTA 1: Percepción emocional según el tipo de video
  # ============================================================================
  df['macro_tipo_video'] = (
      df['tipo_video'].map(MAPA_MACRO_TIPO_VIDEO).fillna('Otros')
  )

  p1_macro = (
      df.groupby('macro_tipo_video', as_index=False)
      .agg(
          total_comentarios=('comment_id', 'count'),
          polaridad_media=('sentiment_score', 'mean'),
          polaridad_std=('sentiment_score', 'std'),
          intensidad_media=('sentiment_magnitude', 'mean'),
          pct_negativo=('sentimiento', lambda s: (s == 'negativo').mean() * 100),
          pct_neutro=('sentimiento', lambda s: (s == 'neutro').mean() * 100),
          pct_positivo=('sentimiento', lambda s: (s == 'positivo').mean() * 100),
          likes_promedio=('likes_comentario', 'mean'),
      )
      .round(4)
  )
  p1_macro.to_csv(
      os.path.join(ruta_datos, 'pregunta1_por_tipo_video.csv'),
      index=False,
      encoding='utf-8',
  )

  # ============================================================================
  # PREGUNTA 2: Escepticismo, confianza y autenticidad
  # ============================================================================
  # Clasificar cada comentario según su postura epistémica frente a la autenticidad
  def clasificar_postura_autenticidad(row):
    esc = row.get('tema_duda_escepticismo', 0) == 1
    ver = row.get('tema_prevencion_verificacion', 0) == 1
    if esc and ver:
      return 'Escepticismo + Verificación crítica'
    if esc:
      return 'Escepticismo / Duda de autenticidad'
    if ver:
      return 'Confianza cautelosa / Verificación'
    return 'Aceptación implícita (sin duda explícita)'

  df['postura_autenticidad'] = df.apply(clasificar_postura_autenticidad, axis=1)

  p2_resumen = (
      df.groupby('postura_autenticidad', as_index=False)
      .agg(
          total_comentarios=('comment_id', 'count'),
          porcentaje_corpus=(
              'comment_id',
              lambda s: round((len(s) / len(df)) * 100, 2),
          ),
          polaridad_media=('sentiment_score', 'mean'),
          intensidad_media=('sentiment_magnitude', 'mean'),
          pct_negativo=('sentimiento', lambda s: (s == 'negativo').mean() * 100),
          pct_neutro=('sentimiento', lambda s: (s == 'neutro').mean() * 100),
          pct_positivo=('sentimiento', lambda s: (s == 'positivo').mean() * 100),
          likes_promedio=('likes_comentario', 'mean'),
      )
      .round(4)
      .sort_values(by='total_comentarios', ascending=False)
  )
  p2_resumen.to_csv(
      os.path.join(ruta_datos, 'pregunta2_escepticismo_autenticidad.csv'),
      index=False,
      encoding='utf-8',
  )

  # ============================================================================
  # PREGUNTA 4: Polarización e intensidad de la conversación (por subtema y video)
  # ============================================================================
  # 4A. Polarización por subtema
  filas_p4_temas = []
  for clave, etiqueta in NOMBRES_SUBTEMAS.items():
    sub = df[df[f'tema_{clave}'] == 1]
    bal, idx_pol = calcular_indice_polarizacion(sub)
    filas_p4_temas.append({
        'subtema': etiqueta,
        'menciones': len(sub),
        'pct_negativo': round((sub['sentimiento'] == 'negativo').mean() * 100, 2),
        'pct_positivo': round((sub['sentimiento'] == 'positivo').mean() * 100, 2),
        'polaridad_media': round(float(sub['sentiment_score'].mean()), 4),
        'polaridad_std': round(float(sub['sentiment_score'].std()), 4),
        'intensidad_media': round(float(sub['sentiment_magnitude'].mean()), 4),
        'balance_oposicion': bal,
        'indice_polarizacion': idx_pol,
    })

  df_p4_temas = pd.DataFrame(filas_p4_temas).sort_values(
      by='indice_polarizacion', ascending=False
  )
  df_p4_temas.to_csv(
      os.path.join(ruta_datos, 'pregunta4_polarizacion_subtemas.csv'),
      index=False,
      encoding='utf-8',
  )

  # 4B. Polarización por video individual
  filas_p4_videos = []
  for (vid, titulo, tipo, idioma), sub in df.groupby(
      ['video_id', 'titulo_video', 'tipo_video', 'idioma_video']
  ):
    bal, idx_pol = calcular_indice_polarizacion(sub)
    filas_p4_videos.append({
        'video_id': vid,
        'titulo_video': titulo,
        'tipo_video': tipo,
        'macro_tipo_video': MAPA_MACRO_TIPO_VIDEO.get(tipo, 'Otros'),
        'idioma_video': idioma,
        'comentarios': len(sub),
        'pct_negativo': round((sub['sentimiento'] == 'negativo').mean() * 100, 2),
        'pct_positivo': round((sub['sentimiento'] == 'positivo').mean() * 100, 2),
        'polaridad_media': round(float(sub['sentiment_score'].mean()), 4),
        'intensidad_media': round(float(sub['sentiment_magnitude'].mean()), 4),
        'balance_oposicion': bal,
        'indice_polarizacion': idx_pol,
    })

  df_p4_videos = pd.DataFrame(filas_p4_videos).sort_values(
      by='indice_polarizacion', ascending=False
  )
  df_p4_videos.to_csv(
      os.path.join(ruta_datos, 'pregunta4_polarizacion_videos.csv'),
      index=False,
      encoding='utf-8',
  )

  print('[Preguntas 1, 2 y 4] Tablas analíticas exportadas correctamente en datos/')