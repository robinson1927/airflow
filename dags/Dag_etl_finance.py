# --- Librerias ----------#

from logging import config
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import requests
import psycopg2
import json
import os
import pandas as pd

# --- Variables ----- #

DAG_NAME = "Dag_etl_finance"

# ----------------------
# ---- Logica del Dag o Tereas ------ #

#-------------------------------------------------------------------------------------------------------#
# ------------------------------- Extraccion de datos --------------------------------------------------#

def Extraction(**kwargs):
    ti = kwargs['ti']
    session=None
    ticker = "AAPL"
    PERIOD1 = 1672531200   # timestamp (ej: 1 enero 2023)
    PERIOD2 = 1704067200   # timestamp (ej: 1 enero 2024)

    url = f"https://query2.finance.yahoo.com/v8/finance/chart/{ticker}?period1={PERIOD1}&period2={PERIOD2}&interval=1d"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    session = session or requests.Session()

    try:
        response = session.get(url, headers=headers, timeout=15)

        if response.status_code == 200:
            print(f"    [+] Datos obtenidos exitosamente para {ticker}")
            print(response)

            base_path = os.path.dirname(__file__)
            data_path = os.path.join(base_path, "data","raw")

            os.makedirs(data_path, exist_ok=True)

            filename = "raw_data.json"
            file_path = os.path.join(data_path, filename)

            with open(file_path, "w") as f:
                data = response.json()
                json.dump(data, f)

            print(f"[+] Datos guardados en: {file_path}")

        elif response.status_code == 429:
            print(f"    [-] Límite de solicitudes alcanzado (HTTP 429) para {ticker}")
            return None

        else:
            print(f"    [-] Error HTTP {response.status_code} para {ticker}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"    [-] Error al realizar request para {ticker}: {str(e)}")
        return None
    

## ------------------------------------------------------------------------------------------------------------#
## ------------------------------- Transformacion de datos ----------------------------------------------------#

def Transformation(**kwargs):

    base_path = os.path.dirname(__file__)
    file_path = os.path.join(base_path, "data", "raw", "raw_data.json")

    if not file_path:
        print("[-] No se encontró archivo")

    with open(file_path, "r") as f:
        data = json.load(f)

    try:
        result = data['chart']['result'][0]

        meta = result['meta']

        currency = meta.get('currency')
        symbol = meta.get('symbol')
        longName = meta.get('longName')
        dataGranularity = meta.get('dataGranularity')

        timestamps = result.get('timestamp', [])

        quote = result['indicators']['quote'][0]

        high = quote.get('high', [])
        close = quote.get('close', [])
        volume = quote.get('volume', [])
        low = quote.get('low', [])
        open_ = quote.get('open', [])

        df = pd.DataFrame({
            "timestamp": timestamps,
            "high": high,
            "close": close,
            "volume": volume,
            "low": low,
            "open": open_
        })

        df["currency"] = currency
        df["symbol"] = symbol
        df["longName"] = longName
        df["dataGranularity"] = dataGranularity

        df["date"] = pd.to_datetime(df["timestamp"], unit='s')

        processed_path = os.path.join(base_path, "data", "processed")
        os.makedirs(processed_path, exist_ok=True)

        parquet_path = os.path.join(processed_path, "processed_data.parquet")

        df.to_parquet(parquet_path , index=False)

    except Exception as e:
        print(f"[-] Error en transformación: {e}")


##----------------------------------------------------------------------------------------#
##---------------------------------  Carga a DB   ----------------------------------------#

def Load(**kwargs):

    base_path = os.path.dirname(__file__)
    file_path = os.path.join(base_path, "data", "processed", "processed_data.parquet")

    if not os.path.exists(file_path):
        print("[-] No existe el archivo parquet")

    df = pd.read_parquet(file_path)

    print("[+] DataFrame cargado:", df.shape)

    try:
        conn = psycopg2.connect(
            dbname="finance",
            user="postgres",
            password="12345",
            host="host.docker.internal",
            port="5432"
        )

        cursor = conn.cursor()

        cursor.execute("TRUNCATE TABLE yahoo_processed_data;")

        insert_query = """
            INSERT INTO yahoo_processed_data (
                date, timestamp, symbol, longname, currency, datagranularity,
                open, high, low, close, volume
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for _, row in df.iterrows():
            cursor.execute(insert_query, (
                row['date'],
                row['timestamp'],
                row['symbol'],
                row['longName'],
                row['currency'],
                row['dataGranularity'],
                row['open'],
                row['high'],
                row['low'],
                row['close'],
                row['volume']
            ))

        conn.commit()
        cursor.close()
        conn.close()

        print("[+] Datos cargados en PostgreSQL correctamente")

    except Exception as e:
        print(f"[-] Error al cargar datos: {e}")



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
    
