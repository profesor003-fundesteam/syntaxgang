# 🛡️ Proyecto Sentinel AI: Percepción Pública y Ética sobre Clonación de Voz y Deepfakes

**Sentinel AI** es un proyecto de Ciencia de Datos y Procesamiento de Lenguaje Natural (NLP) diseñado para analizar las reacciones, emociones y percepciones de riesgo de los usuarios frente a la **clonación de voz y los *deepfakes*** en plataformas digitales, contrastando los hallazgos con los principios de la *Recomendación sobre la Ética de la Inteligencia Artificial* de la **UNESCO**.

---

## 🎯 Propósito e Investigación

La democratización de modelos generativos de síntesis audiovisual ha facilitado modalidades de suplantación de identidad, fraude financiero y desinformación. A partir de un corpus bilingüe (español e inglés) de **4,427 comentarios públicos** extraídos de YouTube, el sistema explora de forma secuencial:

1. **Impacto del formato comunicativo:** Cómo varían la polaridad y la intensidad emocional según el enfoque del video (informativo/preventivo, noticia de caso real o demostración).
2. **Escepticismo, confianza y autenticidad:** Patrones de duda frente a lo sintético y adopción de medidas de verificación preventiva.
3. **Anatomía de los riesgos percibidos:** Categorización de amenazas (suplantación y fraude, clonación de voz/video, ética e impacto social, prevención y escepticismo) y su coocurrencia dentro del discurso.
4. **Polarización e intensidad del debate:** Identificación de contenidos donde coexisten posturas emocionales opuestas con alta intensidad.

---

## 🌍 Alineación con la UNESCO

Los resultados se interpretan bajo cuatro pilares de la *Recomendación sobre la Ética de la Inteligencia Artificial* (UNESCO):
* **Sensibilización y Alfabetización Digital:** Relación entre el enfoque educativo de los contenidos y la capacidad ciudadana de prevención.
* **Transparencia y Explicabilidad:** Erosión de la confianza epistémica ante contenidos sintéticos indistinguibles de los reales.
* **Seguridad, Protección y Privacidad:** Vulnerabilidad patrimonial y uso no consentido de rasgos biométricos.
* **Gobernanza Democrática y Cohesión Social:** Foco en los debates más polarizados donde urge regulación y rendición de cuentas.

---

## 🏗️ Arquitectura del Proyecto

```text
syntaxgang/
├── app.py                  # Interfaz web narrativa e interactiva (Streamlit + Plotly)
├── main.py                 # Orquestador principal del pipeline ETL y análisis NLP
├── requirements.txt        # Dependencias del proyecto
├── .env.example            # Plantilla de configuración para variables de entorno
├── datos/                  # Corpus procesado y tablas estadísticas exportadas (.csv)
└── src/
    ├── extract_youtube.py      # Extracción de metadatos y comentarios vía YouTube Data API v3
    ├── transform.py            # Limpieza, normalización y deduplicación del texto
    ├── analisis_temas.py       # Clasificación temática bilingüe
    ├── sentiment.py            # Análisis de polaridad e intensidad con XLM-RoBERTa
    ├── pregunta3_riesgos.py    # Análisis de riesgos percibidos y matriz de coocurrencia
    └── analisis_preguntas.py   # Métricas por formato, escepticismo e índice de polarización