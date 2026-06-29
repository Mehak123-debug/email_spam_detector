import os
import pandas as pd
from src.model import SpamClassifierModel
from generate_dataset import generate_dataset

def main():
    print("=== Email Spam Detector: Setting up and Verifying ===")
    
    # 1. Generate local dataset
    print("\n[Step 1] Generating sample dataset...")
    generate_dataset()
    
    # 2. Check files exist
    dataset_path = "data/spam_dataset.csv"
    if not os.path.exists(dataset_path):
        print("[-] Error: Dataset was not created successfully.")
        return False
    print("[+] Dataset created successfully.")

    # 3. Train Model
    print("\n[Step 2] Training models (Naive Bayes & Logistic Regression)...")
    df = pd.read_csv(dataset_path)
    model = SpamClassifierModel()
    model.train(df)
    
    print(f"[+] Model trained successfully.")
    print(f"    - Naive Bayes Accuracy: {model.metrics['nb']['accuracy'] * 100:.1f}%")
    print(f"    - Logistic Regression Accuracy: {model.metrics['lr']['accuracy'] * 100:.1f}%")
    
    # Ensure accuracy is healthy
    if model.metrics['nb']['accuracy'] < 0.80 or model.metrics['lr']['accuracy'] < 0.80:
        print("[-] Warning: Model accuracy is lower than expected.")
    else:
        print("[+] Model accuracy is solid.")

    # 4. Save Model
    model_path = "models/spam_model.pkl"
    print(f"\n[Step 3] Saving model state to {model_path}...")
    model.save(model_path)
    
    if not os.path.exists(model_path):
        print("[-] Error: Failed to save model file.")
        return False
    print("[+] Model saved successfully.")

    # 5. Sanity Check Inference
    print("\n[Step 4] Performing sanity checks...")
    loaded_model = SpamClassifierModel()
    loaded_model.load(model_path)
    
    spam_test = "Subject: Urgent Winner! Click this link to claim your $5,000 credit prize immediately!"
    ham_test = "Hi team, please find the meeting agenda attached. Let me know if you want to add any items."
    
    res_spam = loaded_model.predict(spam_test, model_type="nb")
    res_ham = loaded_model.predict(ham_test, model_type="nb")
    
    print(f"Test 1 (Expected: Spam): {res_spam['prediction']} (Prob: {res_spam['spam_probability']:.2f})")
    print(f"Test 2 (Expected: Not Spam): {res_ham['prediction']} (Prob: {res_ham['spam_probability']:.2f})")
    
    if res_spam['prediction'] != 'Spam':
        print("[-] Failure: Spam test did not classify as Spam.")
        return False
    if res_ham['prediction'] != 'Not Spam':
        print("[-] Failure: Ham test did not classify as Not Spam.")
        return False
        
    print("[+] Sanity checks passed!")
    
    # 6. Verify suspicious words feature
    print("\n[Step 5] Checking feature weighting...")
    top_nb = loaded_model.get_top_features("nb", top_n=5)
    print("Top Naive Bayes Spam words:", top_nb)
    if not top_nb:
        print("[-] Failure: Vocabulary weights are empty.")
        return False
        
    print("\n[SUCCESS] Setup and verification complete! The web application is ready to run.")
    return True

if __name__ == "__main__":
    main()
