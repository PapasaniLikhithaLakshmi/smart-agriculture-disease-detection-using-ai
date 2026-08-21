# 🌱 AgriDoctor AI – Smart Agriculture Disease Detection Using AI

> **A complete, end-to-end Deep Learning & Web System designed for farmers, agricultural students, and researchers to detect crop leaf diseases using Convolutional Neural Networks (CNN).**

---

## 📌 Project Overview

**AgriDoctor AI** is a real-world web application that diagnoses crop foliage health from leaf photographs. When a farmer or scout uploads a leaf photo:
1. The backend validates and preprocesses the image.
2. A deep Convolutional Neural Network (CNN) analyzes visual lesion features, pigmentation, and chlorophyll patterns.
3. The model outputs a predicted health class, confidence score, possible symptoms, and safe next-step guidance.
4. Scan telemetry is automatically logged in an SQLite database for trend tracking on an interactive Farm Health Dashboard.

---

## 🛡️ Important Safety & Agricultural Advisory Compliance

- **Decision-Support Focus:** Predictions explicitly state **"Possible disease detected"** rather than definitive guarantees.
- **Safety Disclaimer:** *"This AI result is for decision support. Please confirm important treatment decisions with a qualified agricultural expert/local agriculture officer."*
- **No Chemical Prescriptions:** The system prioritizes cultural management (canopy ventilation, tool sanitation, pruning, avoiding overhead watering) and advises consulting certified agronomists before applying chemical fungicides.
- **Low-Confidence Safeguard:** If prediction confidence falls below the configurable threshold (default `60%`), the system tags the result as **Uncertain** and requests a clearer photo.

---

## 🚀 Key Features

1. **Real Deep Learning Inference:** Live CNN forward inference using PyTorch / Torchvision with data augmentation and ImageNet normalization.
2. **Crop Selection Support:** Active recognition tailored to trained classes (e.g. Tomato Healthy vs Diseased / Blights).
3. **Farmer-Friendly UI:** Simple drag-and-drop file upload, mobile camera capture (`capture="environment"`), and live preview.
4. **Actionable Results:** Visual confidence meters, "Why this result?" breakdown, symptoms checklist, and safe management steps.
5. **Farm Health Dashboard:** Live aggregated metrics and interactive Chart.js charts (Crop Health Ratio doughnut, Disease Frequency bar, Scouting Activity timeline).
6. **Scan History:** Searchable archive with image thumbnails, confidence ratings, and record deletion.
7. **Crop & Disease Library:** Reference repository detailing symptoms, prevention, and safe cultural practices.
8. **Cloud-Deployment Ready:** Pre-configured for seamless 1-click deployment on [Render](https://render.com).

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Bootstrap 5, Chart.js, FontAwesome |
| **Backend** | Python, Flask, Werkzeug |
| **AI / Machine Learning** | PyTorch, Torchvision, Scikit-Learn, NumPy |
| **Image Processing** | Pillow (PIL), NumPy |
| **Database** | SQLite3 |
| **Data Visualization** | Matplotlib, Seaborn, Chart.js |
| **Production WSGI** | Gunicorn (Linux/Render), Waitress (Windows) |

---

## 📂 Project Structure

```
smart-agriculture-ai/
├── app.py                     # Main Flask web application & REST API routes
├── model.py                   # CNN Architecture definition & PyTorch transforms
├── train_model.py             # Dataset loader, augmentation, CNN trainer & evaluation
├── predict.py                 # Standalone prediction CLI & inference engine
├── generate_dataset.py        # Procedural starter dataset generator
├── requirements.txt           # Python package dependencies
├── Procfile                   # Process file for Render web service
├── render.yaml                # Render Infrastructure-as-Code deployment file
├── .env.example               # Template environment configuration
├── README.md                  # Comprehensive project documentation
│
├── model/                     # Saved Model Artifacts & Evaluation Plots
│   ├── crop_disease_model.pt  # Trained PyTorch CNN model weights
│   ├── crop_disease_model.keras # Standard model descriptor metadata
│   ├── classes.json           # Trained class names index
│   ├── accuracy.png           # Training vs Validation accuracy curve
│   ├── loss.png               # Training vs Validation loss curve
│   └── confusion_matrix.png   # Model test-set confusion matrix heatmap
│
├── dataset/                   # Folder-based image dataset
│   ├── Healthy/               # Healthy crop leaf samples
│   └── Diseased/              # Diseased crop leaf samples
│
├── database/
│   └── agriculture.db         # SQLite database storing scan records
│
├── templates/                 # Jinja2 HTML Templates
│   ├── base.html              # Base layout with navbar & footer
│   ├── index.html             # Landing page with hero & workflow
│   ├── detect.html            # Image upload & camera capture interface
│   ├── result.html            # Detailed AI analysis result page
│   ├── dashboard.html         # Farm health analytics dashboard
│   ├── history.html           # Previous scans archive with search & delete
│   ├── diseases.html          # Crop & Disease knowledge base library
│   ├── about.html             # System architecture & academic summary
│   └── 404.html               # Custom 404 page
│
├── static/                    # Static Assets
│   ├── css/
│   │   └── style.css          # Modern agricultural green theme styles
│   ├── js/
│   │   └── script.js          # Drag-and-drop, AJAX inference & Chart.js logic
│   └── uploads/               # Directory for user-uploaded leaf photos
│
└── utils/                     # Backend Utilities
    ├── __init__.py
    ├── db.py                  # SQLite database manager & queries
    ├── disease_info.py        # Disease symptoms & safe guidance knowledge base
    └── image_utils.py         # Image quality validation & security checks
```

---

## ⚙️ Installation & Local Setup

### 1. Clone or Open the Project
```bash
cd smart-agriculture-ai
```

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell / Command Prompt):**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🧠 Dataset & Model Training

