# Walkthrough: Database Migration to SQLite

We have migrated the authentication backend of the **GuardianMail AI Console** from JSON files to a robust, persistent **SQLite database** system.

---

## 🛠️ Changes Implemented

1. **SQLite Database Engine (`src/auth.py`)**:
   - Created database connection rules pointing to `models/guardian_auth.db`.
   - Setup automatic schema initialization for a `users` table storing `id`, `username` (indexed case-insensitively using `COLLATE NOCASE`), `password_hash`, `salt`, and `created_at`.
   - Replaced all raw dictionary saves with parameterized SQL prepared statements (e.g. `INSERT INTO users...`) to prevent SQL Injection risks.

2. **Security Enhancements**:
   - Swapped standard SHA-256 hashing for **Salted SHA-256 hashing**.
   - Employs `secrets.token_hex(16)` to generate a cryptographically random, user-specific 32-character salt during signup.
   - Calculates stored hashes using $hash = \text{SHA-256}(password + salt)$, neutralizing rainbow table attacks.

3. **Session Verification (`verify_setup.py`)**:
   - Integrated test cases executing user registration, valid credential checks, and invalid/non-existent user lookups against the SQLite engine database.

---

## 🔬 Automated Verification Output

Running the setup script successfully validated the new SQLite database layer:
* **Table Initialization**: Confirmed active.
* **Registration Test**: Succeeded (`Registration successful! You can now log in.`).
* **Authentication Verification**:
  - Correct credentials: **`PASSED`**
  - Incorrect credentials: **`PASSED`**
  - Unknown username lookup: **`PASSED`**
* **Persistence**: Credential records are preserved in `models/guardian_auth.db` and remain fully valid across server shutdowns or terminal restarts.
