# ==============================================================================
# ORQUESTADOR PRINCIPAL DEL PIPELINE ETL Y NLP (main.py)
# ==============================================================================

import argparse  # Para leer argumentos desde la terminal (ej. --extraer, --forzar-sentimiento)

# Importar las funciones principales de cada módulo dentro del paquete src/
from src.analisis_temas import ejecutar_analisis_temas
from src.extract_youtube import ejecutar_extraccion
from src.pregunta3_riesgos import ejecutar_analisis_riesgos
from src.sentiment import ejecutar_sentimiento
from src.transform import ejecutar_transformacion


def main():
  """Coordina la ejecución secuencial de todas las fases del proyecto:

  1. Extracción desde YouTube API (opcional con --extraer).
  2. Limpieza y deduplicación (Transform).
  3. Clasificación temática bilingüe.
  4. Análisis de sentimiento con XLM-RoBERTa.
  5. Análisis de riesgos percibidos y generación de gráficos (Pregunta 3).
  """
  # 1. Configurar el lector de comandos de terminal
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
      help="Recalcula la inferencia de sentimiento aunque ya exista el archivo procesado",
  )

  # Leer los argumentos ingresados por el usuario
  args = parser.parse_args()

  print("=" * 60)
  print("INICIANDO PIPELINE - PROYECTO SENTINEL AI")
  print("=" * 60)

  # 2. Fase E (Extract): Solo se ejecuta si el usuario pasa --extraer
  if args.extraer:
    print("\n[1/5] Ejecutando extracción desde YouTube API...")
    ejecutar_extraccion()
  else:
    print("\n[1/5] Extracción omitida (usando datos locales en datos/comentarios_raw.csv)")

  # 3. Fase T (Transform): Limpieza, normalización y deduplicación
  print("\n[2/5] Ejecutando limpieza y transformación...")
  ejecutar_transformacion()

  # 4. Fase NLP 1: Clasificación temática por expresiones regulares
  print("\n[3/5] Ejecutando clasificación temática...")
  ejecutar_analisis_temas()

  # 5. Fase NLP 2: Inferencia de sentimiento con Transformers
  print("\n[4/5] Ejecutando análisis de sentimiento...")
  ejecutar_sentimiento(forzar=args.forzar_sentimiento)

  # 6. Fase Analítica: Métricas de riesgos percibidos y exportación de gráficos (Pregunta 3)
  print("\n[5/5] Ejecutando análisis de riesgos y generando gráficos...")
  ejecutar_analisis_riesgos()

  print("\n" + "=" * 60)
  print("PIPELINE COMPLETADO. Revisa la carpeta datos/ para ver los resultados.")
  print("=" * 60)


# Punto de entrada estándar: garantiza que main() solo corra cuando se ejecuta este archivo
if __name__ == "__main__":
  main()