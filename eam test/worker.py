import sqlite3
import joblib
import json
import pandas as pd
from apscheduler.schedulers.background import BackgroundScheduler
import time

cache_db = "eam_cache.db"

def init_cache():
    conn = sqlite3.connect(cache_db)
    conn.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, value TEXT)")
    conn.close()

def set_cache(key, value):
    conn = sqlite3.connect(cache_db)
    conn.execute("INSERT OR REPLACE INTO cache (key, value) VALUES (?, ?)", (key, json.dumps(value)))
    conn.commit()
    conn.close()

def batch_inference_job():
    try:
        model = joblib.load('eam_hybrid_model.pkl')
    except:
        return

    conn = sqlite3.connect('eam_database.db')
    df = pd.read_sql_query("SELECT equipment_code, temperature, vibration, age FROM equipment_history", conn)
    conn.close()

    if df.empty:
        return

    X = df[['temperature', 'vibration', 'age']]
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]

    init_cache()
    for i, row in df.iterrows():
        payload = {
            "prediction": int(predictions[i]),
            "failure_probability": round(float(probabilities[i]) * 100, 2),
            "temp": row['temperature'],
            "vib": row['vibration'],
            "age": row['age']
        }
        set_cache(f"eam:status:{row['equipment_code']}", payload)
    print("Batch background sync completed.")

if __name__ == "__main__":
    init_cache()
    batch_inference_job()
