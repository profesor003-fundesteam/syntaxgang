# ==============================================================================
# MÓDULO DE EXTRACCIÓN DE DATOS DESDE YOUTUBE API (src/extract_youtube.py)
# ==============================================================================

from datetime import datetime, timezone  # Para registrar la fecha y hora exacta de la extracción en formato UTC
import os  # Para manejar rutas de archivos, crear carpetas y leer variables de entorno
from dotenv import load_dotenv  # Para cargar las variables secretas desde el archivo .env
from googleapiclient.discovery import build  # Cliente oficial de Google para conectarse a la API de YouTube Data v3
import pandas as pd  # Para estructurar los datos extraídos en tablas (DataFrames) y exportarlos a CSV

# Carga en memoria las variables definidas en el archivo .env (como YOUTUBE_API_KEY)
load_dotenv()

# Catálogo curado de los 24 videos sobre clonación de voz, deepfakes y estafas con IA.
# Cada diccionario define el ID del video en YouTube, su categoría temática y su idioma principal.
VIDEOS_CATALOGO = [
    # --- Bloque 1: Catálogo inicial (15 videos, mayoría en inglés y casos de referencia) ---
    {
        'video_id': 'HiCTQhIVgS8',
        'tipo_video': 'estafa_prevencion',
        'idioma_video': 'en',
    },
    {
        'video_id': 'Hrdq4Gjcb9A',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'en',
    },
    {
        'video_id': 'Dfo2MMGZTvU',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'en',
    },
    {
        'video_id': 'IdT-8MnvuXk',
        'tipo_video': 'estafa_video_suplantacion',
        'idioma_video': 'en',
    },
    {
        'video_id': 'hB1u6ryiIzY',
        'tipo_video': 'demostracion_estafa',
        'idioma_video': 'es',
    },
    {
        'video_id': 'miaTmeR42zo',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'es',
    },
    {
        'video_id': '6QE6-0SIl5U',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'es',
    },
    {
        'video_id': 'pg5WtBjox-Y',
        'tipo_video': 'analisis_etico_legal',
        'idioma_video': 'en',
    },
    {
        'video_id': 'pJZYd_65xs4',
        'tipo_video': 'estafa_prevencion',
        'idioma_video': 'en',
    },
    {
        'video_id': 'V6_jCGzR020',
        'tipo_video': 'estafa_prevencion',
        'idioma_video': 'en',
    },
    {
        'video_id': 'pkF3m5wVUYI',
        'tipo_video': 'explicacion_tecnica_etica',
        'idioma_video': 'en',
    },
    {
        'video_id': 'GMoOCKkcd_w',
        'tipo_video': 'deteccion_cientifica',
        'idioma_video': 'en',
    },
    {
        'video_id': '3wVpVH0Wa6E',
        'tipo_video': 'demostracion_tecnica',
        'idioma_video': 'en',
    },
    {
        'video_id': 'gcZwE5cM4xs',
        'tipo_video': 'demostracion_social',
        'idioma_video': 'en',
    },
    {
        'video_id': 'Fyzr6jbSI_I',
        'tipo_video': 'explicacion_tecnica_etica',
        'idioma_video': 'en',
    },
    # --- Bloque 2: Ampliación en español (9 videos para balancear el análisis hispanohablante) ---
    {
        'video_id': 'Zytn-6LayWg',
        'tipo_video': 'demostracion_estafa',
        'idioma_video': 'es',
    },
    {
        'video_id': 'PR9nTMysRkA',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'es',
    },
    {
        'video_id': 'WzK1MBEpkJ0',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'es',
    },
    {
        'video_id': 'ioiHJpoUiIY',
        'tipo_video': 'estafa_prevencion',
        'idioma_video': 'es',
    },
    {
        'video_id': '4If7KHX-lvc',
        'tipo_video': 'explicacion_tecnica_etica',
        'idioma_video': 'es',
    },
    {
        'video_id': 'lSTM_MtJc5o',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'es',
    },
    {
        'video_id': 'S2IUl50Fb60',
        'tipo_video': 'demostracion_estafa',
        'idioma_video': 'es',
    },
    {
        'video_id': 'RftVwSvKNKg',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'es',
    },
    {
        'video_id': 'srr0rRgF2Fw',
        'tipo_video': 'estafa_caso_real',
        'idioma_video': 'es',
    },
]


