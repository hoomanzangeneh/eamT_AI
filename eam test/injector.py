# 0_init_db.py
import sqlite3
import pandas as pd
import numpy as np

conn = sqlite3.connect('eam_database.db')

np.random.seed(42)
n_records = 1000

equipment_codes = [f"EQ-{i:03d}" for i in range(1, 51)]
master_codes = np.random.choice(equipment_codes, n_records)

temperature = np.random.normal(70, 15, n_records)
vibration = np.random.normal(5, 2, n_records)
age = np.random.randint(1, 60, n_records)

failure = ((temperature > 85) & (vibration > 7) | (age > 50)).astype(int)

df = pd.DataFrame({
    'equipment_code': master_codes,
    'temperature': temperature,
    'vibration': vibration,
    'age': age,
    'failure': failure
})

df.to_sql('equipment_history', conn, if_exists='replace', index=False)
conn.close()
print("Database initialized and table created successfully.")