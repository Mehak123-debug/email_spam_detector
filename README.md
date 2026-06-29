# GuardianMail AI - Email Spam Shield & Analytics

GuardianMail AI is a modern, responsive, and visually stunning web application built to analyze, detect, and audit spam and phishing risks in emails. Using Machine Learning (Naive Bayes and Logistic Regression) paired with Natural Language Processing (NLP), this app offers interactive single-email scans, batch processing of email datasets, real-time suspicious word highlighting, and a performance analytics dashboard.

## Features
- **📩 Single Email Scan**: Real-time evaluation of emails. Provides a spam probability gauge, confidence score, and statistical profiling.
- **🔍 Real-time Suspicious Word Highlighting**: NLP-driven text inspection highlighting vocabulary that strongly indicates spam (in red) or safe ham (in green) using conditional log probability mappings.
- **📊 Batch CSV Predictor**: Drag and drop a CSV file, auto-detect columns, perform bulk evaluations, and download detailed reports with charts.
- **⚙️ Model Analytics Dashboard**: Inspect model accuracy, recall, precision, F1-scores, and interactive Plotly Confusion Matrix heatmaps.
- **🚀 Custom Training Pipeline**: Upload customized email datasets to retrain the underlying Naive Bayes and Logistic Regression classifiers on the fly.
- **📜 Prediction Audit Logs**: Persistent CSV-based session logs to audit past scans.

## Directory Structure
```text
email_spam_detector/
├── requirements.txt         # Project package dependencies
├── README.md                # Project documentation and guide
├── main.py                  # Streamlit web app entry point
├── generate_dataset.py      # Script to generate pre-packaged data
├── verify_setup.py          # Setup, training, and verification script
├── data/
│   └── spam_dataset.csv     # Local offline starter dataset
├── src/
│   ├── __init__.py
│   ├── model.py             # Machine learning classification and extraction logic
│   ├── utils.py             # Preprocessing, email statistics, and html text highlighter
│   ├── styles.py            # Premium CSS styling (glassmorphism, glowing badges, transitions)
│   └── history.py           # Local CSV log storage manager
└── models/
    ├── spam_model.pkl       # Serialized trained model
    └── prediction_history.csv # Session prediction logs
```

## Setup & Running the Application

### 1. Verification & Pre-Training
Before launching the app, run the setup script. This generates the initial training data, trains the classifiers, registers default parameters, and checks system health:
```bash
python verify_setup.py
```

### 2. Launch the Streamlit App
Start the Streamlit application server:
```bash
streamlit run main.py
```

The application will launch in your default web browser (typically at `http://localhost:8501`).
