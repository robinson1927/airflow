#  Proyecto de Análisis de Algoritmos: sistema de análisis algorítmico de series financieras

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-2.x-017CEE.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-black.svg)
![Arquitectura](https://img.shields.io/badge/Architecture-Pipes_%26_Filters-orange.svg)


Este repositorio contiene un proyecto diseñado para ejecutar un pipeline de datos ETL (Extracción, Transformación y Carga) centrado en datos financieros.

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
# 1. Análisis 

## 1.1 Configuración y despliegue 

**Docker:** el proyecto está preparado para ser ejecutado en contenedores a través de docker-compose.yml. Este es el estándar moderno para levantar los distintos servicios de Apache Airflow (como el webserver, el scheduler y la base de datos).

**Dependencias:** las librerías de Python necesarias se manejan a través del archivo requirements.txt.

**Variables de entorno:** los secretos o configuraciones locales del entorno se gestionan de forma segura en el archivo .env.

## 1.2 Lógica del negocio y orquestación (dags/)

**Orquestador  (Dag_etl_finance.py):** es el archivo central (DAG) que define y coordina el orden de ejecución de las tareas. Está dividido claramente en tres fases principales: Extraction, Transformation y Load.

**Algoritmos  (algorithms/algorithms.py):** una excelente práctica implementada en este proyecto es la externalización de la lógica de negocio. Las funciones de procesamiento de datos se mantienen en este módulo y se importan al DAG, manteniéndolo limpio y fácil de leer.

**Gestión de datos (data/):** El flujo extrae información y la guarda temporalmente en formato (JSON) en data/raw/. Tras el procesamiento, almacena el resultado final y optimizado en formato columnar (Parquet) en data/processed/.

## 1.3 Monitoreo (logs/)

El directorio de logs contiene un historial detallado de las ejecuciones del flujo Dag_etl_finance.

El sistema registra tanto las pruebas manuales (run_id=manual__...) como las ejecuciones automáticas programadas (run_id=scheduled__...).

Cada fase individual del ETL (Extracción, Transformación, Carga) genera su propio archivo de registro, lo que facilita la identificación de errores, la depuración y el monitoreo continuo del pipeline.

# 2. Análisis algorítmico

## 2.1 Tim Sort
TimSort es un algoritmo híbrido que divide el arreglo en bloques pequeños ("Runs", usualmente de tamaño 32), los ordena localmente con **Insertion Sort**, y luego los fusiona iterativamente de abajo hacia arriba utilizando **Merge Sort**
