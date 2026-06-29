# Project Analysis: GuardianMail AI Console

We have analyzed all files and architecture inside the default workspace at `C:\Users\user\.gemini\antigravity\scratch\email_spam_detector`. 

Currently, there is one active project: **`email_spam_detector`** (GuardianMail AI Console). Below is a comprehensive breakdown of its architectural layers, dependencies, machine learning engines, and data persistence models.

---

## 📂 Project Directory Structure

```text
email_spam_detector/
├── requirements.txt         # Project package dependencies
├── README.md                # General project guide and setup instructions
├── main.py                  # Main Streamlit web application router and UI pages
├── generate_dataset.py      # Core offline spam/ham emails training dataset builder
├── verify_setup.py          # Automated verification script for models, inference, and databases
├── data/
│   └── spam_dataset.csv     # Curated email dataset (94 rows: 51 ham, 43 spam)
├── models/
│   ├── guardian_auth.db     # SQLite Database storing users, salts, and password hashes
│   ├── spam_model.pkl       # Pre-trained vectorizer and model pickles
│   └── prediction_history.csv # Session prediction logs
└── src/
    ├── __init__.py
    ├── auth.py              # Persistent SQLite database authentication logic
    ├── model.py             # TF-IDF vectorization, MultinomialNB, and Logistic Regression
    ├── utils.py             # NLP cleaners, metrics extractor, and HTML highlighting
    ├── styles.py            # Premium CSS styling (glassmorphism, animations, responsive design)
    └── history.py           # Persistent CSV logging system for predictions
```

---

## ⚙️ Architecture Layers & Module Analysis

### 1. Database & Authentication Layer (`src/auth.py`)
- **Backend Store**: Upgraded from JSON to **SQLite (`models/guardian_auth.db`)**.
- **Schema**: Contains a `users` table mapping `username TEXT UNIQUE COLLATE NOCASE`, `password_hash TEXT`, `salt TEXT`, and `created_at TIMESTAMP`.
- **Security**: 
  - Generates a cryptographically secure 32-character random salt (`secrets.token_hex(16)`) per user.
  - Hashes credentials using `hashlib.sha256(password + salt)`.
  - Employs parameterized SQL queries to prevent SQL injection vulnerabilities.
  - Performs case-insensitive username checks.

### 2. Machine Learning Engine (`src/model.py`)
- **Feature Extraction**: `TfidfVectorizer` configured with sublinear TF scaling, n-grams `(1, 2)`, and a limit of `5000` features.
- **Classifiers**:
  - **Multinomial Naive Bayes (MultinomialNB)**: Default classifier, F1 score of **`94.7%`**.
  - **Logistic Regression**: Backup classifier, F1 score of **`89.5%`**.
- **Word Weight Mapping**: Computes conditional probabilities $P(\text{Spam} | \text{Word})$ based on training logs to extract vocab words most indicative of spam (e.g. `click`, `claim`, `online`).
- **Persistence**: Models are pre-trained and serialized using `pickle` to `models/spam_model.pkl`.

### 3. Natural Language Processing & Utilities (`src/utils.py`)
- **Lexical Cleaning**: Converts characters to lowercase, strips URLs, handles email addresses, removes special digits, and runs tokenization against a lightweight inline list of standard English stopwords.
- **Email Statistics**: Measures metadata indicators commonly skewed in spam emails:
  - Total character count and word count.
  - Link count (phishing links).
  - Capital letter percentage (CAPS lock detection).
  - Currency symbol count ($ / £ / € / ¥) and exclamation marks.
- **Suspicious Highlight Highlighter**: Uses regex word boundaries to matches tokens against spam log weights. Words exceeding a probability threshold are styled inline as red glowing elements; safe indicators are highlighted in green.

### 4. UI / UX & Responsive Styling System (`src/styles.py`)
- **Visual Grid**: Renders a dark cybersecurity glassmorphism dashboard overlaying Streamlit's layout.
- **Icons Pack**: Linked **FontAwesome** library.
- **Animations**: CSS animations include keyframe blinking lights (status dot), pulsing glows (assessment badges), and sliding laser laser-sweepers.
- **Mobile Adaptability**: Uses `@media` rules to wrap columns, compact cards, resize headings, and scroll tables properly on tablet and phone screens.

### 5. Prediction History Manager (`src/history.py`)
- **Backend Logs**: Saves single-email prediction logs containing timestamp, text snippets, model engine, probability, and confidence score to a persistent CSV (`models/prediction_history.csv`).
- **Limit Checks**: Truncates history at 500 rows to ensure files remain lightweight.
