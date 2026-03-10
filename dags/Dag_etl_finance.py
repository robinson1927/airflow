# --- Librerias ----------#

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime

# --- Variables ----- #

DAG_NAME = "Dag_etl_finance"

# ----------------------
# ---- Logica del Dag o Tereas ------ #

def Extraction(**kwargs):

 pass


def Transformation(**kwargs):

 pass



def Load(**kwargs):

 pass



# ----------------------------#

# ----- Configuracion del DAG -------- #


with DAG(
    DAG_NAME,
    start_date=datetime(2024, 1, 1),
    schedule_interval="@daily",
    catchup=False
) as dag:


    Extraction = PythonOperator(
        task_id='Extraction',
        python_callable=Extraction,
        dag=dag
    )

    
    Transformation = PythonOperator(
        task_id='Transformation',
        python_callable=Transformation,
        dag=dag
    )

    
    Load = PythonOperator(
        task_id='Load',
        python_callable=Load,
        dag=dag
    )
    
    
    # ---- Orden de ejecucion -----------#

    Extraction  >> Transformation >> Load
    
