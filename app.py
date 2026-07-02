from flask import Flask, render_template, request
import os
import json
import urllib.request
import urllib.error
from src.inference import predict_case
from dotenv import load_dotenv

# Load .env using absolute path relative to app.py
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'), override=True)

app = Flask(__name__)


def safe_int(value, default=0):
    try:
        return int(value)
    except:
        return default


def safe_float(value, default=0.0):
    try:
        return float(value)
    except:
        return default


# 🔍 Check meaningful input
def has_symptom_input(form):
    return any([
        form.get("cough"),
        form.get("runny_nose"),
        form.get("fever"),
        form.get("headache"),
        form.get("stomach_pain")
    ])


# 🧠 TRIAGE ENGINE
def get_triage(data):
    score = 0

    if data["fever"]:
        if data["temperature_c"] >= 39:
            return "high"
        elif data["temperature_c"] >= 38:
            score += 2

    if data["duration_total_days"] >= 7:
        score += 2
    elif data["duration_total_days"] >= 3:
        score += 1

    if data["headache_severity"] >= 7:
        score += 2

    if score >= 4:
        return "high"
    elif score >= 2:
        return "medium"
    return "low"


# 🧬 CAUSE ENGINE
def get_cause(data):
    if data["runny_nose"] and data["itching"] and data["sneezing"]:
        return "Likely Allergy (histamine-driven)"

    if data["fever"] and data["temperature_c"] >= 38:
        return "Possible Infection"

    if data["cough"] and data["cough_type"] == "productive":
        return "Mucus-related airway irritation"

    if data["cough"] and data["cough_type"] == "dry":
        return "Dry cough (irritation/post-viral)"

    return "Mild / Non-specific condition"


# 🚨 RED FLAGS
def get_red_flags(data):
    flags = []

    if data["temperature_c"] >= 39:
        flags.append("High fever (≥39°C)")

    if data["duration_total_days"] >= 7:
        flags.append("Symptoms > 7 days")

    if data["headache_severity"] >= 8:
        flags.append("Severe headache")

    return flags


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    triage = None
    cause = None
    red_flags = []
    submitted = False
    data = None

    if request.method == "POST":
        submitted = True

        if not has_symptom_input(request.form):
            error = "Please select at least one symptom."
            return render_template(
                "index.html",
                result=None,
                error=error,
                submitted=submitted,
                data=None
            )

        data = {
            "age": safe_int(request.form.get("age")),
            "gender": request.form.get("gender", "M"),

            "cough": safe_int(request.form.get("cough")),
            "cough_type": request.form.get("cough_type", "none"),
            "cough_duration_days": safe_int(request.form.get("cough_duration_days")),

            "runny_nose": safe_int(request.form.get("runny_nose")),
            "runny_nose_type": request.form.get("runny_nose_type", "none"),

            "sneezing": safe_int(request.form.get("sneezing")),
            "itching": safe_int(request.form.get("itching")),
            "nasal_congestion": safe_int(request.form.get("nasal_congestion")),

            "fever": safe_int(request.form.get("fever")),
            "temperature_c": safe_float(request.form.get("temperature_c"), 36.5),

            "headache": safe_int(request.form.get("headache")),
            "headache_severity": safe_int(request.form.get("headache_severity")),

            "stomach_pain": safe_int(request.form.get("stomach_pain")),
            "pain_type": request.form.get("pain_type", "none"),

            "menstruation": safe_int(request.form.get("menstruation")),
            "pain_related_to_cycle": safe_int(request.form.get("pain_related_to_cycle")),

            "duration_total_days": safe_int(request.form.get("duration_total_days"), 1)
        }

        # 🧹 Clinical input consistency cleaning
        if not data["cough"]:
            data["cough_type"] = "none"
            data["cough_duration_days"] = 0
        if not data["runny_nose"]:
            data["runny_nose_type"] = "none"
            data["sneezing"] = 0
            data["itching"] = 0
            data["nasal_congestion"] = 0
        if not data["fever"]:
            data["temperature_c"] = 36.5
        if not data["headache"]:
            data["headache_severity"] = 0
        if not data["stomach_pain"]:
            data["pain_type"] = "none"
            data["pain_related_to_cycle"] = 0
        if data["gender"] == "M":
            data["menstruation"] = 0
            data["pain_related_to_cycle"] = 0
        if not data["menstruation"]:
            data["pain_related_to_cycle"] = 0

        result = predict_case(data)
        triage = get_triage(data)
        cause = get_cause(data)
        red_flags = get_red_flags(data)

    return render_template(
        "index.html",
        result=result,
        error=error,
        triage=triage,
        cause=cause,
        red_flags=red_flags,
        submitted=submitted,
        data=data
    )


