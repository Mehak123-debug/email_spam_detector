import os
import pandas as pd
from datetime import datetime

HISTORY_FILE = "models/prediction_history.csv"

def add_to_history(text: str, prediction: str, probability: float, confidence: float, model_type: str):
    """
    Appends a new prediction entry to the local CSV file history.
    """
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    
    # Clean text to single line snippet for compact display
    clean_text = text.replace('\n', ' ').replace('\r', '')
    snippet = clean_text[:80] + "..." if len(clean_text) > 80 else clean_text
    
    new_entry = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Email Snippet": snippet,
        "Full Text": text,
        "Model": "Naive Bayes" if model_type == "nb" else "Logistic Regression",
        "Spam Probability": f"{probability * 100:.1f}%",
        "Prediction": prediction,
        "Confidence": f"{confidence * 100:.1f}%"
    }
    
    df_new = pd.DataFrame([new_entry])
    
    if os.path.exists(HISTORY_FILE):
        try:
            df_existing = pd.read_csv(HISTORY_FILE)
            df_combined = pd.concat([df_existing, df_new], ignore_index=True)
            # Limit history to last 500 entries to prevent infinite growth
            if len(df_combined) > 500:
                df_combined = df_combined.iloc[-500:]
            df_combined.to_csv(HISTORY_FILE, index=False)
        except Exception:
            # Fallback if CSV is corrupted
            df_new.to_csv(HISTORY_FILE, index=False)
    else:
        df_new.to_csv(HISTORY_FILE, index=False)

def get_history() -> pd.DataFrame:
    """
    Loads and returns the prediction history.
    """
    if not os.path.exists(HISTORY_FILE):
        return pd.DataFrame(columns=[
            "Timestamp", "Email Snippet", "Full Text", "Model", 
            "Spam Probability", "Prediction", "Confidence"
        ])
    
    try:
        df = pd.read_csv(HISTORY_FILE)
        # Reverse rows to show latest predictions first
        return df.iloc[::-1].reset_index(drop=True)
    except Exception:
        return pd.DataFrame(columns=[
            "Timestamp", "Email Snippet", "Full Text", "Model", 
            "Spam Probability", "Prediction", "Confidence"
        ])

def clear_history():
    """
    Clears all saved prediction history by removing the CSV file.
    """
    if os.path.exists(HISTORY_FILE):
        try:
            os.remove(HISTORY_FILE)
        except Exception as e:
            raise IOError(f"Failed to delete history file: {str(e)}")
