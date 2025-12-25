from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import pandas as pd
from pymongo import MongoClient
import os
import shutil  # Add this import
from airflow.operators.bash import BashOperator # Add this import
# --- SETTINGS ---
MONGO_URI = "mongodb://mongodb:27017/"
DB_NAME = "ecotwin"
TELEMETRY_LIMIT = 100000
BILLS_LIMIT = 100
HDFS_PATH = "/opt/airflow/archive" # Mapped to Hadoop DataNode

def archive_telemetry():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db["telemetry"]
    
    count = collection.count_documents({})
    print(f"📊 Current Telemetry Count: {count}")

    if count > TELEMETRY_LIMIT:
        excess = count - TELEMETRY_LIMIT
        print(f"⚠️ Limit exceeded. Archiving {excess} records to Hadoop...")
        
        # 1. Fetch oldest records
        cursor = collection.find().sort("timestamp_gen", 1).limit(excess)
        df = pd.DataFrame(list(cursor))
        
        if not df.empty:
            # 2. Cleanup for Parquet
            df = df.drop(columns=['_id']) # Mongo IDs not compatible with Parquet
            
            # 3. Save to shared Hadoop volume
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = f"{HDFS_PATH}/telemetry/archived_{ts}.parquet"
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            df.to_parquet(file_path, index=False)
            
            # 4. Delete from MongoDB
            # Re-fetch IDs to ensure safe deletion
            cursor = collection.find().sort("timestamp_gen", 1).limit(excess)
            ids = [doc['_id'] for doc in cursor]
            collection.delete_many({"_id": {"$in": ids}})
            print(f"✅ Archived to HDFS and purged from Mongo.")
    client.close()
def archive_bills():
    """Moves old billing reports from local datalake to HDFS Archive"""
    report_dir = "/opt/airflow/datalake/reports"
    if not os.path.exists(report_dir):
        return

    files = sorted([f for f in os.listdir(report_dir) if f.endswith('.json')])
    
    if len(files) > BILLS_LIMIT:
        to_archive = files[:len(files) - BILLS_LIMIT]
        print(f"📜 Archiving {len(to_archive)} old bills to Hadoop...")
        
        target_dir = f"{HDFS_PATH}/bills"
        os.makedirs(target_dir, exist_ok=True)
        
        for f in to_archive:
            src = f"{report_dir}/{f}"
            dst = f"{target_dir}/{f}"
            # --- CHANGE THIS LINE ---
            shutil.move(src, dst) 
            # -------------------------
        
        print(f"✅ Bills moved to Cold Storage successfully.")
# --- DAG DEFINITION ---
default_args = {
    'owner': 'ecotwin',
    'start_date': datetime(2023, 1, 1),
}
with DAG('ecotwin_storage_policy',
         default_args=default_args,
         schedule_interval='*/15 * * * *',
         catchup=False) as dag:

    t1 = PythonOperator(
        task_id='archive_telemetry_task',
        python_callable=archive_telemetry
    )

    t2 = PythonOperator(
        task_id='archive_bills_task',
        python_callable=archive_bills
    )

    # --- NEW AUTOMATION TASK ---
    t3 = BashOperator(
        task_id='sync_to_hdfs_web_ui',
        bash_command="""
            # 1. Ensure folders exist in HDFS Namespace
            docker exec datanode hdfs dfs -mkdir -p /telemetry
            docker exec datanode hdfs dfs -mkdir -p /bills
            
            # 2. Move files from Linux landing zone to HDFS Namespace
            # -f overwrites if files exist, -p preserves properties
            if [ -d "/opt/airflow/archive/telemetry" ]; then
                docker exec datanode hdfs dfs -put -f /archive_storage/telemetry/* /telemetry/
            fi
            
            if [ -d "/opt/airflow/archive/bills" ]; then
                docker exec datanode hdfs dfs -put -f /archive_storage/bills/* /bills/
            fi
        """
    )

    # Update the sequence
    t1 >> t2 >> t3