### Step 1: Prepare the Dataset
AgriDoctor AI supports any standard folder-based dataset.
- Place your image classes inside the `dataset/` directory:
```
dataset/
├── Healthy/
│   ├── image1.jpg
│   └── image2.jpg
└── Diseased/
    ├── image1.jpg
    └── image2.jpg
```

> **Instant Starter Dataset:** To immediately generate a sample dataset without downloading external files:
> ```bash
> python generate_dataset.py
> ```

### Step 2: Train the CNN Model
Run the end-to-end training pipeline:
```bash
python train_model.py
```
**What happens during training:**
1. Dynamically detects all class folders in `dataset/`.
2. Applies real-time data augmentations (flips, rotations, color jitter).
3. Splits data into 80% Train, 10% Validation, and 10% Test.
4. Trains the 4-block deep CNN using AdamW optimizer and cross-entropy loss.
5. Saves model weights to `model/crop_disease_model.pt`.
6. Evaluates the test set and outputs Classification Report (Precision, Recall, F1) and Confusion Matrix.
7. Automatically generates visual metric plots:
   - `model/accuracy.png`
   - `model/loss.png`
   - `model/confusion_matrix.png`

---

## 🏃 Running the Web Application

### Development Server:
```bash
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

### Production WSGI Server (Windows):
```powershell
waitress-serve --port=5000 app:app
```

### Production WSGI Server (Linux / macOS):
```bash
gunicorn app:app --bind 0.0.0.0:5000 --workers 2
```

---

## 🧪 Testing Image Prediction (CLI)

You can also run standalone inference on any image directly from the command line:

```bash
python predict.py dataset/Healthy/healthy_leaf_001.jpg
```
**Sample JSON Output:**
```json
{
    "success": true,
    "prediction": "Healthy",
    "confidence": 99.92,
    "status": "healthy",
    "message": "Leaf appears healthy based on AI pattern analysis.",
    "raw_prediction": "Healthy",
    "all_probabilities": {
        "Diseased": 0.08,
        "Healthy": 99.92
    },
    "error": null
}
```

---

## ☁️ Deploying to Render

This repository is pre-configured for 1-click deployment on [Render](https://render.com).

### Deployment Steps:
1. Push your repository to **GitHub** or **GitLab**.
2. Log in to [Render Dashboard](https://dashboard.render.com/) and click **New +** > **Web Service**.
3. Connect your repository.
4. Configure settings:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt && python generate_dataset.py && python train_model.py`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
5. (Optional) Set Environment Variables:
   - `CONFIDENCE_THRESHOLD`: `60.0`
   - `SECRET_KEY`: `<your-random-secret>`
6. Click **Create Web Service**. Render will install dependencies, train the model, and launch the live site!

---

## 📡 REST API Documentation

| Method | Endpoint | Description | Parameters |
|---|---|---|---|
| `GET` | `/` | Home Landing Page | - |
| `GET` | `/detect` | Detection Upload Interface | - |
| `POST` | `/predict` | AI Inference Endpoint | `image` (File), `crop` (Text) |
| `GET` | `/result/<id>` | Full Result Details | `id` (Scan ID) |
| `GET` | `/dashboard` | Farm Health Dashboard | - |
| `GET` | `/history` | Previous Scan History | - |
| `GET` | `/diseases` | Crop & Disease Library | - |
| `GET` | `/about` | Technical Architecture | - |
| `DELETE` | `/api/scan/<id>` | Delete Scan & Image | `id` (Scan ID) |
| `GET` | `/api/stats` | JSON Telemetry Stats | - |

---

## 🗄️ Database Schema (`database/agriculture.db`)

Table: `scans`
- `id` (INTEGER, PRIMARY KEY, AUTOINCREMENT)
- `crop` (TEXT)
- `image_path` (TEXT)
- `prediction` (TEXT)
- `confidence` (REAL)
- `status` (TEXT: `'healthy'`, `'possible_disease'`, `'uncertain'`)
- `symptoms` (TEXT)
- `guidance` (TEXT)
- `created_at` (TIMESTAMP)

---

## 🔭 Future Scope & Enhancements

- **Multi-Crop Expansion:** Expand dataset to 30+ crop families including Rice, Maize, Potato, and Cotton.
- **Vision Transformers:** Integrate lightweight ViT / MobileNetV3 backbones.
- **IoT Environmental Sensors:** Correlate leaf scans with soil moisture and ambient humidity sensors.
- **Drone Scouting:** Field-level aerial imagery stitching to detect disease hotspots at farm scale.
- **Nutrient Deficiencies:** Simultaneous detection of nitrogen, phosphorus, and potassium deficiencies.

---

## 📄 License
This project is licensed under the MIT License – open for academic learning, research, and non-commercial development.
