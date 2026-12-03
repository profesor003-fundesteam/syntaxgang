# ==============================================================================
# MÓDULO DE ANÁLISIS DE RIESGOS PERCIBIDOS - PREGUNTA 3 (src/pregunta3_riesgos.py)
# ==============================================================================

import os  # Para verificar archivos y construir rutas de salida en la carpeta datos/
import matplotlib  # Librería base de visualización

# Usar backend 'Agg' (sin interfaz gráfica) para guardar imágenes .png sin abrir ventanas emergentes
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # Para generar y personalizar los gráficos estadísticos
import numpy as np  # Para operaciones matriciales en el mapa de calor de coocurrencia
import pandas as pd  # Para agrupar datos, calcular métricas y exportar tablas resumen

# Diccionario de etiquetas legibles para presentar cada tema en tablas y gráficos
NOMBRES_TEMAS = {
    'clonacion_voz_video': 'Clonación de Voz/Video',
    'suplantacion_fraude': 'Suplantación y Fraude',
    'prevencion_verificacion': 'Prevención y Verificación',
    'etica_impacto_social': 'Ética e Impacto Social',
    'duda_escepticismo': 'Duda y Escepticismo',
}


def ejecutar_analisis_riesgos(ruta_datos='datos'):
  """Responde a la Pregunta 3 analizando los riesgos percibidos por categoría temática,

  su carga de sentimiento y la coocurrencia entre riesgos, exportando tablas CSV
  y gráficos PNG en la carpeta datos/.
  """
  # 1. Definir ruta del dataset final procesado (con temáticas y sentimiento)
  ruta_entrada = os.path.join(ruta_datos, 'comentarios_procesados.csv')

  if not os.path.exists(ruta_entrada):
    raise FileNotFoundError(
        f'No se encontró {ruta_entrada}. Ejecuta primero sentiment.py.'
    )

  df = pd.read_csv(ruta_entrada)
  total_comentarios = len(df)
  columnas_temas = list(NOMBRES_TEMAS.keys())

  # 2. Calcular indicadores clave (KPIs) para cada una de las 5 dimensiones temáticas
  resumen_filas = []
  for tema in columnas_temas:
    col_bandera = f'tema_{tema}'
    # Filtrar únicamente los comentarios donde aparece el tema actual (bandera == 1)
    sub_df = df[df[col_bandera] == 1]
    n_menciones = len(sub_df)

    if n_menciones > 0:
      pct_corpus = (n_menciones / total_comentarios) * 100
      pct_negativo = (sub_df['sentimiento'] == 'negativo').mean() * 100
      pct_neutro = (sub_df['sentimiento'] == 'neutro').mean() * 100
      pct_positivo = (sub_df['sentimiento'] == 'positivo').mean() * 100
      score_promedio = sub_df['sentiment_score'].mean()
      magnitud_promedio = sub_df['sentiment_magnitude'].mean()
      likes_promedio = sub_df['likes_comentario'].mean()
    else:
      pct_corpus = pct_negativo = pct_neutro = pct_positivo = 0.0
      score_promedio = magnitud_promedio = likes_promedio = 0.0

    resumen_filas.append({
        'tema_clave': tema,
        'categoria': NOMBRES_TEMAS[tema],
        'menciones': n_menciones,
        'porcentaje_corpus': round(pct_corpus, 2),
        'pct_negativo': round(pct_negativo, 2),
        'pct_neutro': round(pct_neutro, 2),
        'pct_positivo': round(pct_positivo, 2),
        'sentiment_score_medio': round(score_promedio, 4),
        'sentiment_magnitude_media': round(magnitud_promedio, 4),
        'likes_promedio': round(likes_promedio, 2),
    })

  # Ordenar categorías de mayor a menor frecuencia de mención
  df_resumen = pd.DataFrame(resumen_filas).sort_values(
      by='menciones', ascending=False
  )
  ruta_tabla_riesgos = os.path.join(ruta_datos, 'pregunta3_resumen_riesgos.csv')
  df_resumen.to_csv(ruta_tabla_riesgos, index=False, encoding='utf-8')

  # 3. Calcular matriz de coocurrencia (cuántas veces aparecen dos temas juntos en un comentario)
  cols_banderas = [f'tema_{t}' for t in columnas_temas]
  matriz_binaria = df[cols_banderas].values
  coocurrencia = np.dot(matriz_binaria.T, matriz_binaria)

  etiquetas_legibles = [NOMBRES_TEMAS[t] for t in columnas_temas]
  df_coocurrencia = pd.DataFrame(
      coocurrencia, index=etiquetas_legibles, columns=etiquetas_legibles
  )
  ruta_coocurrencia = os.path.join(ruta_datos, 'pregunta3_coocurrencia.csv')
  df_coocurrencia.to_csv(ruta_coocurrencia, encoding='utf-8')

  # 4. Gráfico 1: Barras apiladas de distribución de sentimiento por categoría de riesgo
  fig, ax = plt.subplots(figsize=(10, 6))
  df_plot = df_resumen.sort_values(by='menciones', ascending=True)
  categorias = df_plot['categoria']

  p_neg = df_plot['pct_negativo']
  p_neu = df_plot['pct_neutro']
  p_pos = df_plot['pct_positivo']

  ax.barh(categorias, p_neg, color='#d9534f', label='Negativo (%)')
  ax.barh(categorias, p_neu, left=p_neg, color='#95a5a6', label='Neutro (%)')
  ax.barh(
      categorias, p_pos, left=p_neg + p_neu, color='#2ecc71', label='Positivo (%)'
  )

  # Añadir etiquetas de porcentaje sobre el segmento negativo (indicador principal de alarma)
  for idx, val in enumerate(p_neg):
    if val >= 8:
      ax.text(
          val / 2,
          idx,
          f'{val:.1f}%',
          va='center',
          ha='center',
          color='white',
          fontweight='bold',
          fontsize=9,
      )

  ax.set_xlabel('Distribución porcentual del sentimiento (%)')
  ax.set_title(
      'Pregunta 3: Polaridad emocional por dimensión de riesgo percibido'
  )
  ax.set_xlim(0, 100)
  ax.legend(loc='lower right')
  plt.tight_layout()

  ruta_graf1 = os.path.join(ruta_datos, 'pregunta3_sentimiento_por_riesgo.png')
  plt.savefig(ruta_graf1, dpi=300)
  plt.close(fig)

  # 5. Gráfico 2: Mapa de calor (Heatmap) de coocurrencia entre temas
  fig2, ax2 = plt.subplots(figsize=(8, 6))
  im = ax2.imshow(coocurrencia, cmap='YlOrRd')

  ax2.set_xticks(np.arange(len(etiquetas_legibles)))
  ax2.set_yticks(np.arange(len(etiquetas_legibles)))
  ax2.set_xticklabels(etiquetas_legibles, rotation=30, ha='right')
  ax2.set_yticklabels(etiquetas_legibles)

  # Escribir el número exacto de comentarios compartidos dentro de cada celda
  for i in range(len(etiquetas_legibles)):
    for j in range(len(etiquetas_legibles)):
      valor = coocurrencia[i, j]
      color_texto = 'white' if valor > coocurrencia.max() * 0.55 else 'black'
      ax2.text(
          j, i, f'{valor:,}', ha='center', va='center', color=color_texto, fontsize=9
      )

  ax2.set_title('Pregunta 3: Matriz de coocurrencia entre temas y riesgos')
  fig2.colorbar(im, ax=ax2, label='Número de comentarios')
  plt.tight_layout()

  ruta_graf2 = os.path.join(ruta_datos, 'pregunta3_coocurrencia_temas.png')
  plt.savefig(ruta_graf2, dpi=300)
  plt.close(fig2)

  print(f'[Pregunta 3] Tablas y gráficos guardados en {ruta_datos}/')