import os
import sys

# Priority resolution for local path imports (prevents clashes with global/system modules)
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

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

    # 7. Verify SQLite & BCrypt Authentication System
    print("\n[Step 6] Verifying SQLite & BCrypt Authentication System...")
    from src.auth import (
        register_user, authenticate_user, change_password, get_user_info,
        update_profile_info, delete_user_account, log_activity, get_activity_logs
    )
    import sqlite3
    import bcrypt
    
    # Clean up verification users from database if they exist for clean test runs
    conn = sqlite3.connect("models/guardian_auth.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE username IN ('verify_agent', 'Verify_Agent', 'weak_agent')")
    conn.commit()
    conn.close()
    
    # Test 6.1: Password Complexity Check
    print("Testing password complexity rules...")
    weak_reg, weak_msg = register_user("weak_agent", "weak")
    print(f"  - Weak password registration test (Expected fail): {weak_msg} (Status: {weak_reg})")
    if weak_reg:
        print("[-] Failure: Weak password was accepted.")
        return False
        
    # Test 6.2: Strong Password Registration
    print("Testing strong password registration...")
    strong_reg, strong_msg = register_user("verify_agent", "SecurePass123!")
    print(f"  - Strong password registration test (Expected pass): {strong_msg} (Status: {strong_reg})")
    if not strong_reg:
        print("[-] Failure: Strong password registration failed.")
        return False
        
    # Test 6.3: Duplicate Username Case-Insensitive Check
    print("Testing duplicate account prevention...")
    dup_reg, dup_msg = register_user("Verify_Agent", "SecurePass123!")
    print(f"  - Case-insensitive duplicate test (Expected fail): {dup_msg} (Status: {dup_reg})")
    if dup_reg:
        print("[-] Failure: Duplicate case-insensitive account registered.")
        return False
        
    # Test 6.4: BCrypt Hashing Signature Check
    print("Testing database password hash storage...")
    conn = sqlite3.connect("models/guardian_auth.db")
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username = 'verify_agent'")
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        print("[-] Failure: Registered user not found in database.")
        return False
        
    stored_hash = row[0]
    print(f"  - Stored Hash Signature: {stored_hash}")
    # Bcrypt hashes typically start with $2a$ or $2b$
    if not (stored_hash.startswith("$2b$") or stored_hash.startswith("$2a$")):
        print("[-] Failure: Password is not hashed using bcrypt.")
        return False
    print("  - Stored Hash signature validated (Bcrypt identified).")
    
    # Test 6.5: Authenticating Credentials
    print("Testing authentication credentials checking...")
    auth_ok = authenticate_user("verify_agent", "SecurePass123!")
    auth_bad = authenticate_user("verify_agent", "wrongpass")
    
    print(f"  - Authentication with correct password: {'PASSED' if auth_ok else 'FAILED'}")
    print(f"  - Authentication with incorrect password: {'PASSED' if not auth_bad else 'FAILED'}")
    
    if not auth_ok or auth_bad:
        print("[-] Failure: Authentication checks failed.")
        return False
        
    # Test 6.6: Change Password Logic
    print("Testing security code update (Change Password)...")
    change_fail, change_fail_msg = change_password("verify_agent", "wrong_old_pwd", "NewSecurePass99!")
    print(f"  - Change with wrong old password (Expected fail): {change_fail_msg} (Status: {change_fail})")
    
    change_ok, change_ok_msg = change_password("verify_agent", "SecurePass123!", "NewSecurePass99!")
    print(f"  - Change with correct parameters (Expected pass): {change_ok_msg} (Status: {change_ok})")
    
    # Re-authenticate with new password
    auth_new_ok = authenticate_user("verify_agent", "NewSecurePass99!")
    auth_old_fail = authenticate_user("verify_agent", "SecurePass123!")
    
    print(f"  - Authentication with new password: {'PASSED' if auth_new_ok else 'FAILED'}")
    print(f"  - Authentication with old password: {'PASSED' if not auth_old_fail else 'FAILED'}")
    
    if change_fail or not change_ok or not auth_new_ok or auth_old_fail:
        print("[-] Failure: Password changing logic tests failed.")
        return False
        
    # Test 6.7: User Info Loading
    info = get_user_info("verify_agent")
    print(f"Testing User Metadata Retrieval: {info}")
    if not info or info.get("username") != "verify_agent" or "created_at" not in info:
        print("[-] Failure: User info metadata retrieval failed.")
        return False
        
    # Test 6.8: Profile Editing check
    print("Testing profile metadata updates...")
    prof_ok, prof_msg = update_profile_info("verify_agent", "Agent Commander", "commander@guardianmail.ai")
    print(f"  - Profile edit status (Expected pass): {prof_msg} (Status: {prof_ok})")
    info_updated = get_user_info("verify_agent")
    if not prof_ok or info_updated.get("name") != "Agent Commander" or info_updated.get("email") != "commander@guardianmail.ai":
        print("[-] Failure: Profile details did not persist in database.")
        return False
        
    # Test 6.9: Database Activity Log Checks
    print("Testing activity logs writing and loading...")
    log_activity("verify_agent", "Download", "Downloaded audit suite log verify check.")
    logs = get_activity_logs("verify_agent")
    found_log = False
    for l in logs:
        if l["Action"] == "Download" and "audit suite log" in l["Details"]:
            found_log = True
            break
    print(f"  - Activity log registered (Expected true): {found_log}")
    if not found_log:
        print("[-] Failure: Activity log was not written or loaded.")
        return False
        
    # Test 6.10: User Account Deletion and Logs Purge
    print("Testing user account deletion protocol...")
    del_ok, del_msg = delete_user_account("verify_agent")
    print(f"  - Deletion command status (Expected pass): {del_msg} (Status: {del_ok})")
    auth_check = authenticate_user("verify_agent", "NewSecurePass99!")
    logs_check = get_activity_logs("verify_agent")
    if not del_ok or auth_check or len(logs_check) > 0:
        print("[-] Failure: Deletion checks failed to wipe credentials and logs.")
        return False
        
    print("[+] SQLite & BCrypt authentication tests passed!")
    print("\n[SUCCESS] Setup and verification complete! The web application is ready to run.")
    return True

if __name__ == "__main__":
    main()
