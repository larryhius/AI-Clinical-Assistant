import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

DATA_PATH = "../data/medical_dataset.csv"
MODEL_DIR = "../models"

os.makedirs(MODEL_DIR, exist_ok=True)

df = pd.read_csv(DATA_PATH)
df_model = df.copy()

categorical_cols = ["gender", "cough_type", "runny_nose_type", "pain_type"]

encoders = {}
for col in categorical_cols:
    le = LabelEncoder()
    df_model[col] = le.fit_transform(df_model[col])
    encoders[col] = le

le_target = LabelEncoder()
df_model["treatment_class"] = le_target.fit_transform(df_model["treatment_class"])

X = df_model.drop(columns=["treatment_class"])
y = df_model["treatment_class"]

model = RandomForestClassifier(n_estimators=120)
model.fit(X, y)

joblib.dump(model, f"{MODEL_DIR}/model.pkl")
joblib.dump(encoders, f"{MODEL_DIR}/encoders.pkl")
joblib.dump(le_target, f"{MODEL_DIR}/target.pkl")

print("Model trained and saved.")