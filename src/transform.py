# ==============================================================================
# MÓDULO DE LIMPIEZA Y TRANSFORMACIÓN DE DATOS (src/transform.py)
# ==============================================================================

import os  # Para verificar la existencia de archivos y construir rutas compatibles entre sistemas operativos
import re  # Para aplicar expresiones regulares (limpieza de enlaces y espacios en blanco)
import pandas as pd  # Para manipular la tabla de comentarios, deduplicar y convertir tipos de datos


def limpiar_texto(texto):
  """Limpia un comentario individual eliminando enlaces web y normalizando

  espacios en blanco o saltos de línea innecesarios.
  """
  # Validar que el dato sea una cadena de texto; si es nulo o numérico, devolver vacío
  if not isinstance(texto, str):
    return ''

  # Eliminar cualquier enlace que empiece con 'http://', 'https://' o 'www.'
  texto = re.sub(r'http\S+|www\.\S+', '', texto)

  # Reemplazar saltos de línea, tabulaciones y espacios múltiples por un solo espacio limpio
  texto = re.sub(r'\s+', ' ', texto).strip()

  return texto


def ejecutar_transformacion(ruta_datos='datos', min_caracteres=3):
  """Carga los comentarios crudos, aplica reglas de calidad y deduplicación,

  calcula métricas básicas de longitud y exporta el dataset limpio.
  """
  # 1. Definir las rutas del archivo de entrada (crudo) y de salida (limpio)
  ruta_entrada = os.path.join(ruta_datos, 'comentarios_raw.csv')
  ruta_salida = os.path.join(ruta_datos, 'comentarios_limpios.csv')

  # 2. Verificar que exista el archivo generado por extract_youtube.py antes de procesar
  if not os.path.exists(ruta_entrada):
    raise FileNotFoundError(
        f'No se encontró {ruta_entrada}. Ejecuta primero extract_youtube.py.'
    )

  # 3. Cargar los datos crudos y registrar el conteo inicial para auditoría
  df = pd.read_csv(ruta_entrada)
  total_inicial = len(df)

  # 4. Eliminar filas donde el comentario original sea nulo (NaN) y quitar IDs repetidos
  df = df.dropna(subset=['comentario_raw']).copy()
  df = df.drop_duplicates(subset=['comment_id'])

  # 5. Aplicar la función de limpieza texto por texto creando la columna 'comentario_limpio'
  df['comentario_limpio'] = df['comentario_raw'].apply(limpiar_texto)

  # 6. Filtrar ruido: descartar comentarios que quedaron vacíos o con menos de 3 caracteres
  df = df[df['comentario_limpio'].str.len() >= min_caracteres].copy()

  # Eliminar spam repetido (mismo texto exacto publicado varias veces en el mismo video)
  df = df.drop_duplicates(subset=['video_id', 'comentario_limpio'])

  # 7. Calcular métricas auxiliares de longitud para análisis exploratorio posterior
  df['longitud_caracteres'] = df['comentario_limpio'].str.len()
  df['conteo_palabras'] = df['comentario_limpio'].str.split().str.len()

  # 8. Estandarizar tipos de datos: likes a número entero y fechas a formato datetime UTC
  df['likes_comentario'] = (
      pd.to_numeric(df['likes_comentario'], errors='coerce')
      .fillna(0)
      .astype(int)
  )
  df['fecha_publicacion'] = pd.to_datetime(
      df['fecha_publicacion'], errors='coerce', utc=True
  )

  # 9. Guardar el dataset limpio en formato CSV codificado en UTF-8
  df.to_csv(ruta_salida, index=False, encoding='utf-8')
  print(
      f'[Transform] {total_inicial:,} crudos -> {len(df):,} limpios guardados'
      f' en {ruta_salida}'
  )