@app.route("/chat", methods=["POST"])
def chat():
    try:
        payload = request.json or {}
        user_message = payload.get("message", "")
        case = payload.get("case") or {}
        result = payload.get("result") or []
        history = payload.get("history") or []
    except Exception as e:
        return {"error": "Invalid request payload"}, 400

    if not user_message:
        return {"error": "Message is required"}, 400

    api_key = os.environ.get("NVIDIA_API_KEY")

    if not api_key:
        # 🤖 Fallback Mock Demo Mode
        import time
        time.sleep(0.8) # Simulate network response time
        
        msg_lower = user_message.lower()
        
        # Analyze treatments in case
        suggested_treatments = [r.get("treatment", "").lower() for r in result]
        
        if "food" in msg_lower or "eat" in msg_lower or "stomach" in msg_lower:
            mock_response = "📋 **Medication Intake Advice:**\n\n* Most general cold/allergy medications (like antihistamines or cough syrups) can be taken with or without food. However, if you experience stomach upset, taking them with a light meal is recommended.\n* If you have stomach pain and were suggested acid reducers, those are typically most effective when taken 30-60 minutes *before* your first meal."
        elif "side effect" in msg_lower or "drowsy" in msg_lower or "sleepy" in msg_lower:
            mock_response = "⚠️ **Common Side Effects:**\n\n* **Antihistamines:** Standard non-drowsy options (like Cetirizine/Loratadine) have a low risk of drowsiness, but some individuals may still feel slightly sleepy. Avoid driving or operating machinery if affected.\n* **Cough Medication:** Antitussives can sometimes cause mild dizziness or gastrointestinal discomfort.\n* Always consult a pharmacist for a complete safety profile."
        elif "when" in msg_lower or "doctor" in msg_lower or "worse" in msg_lower or "emergency" in msg_lower:
            mock_response = "🚨 **When to See a Physician:**\n\nSeek immediate clinical care if you experience any of the following warning signs:\n1. Difficulty breathing, shortness of breath, or chest pain.\n2. A high fever (above 39°C) that doesn't come down with medication.\n3. Symptoms that continue to worsen or last more than 10-14 days."
        else:
            treatment_list = ", ".join([r.get("treatment", "") for r in result]) or "Supportive Care"
            mock_response = f"👋 **Hello! I am your Clinical Assistant.**\n\n*(Note: I am running in Offline Demo Mode because the `NVIDIA_API_KEY` is not set)*\n\nFor a patient with your symptoms, our ML model recommends **{treatment_list}**. Make sure to drink plenty of fluids, get ample rest, and track your symptoms. \n\nHow else can I assist you with your recovery?"
            
        return {"response": mock_response, "mode": "demo"}

    # 🌐 Live Nvidia API Call
    system_prompt = f"""You are a professional, helpful, and safe Clinical Assistant AI.
The patient is being assessed for medical treatment recommendations based on these symptoms:
- Age: {case.get('age', 'Unknown')}
- Sex: {'Female' if case.get('gender') == 'F' else 'Male' if case.get('gender') == 'M' else 'Unknown'}
- Symptom Duration: {case.get('duration_total_days', 'Unknown')} days
- Fever: {'Yes (' + str(case.get('temperature_c', 36.5)) + '°C)' if case.get('fever') else 'No'}
- Cough: {'Yes (' + case.get('cough_type', 'none') + ' type, ' + str(case.get('cough_duration_days', 0)) + ' days)' if case.get('cough') else 'No'}
- Runny Nose: {'Yes (' + case.get('runny_nose_type', 'none') + ' type)' if case.get('runny_nose') else 'No'}
- Headache: {'Yes (Severity: ' + str(case.get('headache_severity', 0)) + '/10)' if case.get('headache') else 'No'}
- Stomach Pain: {'Yes (' + case.get('pain_type', 'none') + ' type)' if case.get('stomach_pain') else 'No'}

The Machine Learning classification model recommended the following treatments:
{", ".join([r.get('treatment', '') for r in result]) if result else "None"}

Guidelines for your response:
1. Provide helpful explanations about the recommended treatments, their usage, and general health precautions.
2. Always emphasize that this is an AI recommendation and NOT a replacement for professional clinical advice.
3. Keep answers professional, concise, and easy to read (use formatting/bullet points).
4. Do not recommend prescription-only medications or diagnose new conditions.
"""

    messages = [{"role": "system", "content": system_prompt}]
    for msg in history[-6:]:
        messages.append({"role": msg.get("role"), "content": msg.get("content")})
    messages.append({"role": "user", "content": user_message})

    url = "https://integrate.api.nvidia.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    data = {
        "model": "nvidia/llama-3.3-nemotron-super-49b-v1",
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 1024
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            res_data = response.read().decode("utf-8")
            res_json = json.loads(res_data)
            bot_response = res_json["choices"][0]["message"]["content"]
            return {"response": bot_response, "mode": "live"}
    except urllib.error.HTTPError as e:
        error_msg = e.read().decode("utf-8")
        return {"error": f"Nvidia API returned HTTP error: {e.code}", "details": error_msg}, 502
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": f"Failed to connect to Nvidia API: {str(e)}"}, 500


