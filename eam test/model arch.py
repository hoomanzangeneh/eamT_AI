import sqlite3
import pandas as pd
import joblib
from sklearn.neural_network import MLPClassifier

conn = sqlite3.connect('eam_database.db')
df = pd.read_sql_query("SELECT temperature, vibration, age, failure FROM equipment_history", conn)

X = df[['temperature', 'vibration', 'age']]
y = df['failure']

model = MLPClassifier(hidden_layer_sizes=(64, 32), activation='relu', max_iter=500, random_state=42)
model.fit(X, y)

joblib.dump(model, 'eam_hybrid_model.pkl')
conn.close()
print("Model compiled and saved successfully.")