def ejecutar_extraccion(ruta_datos='datos', max_comentarios_por_video=300):
  """Extrae los comentarios principales y metadatos de cada video en VIDEOS_CATALOGO

  y los guarda de forma incremental (sin duplicados) en archivos CSV.
  """
  # 1. Crear la carpeta 'datos/' si aún no existe en el proyecto
  os.makedirs(ruta_datos, exist_ok=True)

  # 2. Recuperar la clave secreta de la API desde el entorno; detener si no está configurada
  api_key = os.getenv('YOUTUBE_API_KEY')
  if not api_key:
    raise EnvironmentError('Falta YOUTUBE_API_KEY en el archivo .env')

  # 3. Inicializar el cliente de conexión con YouTube Data API v3
  youtube = build('youtube', 'v3', developerKey=api_key)

  # 4. Definir las rutas de salida donde se guardarán los comentarios crudos y el resumen de videos
  ruta_raw = os.path.join(ruta_datos, 'comentarios_raw.csv')
  ruta_videos = os.path.join(ruta_datos, 'videos_metadata.csv')

  comentarios_nuevos = []  # Lista temporal para almacenar todos los comentarios recolectados
  resumen_videos = []  # Lista temporal para registrar cuántos comentarios se obtuvieron por video

  # 5. Iterar sobre cada uno de los 24 videos del catálogo
  for video in VIDEOS_CATALOGO:
    vid = video['video_id']

    # Consultar a la API el título oficial del video usando su video_id
    info_vid = youtube.videos().list(part='snippet', id=vid).execute()
    items_vid = info_vid.get('items', [])
    titulo_video = (
        items_vid[0]['snippet']['title'] if items_vid else 'Sin título'
    )

    # Preparar la primera petición de hilos de comentarios (máximo 100 por página de API)
    request = youtube.commentThreads().list(
        part='snippet', videoId=vid, maxResults=100, textFormat='plainText'
    )
    extraidos = 0  # Contador de comentarios extraídos para el video actual

    # Paginar resultados mientras haya páginas siguientes y no se alcance el límite definido (300)
    while request and extraidos < max_comentarios_por_video:
      response = request.execute()

      # Recorrer cada hilo de comentario devuelto en la página actual
      for item in response.get('items', []):
        # Acceder al bloque de información del comentario principal (top-level)
        top = item['snippet']['topLevelComment']['snippet']

        # Estructurar todos los campos relevantes del comentario en un diccionario
        comentarios_nuevos.append({
            'comment_id': item['snippet']['topLevelComment'][
                'id'
            ],  # ID único del comentario
            'video_id': vid,  # ID del video al que pertenece
            'titulo_video': titulo_video,  # Título oficial del video
            'tipo_video': video.get(
                'tipo_video', ''
            ),  # Categoría asignada en el catálogo
            'idioma_video': video.get(
                'idioma_video', ''
            ),  # Idioma esperado ('en' o 'es')
            'autor': top.get(
                'authorDisplayName', ''
            ),  # Nombre público del usuario
            'comentario_raw': top.get(
                'textDisplay', ''
            ),  # Texto original sin limpiar
            'likes_comentario': top.get(
                'likeCount', 0
            ),  # Cantidad de 'Me gusta'
            'fecha_publicacion': top.get(
                'publishedAt', ''
            ),  # Fecha en que se publicó en YouTube
            'fecha_extraccion': datetime.now(timezone.utc).strftime(
                '%Y-%m-%dT%H:%M:%SZ'
            ),  # Marca temporal de captura
        })

        extraidos += 1
        # Cortar el bucle interno si ya alcanzamos el tope de comentarios para este video
        if extraidos >= max_comentarios_por_video:
          break

      # Solicitar la siguiente página de comentarios (devuelve None si ya no hay más)
      request = youtube.commentThreads().list_next(request, response)

    # Guardar el resumen estadístico de extracción para este video
    resumen_videos.append({
        'video_id': vid,
        'titulo_video': titulo_video,
        'tipo_video': video.get('tipo_video', ''),
        'idioma_video': video.get('idioma_video', ''),
        'comentarios_extraidos': extraidos,
    })
    print(f'[Extract] {vid} ({titulo_video[:35]}...): {extraidos} comentarios')

  # 6. Consolidación incremental: unir los comentarios nuevos con los existentes (si ya había un CSV previo)
  df_nuevos = pd.DataFrame(comentarios_nuevos)
  if os.path.exists(ruta_raw):
    df_existente = pd.read_csv(ruta_raw)
    df_total = pd.concat([df_existente, df_nuevos], ignore_index=True)
  else:
    df_total = df_nuevos

  # 7. Eliminar cualquier comentario repetido usando su ID único y guardar los CSV finales en UTF-8
  df_total = df_total.drop_duplicates(subset=['comment_id'])
  df_total.to_csv(ruta_raw, index=False, encoding='utf-8')
  pd.DataFrame(resumen_videos).drop_duplicates(subset=['video_id']).to_csv(
      ruta_videos, index=False, encoding='utf-8'
  )

  print(f'[Extract] Total comentarios consolidados: {len(df_total):,}')