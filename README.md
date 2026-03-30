#  Sistema de análisis algorítmico de series financieras

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-2.x-017CEE.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-black.svg)
![Arquitectura](https://img.shields.io/badge/Architecture-Pipes_%26_Filters-orange.svg)

Este proyecto implementa un pipeline de datos (ETL) orquestado con Apache Airflow y un motor de análisis algorítmico desarrollado desde cero. Procesa un histórico de 5 años de un portafolio de 20 activos financieros (acciones y ETFs globales) con el propósito de evaluar empíricamente la complejidad computacional de diversos algoritmos clásicos de ordenamiento y estructuras de datos.

> **Nota :** cumpliendo con los requerimientos del curso de Análisis de Algoritmos, **no se utilizan librerías de alto nivel** (como `pandas` o `yfinance`) para la extracción de datos ni para la ejecución de algoritmos. Todo el procesamiento, interpolación de series de tiempo y ordenamiento se ha implementado de forma manual basándose en la algoritmia clásica.

---



## Arquitectura del sistema

El sistema utiliza una **Arquitectura en Capas** combinada con el patrón **Pipes and Filters** para el ETL, todo orquestado mediante **Apache Airflow** en contenedores Docker.

1. **Orquestación (Airflow):** Programa y monitorea las tareas del ETL.
2. **Extractor Filter:** Peticiones HTTP directas (API JSON v8), parsing manual y generación de archivos CSV.
3. **Transformer Filter:** Alineación temporal (Calendario Maestro) e interpolación algorítmica (*Forward Fill* manual) para corregir desalineaciones por días festivos en distintos mercados.
4. **Domain Engine (Algoritmos):** Implementación pura en Python de 12 métodos de ordenamiento y uso de un **Min-Heap ($k=15$)** para extraer los picos de volumen con complejidad $O(n \log k)$.
5. **Capa de Presentación:** Dashboard web dinámico servido por **Flask** y renderizado con **Chart.js**.

---

## 📂 Estructura del Repositorio

```text
financial_analysis_system/
│
├── dags/                       # Directorio mapeado a Apache Airflow
│   ├── Dag_etl_finance.py      # Definición del DAG y tareas ETL
│   ├── algorithms/             # 🧠 Motor de algoritmos puro
│   │   └── algorithms.py       # (Sorts, Min-Heap, Benchmarker)
│   └── data/                   # Almacenamiento local (Volumen Docker)
│       ├── raw/                # Archivos JSON parseados manualmente a CSV
│       ├── processed/          # Series interpoladas y alineadas (.parquet/.csv)
│       └── master_dataset/     # Dataset final consolidado
│
├── webapp/                     # Capa de presentación Visual
│   ├── app.py                  # Servidor backend Flask
│   ├── templates/              # Vistas HTML (Dashboard)
│   └── static/                 # Archivos CSS y scripts JS (Chart.js)
│
├── docker-compose.yml          # Infraestructura de Apache Airflow
├── requirements.txt            # Dependencias estrictas (requests, flask)
└── README.md
