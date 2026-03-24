# --- Librerias ----------#

from airflow.providers.postgres.hooks.postgres import PostgresHook
from logging import config
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, time
import requests
import psycopg2
import json
import os
import pandas as pd
import time
from algorithms import algorithms as alg
import io
# --- Variables ----- #

DAG_NAME = "Dag_etl_finance"

#---conexion a la base de datos---#
#CONN = CON_PG4

# ----------------------
# ---- Logica del Dag o Tereas ------ #

#-------------------------------------------------------------------------------------------------------#
# ------------------------------- Extraccion de datos --------------------------------------------------#

def Extraction(**kwargs):

    session=None
    tickers = [      "EC",        # Ecopetrol (ADR - Acciones colombianas en NY)
                    "CIB",       # Bancolombia (ADR)
                    "AVAL",      # Grupo Aval (ADR)
                    "VOO",       # Vanguard S&P 500 ETF (Mercado Global)
                  #  "CSPX.MI",   # iShares Core S&P 500 UCITS ETF (Mercado Europeo)
                    "QQQ",       # Invesco QQQ Trust (Nasdaq)
                    "AAPL",      # Apple
                    "MSFT",      # Microsoft
                    "GOOGL",     # Alphabet (Google)
                    "AMZN",      # Amazon
                    "NVDA",      # NVIDIA
                    "META",      # Meta Platforms
                    "TSLA",      # Tesla
                    "JPM",       # JPMorgan Chase
                    "V",         # Visa
                    "WMT",       # Walmart
                    "JNJ",       # Johnson & Johnson
                    "PG",        # Procter & Gamble
                    "XOM",       # Exxon Mobil
                    "UNH"        # UnitedHealth Group
    ]

    PERIOD1 = 1609459200   # timestamp (ej: 1 enero 2021)
    PERIOD2 = 1767225600   # timestamp (ej: 1 enero 2026)

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    session = session or requests.Session()

    base_path = os.path.dirname(__file__)
    data_path = os.path.join(base_path, "data","raw")

    os.makedirs(data_path, exist_ok=True)

    all_data = []
    for ticker in tickers:

        url = f"https://query2.finance.yahoo.com/v8/finance/chart/{ticker}?period1={PERIOD1}&period2={PERIOD2}&interval=1d"

        try:
            response = session.get(url, headers=headers, timeout=15)

            if response.status_code == 200:
                print(f"    [+] Datos obtenidos exitosamente para {ticker}")

                data = response.json()
                all_data.append(data)

            elif response.status_code == 429:
                print(f"    [-] Límite de solicitudes alcanzado (HTTP 429) para {ticker}")
                return None

            else:
                print(f"    [-] Error HTTP {response.status_code} para {ticker}")
                return None
            
    
        except requests.exceptions.RequestException as e:
            print(f"    [-] Error al realizar request para {ticker}: {str(e)}")
            raise
    
    filename = "raw_data.json"
    file_path = os.path.join(data_path, filename)

    with open(file_path, "w") as f:
        json.dump(all_data, f)
    

## ------------------------------------------------------------------------------------------------------------#
## ------------------------------- Transformacion de datos ----------------------------------------------------#

def Transformation(**kwargs):

    base_path = os.path.dirname(__file__)
    file_path = os.path.join(base_path, "data", "raw", "raw_data.json")

    if not file_path:
        print("[-] No se encontró archivo")

    with open(file_path, "r") as f:
        all_data = json.load(f)

    try:

        df_list = []

        for data in all_data:

            if not data.get('chart') or not data['chart'].get('result'):
                continue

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

            df_temp = pd.DataFrame({
                "timestamp": timestamps,
                "high": high,
                "close": close,
                "volume": volume,
                "low": low,
                "open": open_
            })

            df_temp["currency"] = currency
            df_temp["symbol"] = symbol
            df_temp["longName"] = longName
            df_temp["dataGranularity"] = dataGranularity

            df_temp["date"] = pd.to_datetime(df_temp["timestamp"], unit='s')

            df_list.append(df_temp)
        
        df = pd.concat(df_list, ignore_index=True)

        processed_path = os.path.join(base_path, "data", "processed")
        os.makedirs(processed_path, exist_ok=True)

        parquet_path = os.path.join(processed_path, "processed_data.parquet")
        df.to_parquet(parquet_path , index=False)

        ##----------------------  Medicion de tiempos ----------------------------#

        data_list = df.to_dict(orient="records")

        size = len(data_list)

        data_time_alg = []
        for item in alg.list_alg():

            funcion = getattr(alg, item)
            
            data_sorted , type_alg, execution_time = funcion(data_list.copy())

            data = {
                "type_alg": type_alg,
                "size": size,
                "time": execution_time
            }
            data_time_alg.append(data)
            

        df = pd.DataFrame(data_sorted)

        hook = PostgresHook(postgres_conn_id="CON_PG4")
        conn = hook.get_conn()
        cursor = conn.cursor()

        cursor.execute("TRUNCATE TABLE execution_time;")

        insert_query = """
            INSERT INTO execution_time (
                type_alg, size, time
            )
            VALUES (%s, %s, %s)
        """

        for data in data_time_alg:
            cursor.execute(insert_query, (
                data["type_alg"],
                data["size"],
                data["time"]
        ))

        conn.commit()
        cursor.close()
        conn.close()

    except Exception as e:
        print(f"[-] Error en transformación: {e}")
        raise

##----------------------------------------------------------------------------------------#
##---------------------------------  Carga a DB   ----------------------------------------#

def Load(**kwargs):

    base_path = os.path.dirname(__file__)
    file_path = os.path.join(base_path, "data", "processed", "processed_data.parquet")

    if not os.path.exists(file_path):
        print("[-] No existe el archivo parquet")

    df = pd.read_parquet(file_path)

    try:
        # conn = psycopg2.connect(
        #     dbname="finance",
        #     user="postgres",
        #     password="12345",
        #     host="host.docker.internal",
        #     port="5432"
        # )

        hook = PostgresHook(postgres_conn_id="CON_PG4")
        conn = hook.get_conn()
        cursor = conn.cursor()

        cursor = conn.cursor()

        cursor.execute("TRUNCATE TABLE yahoo_processed_data;")

        buffer = io.StringIO()

        df_copy = df[[
            "date", "timestamp", "symbol", "longName", "currency", "dataGranularity",
            "open", "high", "low", "close", "volume"
        ]].copy()

        df_copy.to_csv(buffer, index=False, header=False,sep=',', quoting=1) 
        buffer.seek(0)

        cursor.copy_expert(
            """
            COPY yahoo_processed_data (
                date, timestamp, symbol, longname, currency, datagranularity,
                open, high, low, close, volume
            )
            FROM STDIN WITH (FORMAT CSV, QUOTE '"')
            """,
            buffer
        )

        conn.commit()
        cursor.close()
        conn.close()

        print("[+] Datos cargados en PostgreSQL correctamente")

    except Exception as e:
        print(f"[-] Error al cargar datos: {e}")
        cursor.close()
        conn.close()
        raise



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
    
