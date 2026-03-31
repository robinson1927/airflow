#  Proyecto de Análisis de Algoritmos: sistema de análisis algorítmico de series financieras

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-2.x-017CEE.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-black.svg)
![Arquitectura](https://img.shields.io/badge/Architecture-Pipes_%26_Filters-orange.svg)


Este repositorio contiene un proyecto diseñado para ejecutar un pipeline de datos ETL (Extracción, Transformación y Carga) centrado en datos financieros.

## 📘 Documentación del proyecto

La documentación completa del sistema ETL y análisis de algoritmos está disponible en:

👉 https://estiven322m.github.io/documentacion_ETL-Algoritmos/

Incluye:
- Arquitectura del sistema
- Análisis de algoritmos
- Complejidad computacional
- Explicación del pipeline ETL

# Estructura

La estructura del repositorio está organizada de la siguiente manera:

```text
airflow/
├── .env                              # Variables de entorno para la configuración local
├── .gitignore                        # Archivos y carpetas ignorados por Git
├── docker-compose.yml                # Configuración de contenedores Docker para levantar Airflow
├── README.md                         # Documentación del proyecto
├── requirements.txt                  # Dependencias de Python del proyecto
├── dags/                             # Carpeta principal de flujos de trabajo de Airflow
│   ├── Dag_etl_finance.py            # El DAG principal que orquesta el proceso ETL
│   ├── __pycache__/                  # Archivos compilados de Python
│   ├── algorithms/                   # Lógica personalizada y algoritmos
│   │   ├── algorithms.py             # Funciones de procesamiento de datos
│   │   └── __pycache__/
│   └── data/                         # Almacenamiento local de datos del pipeline
│       ├── raw/                      
│       │   └── raw_data.json         # Datos crudos extraídos (fase de Extracción)
│       └── processed/                
│           └── processed_data.parquet# Datos limpios y procesados (fase de Transformación)
└── logs/                             # Registros de ejecución y auditoría de Airflow
    ├── dag_id=Dag_etl_finance/       # Logs específicos de las ejecuciones del DAG financiero
    │   ├── run_id=manual__.../       # Logs de ejecuciones manuales
    │   │   ├── task_id=Extraction/   # Logs de la tarea de extracción
    │   │   ├── task_id=Transformation/ # Logs de la tarea de transformación
    │   │   └── task_id=Load/         # Logs de la tarea de carga
    │   └── run_id=scheduled__.../    # Logs de ejecuciones programadas
    ├── dag_processor_manager/        # Logs del administrador de procesos de DAGs
    │   └── dag_processor_manager.log
    └── scheduler/                    # Logs del planificador de Airflow organizados por fecha
```
