import random
import pandas as pd
import os

def generate_case():
    case = {}

    case["age"] = random.randint(18, 60)
    case["gender"] = random.choice(["M", "F"])

    case["cough"] = random.choice([0, 1])
    case["cough_type"] = random.choice(["none", "dry", "productive"]) if case["cough"] else "none"
    case["cough_duration_days"] = random.randint(1, 10) if case["cough"] else 0

    case["runny_nose"] = random.choice([0, 1])
    case["runny_nose_type"] = random.choice(["none", "clear", "thick"]) if case["runny_nose"] else "none"
    case["sneezing"] = random.choice([0, 1])
    case["itching"] = random.choice([0, 1])
    case["nasal_congestion"] = random.choice([0, 1])

    case["fever"] = random.choice([0, 1])
    case["temperature_c"] = round(random.uniform(36.5, 39.5), 1) if case["fever"] else 36.5

    case["headache"] = random.choice([0, 1])
    case["headache_severity"] = random.randint(1, 10) if case["headache"] else 0

    case["stomach_pain"] = random.choice([0, 1])
    case["pain_type"] = random.choice(["none", "burning", "cramp", "sharp"]) if case["stomach_pain"] else "none"

    case["menstruation"] = random.choice([0, 1]) if case["gender"] == "F" else 0
    case["pain_related_to_cycle"] = random.choice([0, 1]) if case["menstruation"] else 0

    case["duration_total_days"] = random.randint(1, 14)

    return case


def guideline_label(case):

    if case["temperature_c"] > 39 or case["duration_total_days"] > 14:
        return "refer_doctor"

    if case["cough"]:
        if case["cough_type"] == "dry":
            return "antitussive"
        elif case["cough_type"] == "productive":
            return "expectorant"

    if case["runny_nose"]:
        if case["itching"] and case["sneezing"]:
            return "antihistamine"
        elif case["nasal_congestion"]:
            return "decongestant"

    if case["headache"]:
        return "analgesic"

    if case["stomach_pain"]:
        if case["pain_related_to_cycle"]:
            return "antispasmodic"
        elif case["pain_type"] == "burning":
            return "acid_reducer"
        elif case["pain_type"] == "cramp":
            return "antispasmodic"

    return "supportive_care"


def generate_dataset(n=3000):
    data = []
    for _ in range(n):
        case = generate_case()
        case["treatment_class"] = guideline_label(case)
        data.append(case)

    return pd.DataFrame(data)


if __name__ == "__main__":
    os.makedirs("../data", exist_ok=True)
    df = generate_dataset(3000)
    df.to_csv("../data/medical_dataset.csv", index=False)
    print("Dataset saved.")