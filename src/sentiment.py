# ==============================================================================
# MÓDULO DE ANÁLISIS DE SENTIMIENTO CON TRANSFORMERS (src/sentiment.py)
# ==============================================================================

import os  # Para verificar la existencia de archivos y construir rutas de forma segura
import numpy as np  # Para operaciones numéricas y encontrar el índice de mayor probabilidad (argmax)
import pandas as pd  # Para leer el dataset con temáticas y guardar el dataset final procesado
import torch  # PyTorch: motor de deep learning para ejecutar el modelo y detectar GPU/CPU
from transformers import AutoModelForSequenceClassification, AutoTokenizer  # Herramientas de Hugging Face para cargar el tokenizador y la red neuronal preentrenada

# Identificador oficial del modelo multilingüe RoBERTa en Hugging Face (soporta español e inglés)
MODELO_SENTIMIENTO = 'cardiffnlp/twitter-xlm-roberta-base-sentiment'


def ejecutar_sentimiento(ruta_datos='datos', batch_size=32, forzar=False):
  """Aplica inferencia de análisis de sentimiento sobre los comentarios limpios

  y calcula probabilidades, polaridad neta (score) y magnitud emocional.
  """
  # 1. Definir las rutas del archivo de entrada (con temáticas) y el de salida (procesado final)
  ruta_entrada = os.path.join(ruta_datos, 'comentarios_limpios_tematicas.csv')
  ruta_salida = os.path.join(ruta_datos, 'comentarios_procesados.csv')

  # 2. Verificar que exista el archivo previo del pipeline antes de continuar
  if not os.path.exists(ruta_entrada):
    raise FileNotFoundError(
        f'No se encontró {ruta_entrada}. Ejecuta primero transform.py y'
        ' analisis_temas.py.'
    )

  # 3. Evitar reprocesar innecesariamente si el archivo final ya existe (a menos que forzar=True)
  if os.path.exists(ruta_salida) and not forzar:
    print(
        f'[Sentiment] Ya existe {ruta_salida}. Saltando inferencia (usa'
        ' forzar=True para recalcular).'
    )
    return

  # 4. Cargar los comentarios limpios y convertirlos a una lista pura de cadenas de texto
  df = pd.read_csv(ruta_entrada)
  textos = df['comentario_limpio'].fillna('').astype(str).tolist()

  # 5. Detectar automáticamente si hay tarjeta gráfica (CUDA) disponible; si no, usar procesador (CPU)
  dispositivo = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
  print(
      f'[Sentiment] Cargando modelo {MODELO_SENTIMIENTO} en {dispositivo}...'
  )

  # 6. Descargar/cargar el tokenizador (convierte texto a tokens numéricos) y el modelo de clasificación
  tokenizer = AutoTokenizer.from_pretrained(MODELO_SENTIMIENTO)
  model = AutoModelForSequenceClassification.from_pretrained(MODELO_SENTIMIENTO)
  model.to(
      dispositivo
  )  # Mover los pesos de la red neuronal al dispositivo seleccionado (CPU o GPU)
  model.eval()  # Poner el modelo en modo evaluación (desactiva dropout para inferencia estable)

  # Diccionario que traduce el índice de salida del modelo a su etiqueta legible
  etiquetas_mapa = {0: 'negativo', 1: 'neutro', 2: 'positivo'}
  resultados = (
      []
  )  # Lista donde se acumularán las métricas de sentimiento de cada comentario

  print(
      f'[Sentiment] Procesando {len(textos):,} comentarios en lotes de'
      f' {batch_size}...'
  )

  # 7. Desactivar el cálculo de gradientes para ahorrar memoria RAM y acelerar la predicción
  with torch.no_grad():
    # Recorrer los comentarios en bloques (batches) de 32 en 32 para evitar saturar la memoria
    for i in range(0, len(textos), batch_size):
      lote = textos[i : i + batch_size]

      # Tokenizar el lote: rellena los textos cortos (padding) y recorta los mayores a 256 tokens (truncation)
      inputs = tokenizer(
          lote,
          return_tensors='pt',
          padding=True,
          truncation=True,
          max_length=256,
      ).to(dispositivo)

      # Pasar los tokens por la red neuronal para obtener las puntuaciones crudas (logits)
      outputs = model(**inputs)

      # Aplicar función Softmax para convertir logits en probabilidades que suman 1.0 (100%)
      probs = torch.softmax(outputs.logits, dim=-1).cpu().numpy()

      # 8. Extraer las métricas individuales para cada comentario del lote actual
      for p in probs:
        prob_neg, prob_neu, prob_pos = float(p[0]), float(p[1]), float(p[2])
        idx_max = int(
            np.argmax(p)
        )  # Obtener la clase con la probabilidad más alta

        resultados.append({
            'sentimiento': etiquetas_mapa[
                idx_max
            ],  # Etiqueta dominante ('negativo', 'neutro' o 'positivo')
            'prob_negativo': round(prob_neg, 4),  # Probabilidad de negatividad
            'prob_neutro': round(prob_neu, 4),  # Probabilidad de neutralidad
            'prob_positivo': round(prob_pos, 4),  # Probabilidad de positividad
            # Score continuo entre -1 (muy negativo) y +1 (muy positivo)
            'sentiment_score': round(prob_pos - prob_neg, 4),
            # Magnitud emocional entre 0 (totalmente neutro) y 1 (alta carga emocional, positiva o negativa)
            'sentiment_magnitude': round(prob_pos + prob_neg, 4),
        })

  # 9. Unir horizontalmente las columnas originales con las nuevas métricas de sentimiento y guardar
  df_sent = pd.DataFrame(resultados)
  df_final = pd.concat([df.reset_index(drop=True), df_sent], axis=1)
  df_final.to_csv(ruta_salida, index=False, encoding='utf-8')
  print(f'[Sentiment] Procesamiento completado y guardado en {ruta_salida}')