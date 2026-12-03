# ==============================================================================
# ORQUESTADOR PRINCIPAL DEL PIPELINE ETL Y NLP (main.py)
# ==============================================================================

import argparse  # Permite recibir y leer argumentos opcionales desde la terminal (ej. --extraer)

# Importar las funciones ejecutoras de cada módulo del paquete src/
from src.analisis_preguntas import ejecutar_analisis_preguntas_1_2_4
from src.analisis_temas import ejecutar_analisis_temas
from src.extract_youtube import ejecutar_extraccion
from src.pregunta3_riesgos import ejecutar_analisis_riesgos
from src.sentiment import ejecutar_sentimiento
from src.transform import ejecutar_transformacion


def main():
  """Coordina la ejecución secuencial de todas las etapas del proyecto:

  1. Extracción desde YouTube API (opcional con --extraer).
  2. Limpieza, deduplicación y normalización (Transform).
  3. Clasificación temática bilingüe por expresiones regulares.
  4. Análisis de sentimiento con XLM-RoBERTa.
  5. Análisis de riesgos percibidos y gráficos (Pregunta 3).
  6. Análisis estadístico para las Preguntas 1, 2 y 4.
  """
  # 1. Configurar el analizador de comandos de terminal
  parser = argparse.ArgumentParser(
      description="Pipeline ETL y Análisis NLP - Proyecto_SentinelAI"
  )

  # Bandera opcional: si se incluye --extraer, consulta la API de YouTube antes de procesar
  parser.add_argument(
      "--extraer",
      action="store_true",
      help="Ejecuta la consulta a la API de YouTube antes del procesamiento",
  )

  # Bandera opcional: obliga a recalcular el modelo de sentimiento aunque ya exista el CSV
  parser.add_argument(
      "--forzar-sentimiento",
      action="store_true",
      help=(
          "Recalcula la inferencia de sentimiento aunque ya exista el archivo"
          " procesado"
      ),
  )

  # Capturar los argumentos que el usuario escribió al ejecutar el comando
  args = parser.parse_args()

  print("=" * 60)
  print("INICIANDO PIPELINE - PROYECTO SENTINEL AI")
  print("=" * 60)

  # 2. Fase E (Extract): Solo consulta la API de YouTube si se pasa la bandera --extraer
  if args.extraer:
    print("\n[1/6] Ejecutando extracción desde YouTube API...")
    ejecutar_extraccion()
  else:
    print(
        "\n[1/6] Extracción omitida (usando datos locales en"
        " datos/comentarios_raw.csv)"
    )

  # 3. Fase T (Transform): Limpieza de URLs, espacios, nulos y duplicados
  print("\n[2/6] Ejecutando limpieza y transformación...")
  ejecutar_transformacion()

  # 4. Fase NLP 1: Etiquetado temático bilingüe (5 categorías + 'otros')
  print("\n[3/6] Ejecutando clasificación temática...")
  ejecutar_analisis_temas()

  # 5. Fase NLP 2: Inferencia de polaridad y magnitud emocional con Transformers
  print("\n[4/6] Ejecutando análisis de sentimiento...")
  ejecutar_sentimiento(forzar=args.forzar_sentimiento)

  # 6. Fase Analítica 1: Métricas de riesgos percibidos y exportación de gráficos (Pregunta 3)
  print("\n[5/6] Ejecutando análisis de riesgos y gráficos (Pregunta 3)...")
  ejecutar_analisis_riesgos()

  # 7. Fase Analítica 2: Tablas resumen para Preguntas 1, 2 y 4
  print("\n[6/6] Ejecutando análisis de Preguntas 1, 2 y 4...")
  ejecutar_analisis_preguntas_1_2_4()

  print("\n" + "=" * 60)
  print("PIPELINE COMPLETADO. Revisa la carpeta datos/ para ver los resultados.")
  print("=" * 60)


# Punto de entrada estándar: ejecuta main() únicamente cuando este script se corre directamente
if __name__ == "__main__":
  main()