@app.route("/drug-info", methods=["GET"])
def drug_info():
    import urllib.parse
    drug_name = request.args.get("name", "").strip().lower()
    if not drug_name:
        return {"error": "Drug name is required"}, 400

    # Local supportive care instructions
    supportive_care = {
        "rest": {
            "brand_name": "Physical Rest & Recovery",
            "generic_name": "Symptomatic Rest",
            "indications_and_usage": "Recommended for general viral illnesses, influenza, fatigue, and recovery from mild illnesses. Promotes cellular recovery and immune system support.",
            "dosage_and_administration": "Take 8-10 hours of sleep nightly. Take short rests throughout the day as symptoms persist. Avoid strenuous physical or mental activities.",
            "warnings": "If fatigue is associated with sudden chest pain, shortness of breath, or lasts longer than 14 days, consult a physician immediately.",
            "active_ingredient": "Natural immune regeneration",
            "inactive_ingredient": "None"
        },
        "hydration": {
            "brand_name": "Adequate Fluid Intake",
            "generic_name": "Oral Hydration",
            "indications_and_usage": "Indicated for fluid replenishment during fever, runny nose, sweating, and general cold or gastrointestinal symptoms. Helps thin respiratory secretions.",
            "dosage_and_administration": "Drink 2 to 3 liters of fluids daily. Best options include warm water, electrolyte solution, herbal tea, or clear broths. Avoid excessive caffeine and alcohol.",
            "warnings": "Patients with kidney disease, heart failure, or fluid restriction guidelines must consult their doctor before increasing fluid consumption.",
            "active_ingredient": "Water, electrolytes",
            "inactive_ingredient": "None"
        }
    }

    if drug_name in supportive_care:
        return supportive_care[drug_name]

    # Normalize drug query names
    query_name = drug_name.replace("_", " ")
    if query_name == "paracetamol":
        query_name = "acetaminophen"
    elif query_name == "hyoscine":
        query_name = "scopolamine"

    # Query openFDA
    encoded_query = urllib.parse.quote(f'openfda.generic_name:"{query_name}" OR openfda.brand_name:"{query_name}" OR generic_name:"{query_name}" OR brand_name:"{query_name}"')
    url = f"https://api.fda.gov/drug/label.json?search={encoded_query}&limit=1"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MedicineRecommendationsApp/1.0"})
        with urllib.request.urlopen(req, timeout=15) as response:
            res_data = response.read().decode("utf-8")
            res_json = json.loads(res_data)
            
            if "results" in res_json and len(res_json["results"]) > 0:
                result = res_json["results"][0]
                openfda = result.get("openfda", {})
                
                # Fetch fields safely, falling back to sensible defaults
                brand_name = openfda.get("brand_name", [query_name.title()])[0]
                generic_name = openfda.get("generic_name", [query_name.upper()])[0]
                
                # Retrieve drug fields
                indications = result.get("indications_and_usage", ["No usage guidelines available in official FDA label."])[0]
                dosage = result.get("dosage_and_administration", ["No dosage instructions available in official FDA label."])[0]
                warnings = result.get("warnings", ["No warnings available in official FDA label."])[0]
                active = result.get("active_ingredient", ["See packaging details."])[0]
                inactive = result.get("inactive_ingredient", ["See packaging details."])[0]
                
                return {
                    "brand_name": brand_name,
                    "generic_name": generic_name,
                    "indications_and_usage": indications,
                    "dosage_and_administration": dosage,
                    "warnings": warnings,
                    "active_ingredient": active,
                    "inactive_ingredient": inactive
                }
            else:
                return {"error": f"No drug label found for '{query_name}' in openFDA database."}, 404

    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"error": f"Drug '{query_name}' not found in openFDA database."}, 404
        return {"error": f"openFDA API error: {e.code}"}, 502
    except Exception as e:
        return {"error": f"Failed to connect to openFDA API: {str(e)}"}, 500


if __name__ == "__main__":
    app.run(debug=True)