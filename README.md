# AI Clinical Assistant & Treatment Recommender

An interactive, Flask-based web application that combines Machine Learning (ML) classification, structured clinical logic, API-driven drug labels, and generative AI chat to assist with symptom triage and supportive care recommendations.

## 🚀 Key Features

*   **Machine Learning Treatment Classifier:** Uses a `RandomForestClassifier` trained on clinical rules and symptom combinations to predict the most suitable treatment category (e.g., analgesic, antihistamine, expectorant) with confidence scoring.
*   **Structured Clinical Decision Logic:**
    *   **Triage Engine:** Categorizes cases into High, Medium, or Low urgency based on key symptoms, temperature, and duration.
    *   **Cause Engine:** Infers likely diagnostic contexts (e.g., histamine-driven allergy, airway irritation, infection).
    *   **Red Flags Detector:** Highlights warning signs requiring professional medical evaluation (e.g., high fever, prolonged symptoms, severe headache).
*   **Dynamic openFDA Integration:** Clicking on suggested medications queries the **US Food and Drug Administration (FDA)** API live to retrieve official labels, brand names, generic names, usage guidelines, dosages, warnings, and active/inactive ingredients. Includes local supportive care guidelines for `rest` and `hydration`.
*   **NVIDIA Llama-3.3 Clinical Chatbot:** Powered by `nvidia/llama-3.3-nemotron-super-49b-v1` via NVIDIA's API. The chatbot is context-aware—injecting the patient's age, gender, exact symptoms, and ML-recommended treatments into the prompt to provide tailored guidance. It automatically runs in a local **Mock Demo Mode** if no API key is provided.
*   **Premium Web UI:** A modern, fully responsive dashboard built with a clean, grid-based aesthetic for intuitive patient data entry, visualization of medical insights, and chat interaction.

---

## 📂 Project Structure

```text
MedicineRecommendations/
├── app.py                     # Main Flask web application (Routing, APIs, Chat, Triage)
├── requirements.txt           # Python package dependencies
├── .env                       # Environment configuration (API Keys)
├── data/
│   └── medical_dataset.csv    # Synthetically generated clinical training data (3,000 cases)
├── models/
│   ├── model.pkl              # Trained Random Forest model binary
│   ├── encoders.pkl           # Label encoders for categorical symptom features
│   └── target.pkl             # Target label encoder
├── templates/
│   └── index.html             # Main dashboard UI (HTML, CSS, JS)
└── src/
    ├── dataset.py             # Script to generate synthetic dataset based on clinical rules
    ├── train.py               # Model training script
    └── inference.py           # Model load and classification helper functions
```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
Make sure you have **Python 3.8+** installed. 

### 2. Clone the Repository
```bash
git clone <your-repository-url>
cd MedicineRecommendations
```

### 3. Create a Virtual Environment & Install Dependencies
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
# On macOS/Linux:
source .venv/bin/activate

# Install required libraries
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your NVIDIA API key to enable the interactive clinical assistant:
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```
*Note: If no key is set, the chatbot will run in a built-in Offline Demo Mode.*

---

## 🧠 ML Model Pipeline

If you want to recreate the dataset and retrain the model, you can run the source scripts:

1. **Generate the Dataset:**
   ```bash
   python src/dataset.py
   ```
   This generates a 3,000-row clinical dataset (`data/medical_dataset.csv`) using rule-based symptom labeling mapping symptoms to drug classes.

2. **Train the Model:**
   ```bash
   python src/train.py
   ```
   Trains a `RandomForestClassifier` (120 estimators) using Scikit-Learn. It encodes categorical features (`gender`, `cough_type`, `runny_nose_type`, `pain_type`) and saves the model objects inside the `models/` directory.

---

## 🖥️ Running the Application

Start the Flask development server:
```bash
python app.py
```

Open your browser and navigate to:
```text
http://127.0.0.1:5000/
```

---

## ⚠️ Disclaimer

This application is designed as an educational demonstration of combining machine learning, medical APIs, and LLMs in healthcare workflows. It is **not** a diagnostic tool and does **not** provide professional medical advice, diagnosis, or treatment. Users should always consult a qualified healthcare professional regarding any clinical conditions or medication decisions.
