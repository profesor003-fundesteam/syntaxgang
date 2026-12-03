# ==============================================================================
# MÓDULO DE CLASIFICACIÓN TEMÁTICA BILINGÜE (src/analisis_temas.py)
# ==============================================================================

import os  # Para verificar la existencia de archivos y construir rutas de forma segura
import re  # Para evaluar patrones de búsqueda (expresiones regulares) en español e inglés
import pandas as pd  # Para leer los comentarios limpios y guardar el dataset enriquecido con temas

# Diccionario maestro de reglas temáticas bilingües (Español + Inglés).
# Cada clave representa una dimensión analítica del proyecto y su valor es una
# expresión regular compilada con re.IGNORECASE (insensible a mayúsculas/minúsculas).
PATRONES_TEMAS = {
    # 1. Tecnología de síntesis de voz, clonación de audio/video y deepfakes
    'clonacion_voz_video': re.compile(
        r'\b(clon\w*|deep\s?fake\w*|voz\s+sint[eé]tica|voice\s+clon\w*|'
        r'suplantaci[oó]n\s+de\s+voz|synthetic\s+voice|ai\s+voice|voz\s+de\s+ia|'
        r'imitaci[oó]n\s+de\s+voz|avatar\w*|elevenlabs|lip\s?sync)\b',
        re.IGNORECASE,
    ),
    # 2. Delitos financieros, extorsiones, secuestros virtuales y engaños
    'suplantacion_fraude': re.compile(
        r'\b(estaf\w*|fraud\w*|scam\w*|enga[ñn]\w*|extorsi[oó]n\w*|'
        r'secuestro\s+virtual|virtual\s+kidnapping|suplant\w*|impersonat\w*|'
        r'rob\w*|phishing|dinero|money|banco|bank|transferencia|transfer)\b',
        re.IGNORECASE,
    ),
    # 3. Medidas de defensa, contraseñas familiares, verificación y detección
    'prevencion_verificacion': re.compile(
        r'\b(preven\w*|verific\w*|palabra\s+clave|safe\s?word|code\s?word|'
        r'contrase[ñn]a|password|colgar|hang\s+up|llamar\s+de\s+vuelta|call\s+back|'
        r'autentic\w*|detect\w*|proteg\w*|protect\w*|cuidado|careful|alerta|alert)\b',
        re.IGNORECASE,
    ),
    # 4. Impacto social, legislación, privacidad, miedo y dilemas éticos
    'etica_impacto_social': re.compile(
        r'\b([eé]tic\w*|ethic\w*|ley\w*|law\w*|regulaci[oó]n\w*|regulat\w*|'
        r'legal\w*|privacidad|privacy|peligr\w*|danger\w*|miedo|scary|terrifying|'
        r'distop[ií]a|dystopia|sociedad|society|consentimiento|consent|crimen|crime)\b',
        re.IGNORECASE,
    ),
    # 5. Escepticismo, críticas a la veracidad del video o percepción de falsedad
    'duda_escepticismo': re.compile(
        r'\b(fals[oa]\w*|fake|mentira\w*|lie\w*|actuad[oa]\w*|staged|scripted|'
        r'no\s+creo|don\'t\s+believe|dud\w*|doubt\w*|clickbait|exagerad\w*|'
        r'imposible|impossible|bs|bullshit)\b',
        re.IGNORECASE,
    ),
}


def clasificar_comentario(texto):
  """Evalúa un comentario contra los 5 patrones temáticos y devuelve:

  - Una lista con las etiquetas detectadas (o ['otros'] si no coincide ninguna).
  - Un diccionario booleano (1/0) por cada categoría temática.
  """
  texto_str = str(texto) if isinstance(texto, str) else ''
  temas_detectados = []
  banderas = {}

  # Evaluar cada patrón temático sobre el comentario
  for nombre_tema, patron in PATRONES_TEMAS.items():
    coincide = bool(patron.search(texto_str))
    banderas[f'tema_{nombre_tema}'] = int(
        coincide
    )  # 1 si aparece el tema, 0 si no
    if coincide:
      temas_detectados.append(nombre_tema)

  # Si no coincidió con ninguna categoría específica, asignar etiqueta residual 'otros'
  if not temas_detectados:
    temas_detectados = ['otros']

  return temas_detectados, banderas


def ejecutar_analisis_temas(ruta_datos='datos'):
  """Carga los comentarios limpios, aplica la clasificación temática bilingüe

  y guarda el dataset enriquecido en datos/comentarios_limpios_tematicas.csv.
  """
  # 1. Definir rutas de entrada (limpios) y salida (con columnas temáticas)
  ruta_entrada = os.path.join(ruta_datos, 'comentarios_limpios.csv')
  ruta_salida = os.path.join(ruta_datos, 'comentarios_limpios_tematicas.csv')

  # 2. Verificar que exista el archivo generado por transform.py
  if not os.path.exists(ruta_entrada):
    raise FileNotFoundError(
        f'No se encontró {ruta_entrada}. Ejecuta primero transform.py.'
    )

  # 3. Cargar el dataset limpio
  df = pd.read_csv(ruta_entrada)

  # 4. Clasificar cada comentario fila por fila
  listas_temas = []
  filas_banderas = []

  for texto in df['comentario_limpio']:
    temas, banderas = clasificar_comentario(texto)
    listas_temas.append(','.join(temas))  # Ej: 'suplantacion_fraude,prevencion_verificacion'
    filas_banderas.append(banderas)

  # 5. Agregar columnas de resumen temático al DataFrame
  df['temas_detectados'] = listas_temas
  # Tema principal: toma la primera etiqueta detectada (o 'otros')
  df['tema_principal'] = [t.split(',')[0] for t in listas_temas]
  # Conteo de cuántos temas distintos coocurren en el mismo comentario (0 si es 'otros')
  df['num_temas'] = [
      0 if t == 'otros' else len(t.split(',')) for t in listas_temas
  ]

  # 6. Unir las columnas binarias (tema_clonacion_voz_video, tema_suplantacion_fraude, etc.)
  df_banderas = pd.DataFrame(filas_banderas)
  df_final = pd.concat([df.reset_index(drop=True), df_banderas], axis=1)

  # 7. Exportar el resultado en UTF-8
  df_final.to_csv(ruta_salida, index=False, encoding='utf-8')
  print(
      f'[Temas] Clasificación completada para {len(df_final):,} comentarios en'
      f' {ruta_salida}'
  )