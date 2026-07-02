import pandas as pd
import joblib

model = joblib.load("models/model.pkl")
encoders = joblib.load("models/encoders.pkl")
le_target = joblib.load("models/target.pkl")

categorical_cols = ["gender", "cough_type", "runny_nose_type", "pain_type"]

drug_map = {
    "antitussive": ["dextromethorphan"],
    "expectorant": ["guaifenesin", "ambroxol"],
    "antihistamine": ["cetirizine", "loratadine"],
    "decongestant": ["pseudoephedrine"],
    "analgesic": ["paracetamol", "ibuprofen"],
    "antispasmodic": ["mefenamic_acid", "hyoscine"],
    "acid_reducer": ["omeprazole"],
    "supportive_care": ["rest", "hydration"],
    "refer_doctor": []
}
MIN_CONFIDENCE = 0.2

# 🧠 Explanation layer
def explain(case):
    reasons = []

    if case["runny_nose"]:
        if case["runny_nose_type"] == "clear":
            reasons.append("Clear runny nose → likely allergy or viral cause")

    if case["itching"] and case["sneezing"]:
        reasons.append("Sneezing + itching → typical allergy pattern")

    if case["fever"] and case["temperature_c"] >= 38:
        reasons.append("Fever → possible infection")

    if case["cough"] == 0:
        reasons.append("No cough reported")

    return reasons


def predict_case(input_dict, top_n=3):

    required_cols = [
        "age", "gender",
        "cough", "cough_type", "cough_duration_days",
        "runny_nose", "runny_nose_type",
        "sneezing", "itching", "nasal_congestion",
        "fever", "temperature_c",
        "headache", "headache_severity",
        "stomach_pain", "pain_type",
        "menstruation", "pain_related_to_cycle",
        "duration_total_days"
    ]

    defaults = {
        "gender": "M",
        "cough_type": "none",
        "runny_nose_type": "none",
        "pain_type": "none",

        "cough": 0,
        "runny_nose": 0,
        "sneezing": 0,
        "itching": 0,
        "nasal_congestion": 0,
        "fever": 0,
        "headache": 0,
        "stomach_pain": 0,
        "menstruation": 0,
        "pain_related_to_cycle": 0,

        "cough_duration_days": 0,
        "temperature_c": 36.5,
        "headache_severity": 0,
        "duration_total_days": 1
    }

    # Fill missing
    for col in required_cols:
        if col not in input_dict:
            input_dict[col] = defaults.get(col, 0)

    df_input = pd.DataFrame([input_dict])

    # Encode
    for col in categorical_cols:
        if df_input[col][0] not in encoders[col].classes_:
            df_input[col] = "none"
        df_input[col] = encoders[col].transform(df_input[col])

    df_input = df_input[model.feature_names_in_]

    probs = model.predict_proba(df_input)[0]
    class_probs = list(zip(le_target.classes_, probs))
    class_probs.sort(key=lambda x: x[1], reverse=True)

    results = []

    for cls, prob in class_probs:

        # ❌ remove nonsense
        if input_dict["cough"] == 0 and cls == "antitussive":
            continue

        # ❌ remove weak predictions
        if prob < MIN_CONFIDENCE:
            continue

        results.append({
            "treatment": cls.replace("_", " ").title(),
            "confidence": round(float(prob), 3),
            "drugs": drug_map.get(cls, []),
            "explanation": explain(input_dict)
        })

        if len(results) >= top_n:
            break

    return results