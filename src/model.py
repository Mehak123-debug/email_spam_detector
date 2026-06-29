import os
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from src.utils import clean_text

class SpamClassifierModel:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            preprocessor=clean_text,
            sublinear_tf=True,
            ngram_range=(1, 2),
            max_features=5000
        )
        self.nb_model = MultinomialNB(alpha=1.0)
        self.lr_model = LogisticRegression(C=1.0, max_iter=1000)
        self.is_trained = False
        self.metrics = {}
        self.word_weights = {"nb": {}, "lr": {}}

    def train(self, df: pd.DataFrame):
        """
        Trains both Naive Bayes and Logistic Regression classifiers on the provided dataframe.
        Expects columns 'text' and 'label' (with values 'spam' or 'ham').
        """
        if df.empty or 'text' not in df.columns or 'label' not in df.columns:
            raise ValueError("Dataframe must contain 'text' and 'label' columns and not be empty.")

        # Convert labels to binary (1 for spam, 0 for ham)
        y = (df['label'].str.lower() == 'spam').astype(int).values
        X = df['text'].values

        # Split into training and testing sets (80/20 split)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Fit vectorizer and transform text
        X_train_vec = self.vectorizer.fit_transform(X_train)
        X_test_vec = self.vectorizer.transform(X_test)

        # Train Naive Bayes
        self.nb_model.fit(X_train_vec, y_train)
        y_pred_nb = self.nb_model.predict(X_test_vec)
        
        # Train Logistic Regression
        self.lr_model.fit(X_train_vec, y_train)
        y_pred_lr = self.lr_model.predict(X_test_vec)

        # Compute metrics
        self.metrics = {
            "nb": self._compute_metrics(y_test, y_pred_nb),
            "lr": self._compute_metrics(y_test, y_pred_lr)
        }

        # Calculate word weights for highlighting
        self._calculate_word_weights()
        
        self.is_trained = True

    def _compute_metrics(self, y_true, y_pred):
        cm = confusion_matrix(y_true, y_pred)
        # Handle cases where confusion matrix might not be 2x2 (e.g. only one class in test split)
        tn, fp, fn, tp = 0, 0, 0, 0
        if cm.shape == (2, 2):
            tn, fp, fn, tp = cm.ravel()
        elif cm.shape == (1, 1):
            if y_true[0] == 1:
                tp = cm[0, 0]
            else:
                tn = cm[0, 0]
                
        return {
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "precision": float(precision_score(y_true, y_pred, zero_division=0)),
            "recall": float(recall_score(y_true, y_pred, zero_division=0)),
            "f1": float(f1_score(y_true, y_pred, zero_division=0)),
            "confusion_matrix": [[int(tn), int(fp)], [int(fn), int(tp)]]
        }

    def _calculate_word_weights(self):
        """
        Calculates the spamminess index (0.0 to 1.0) for each word in the vocabulary.
        For Naive Bayes: P(Spam | word) using Bayes rule on feature log probabilities.
        For Logistic Regression: Sigmoid of model coefficients.
        """
        vocab = self.vectorizer.vocabulary_
        words = sorted(vocab.keys(), key=lambda w: vocab[w])
        
        # --- Naive Bayes Weights ---
        # feature_log_prob_ shape is (n_classes, n_features)
        log_prob_ham = self.nb_model.feature_log_prob_[0]
        log_prob_spam = self.nb_model.feature_log_prob_[1]
        
        p_word_given_ham = np.exp(log_prob_ham)
        p_word_given_spam = np.exp(log_prob_spam)
        
        prior_ham = np.exp(self.nb_model.class_log_prior_[0])
        prior_spam = np.exp(self.nb_model.class_log_prior_[1])
        
        denom = (p_word_given_spam * prior_spam) + (p_word_given_ham * prior_ham)
        denom = np.where(denom == 0, 1e-10, denom)
        
        nb_spam_probs = (p_word_given_spam * prior_spam) / denom
        self.word_weights["nb"] = {word: float(nb_spam_probs[idx]) for word, idx in vocab.items()}
        
        # --- Logistic Regression Weights ---
        # coef_ shape is (1, n_features)
        coefs = self.lr_model.coef_[0]
        # Map coefficients to [0.0, 1.0] using the standard sigmoid function
        lr_spam_probs = 1 / (1 + np.exp(-coefs))
        self.word_weights["lr"] = {word: float(lr_spam_probs[idx]) for word, idx in vocab.items()}

    def predict(self, text: str, model_type: str = "nb", threshold: float = 0.5) -> dict:
        """
        Predicts whether an email is Spam or Ham.
        model_type: 'nb' or 'lr'
        threshold: Decision boundary probability for spam class (default 0.5)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions.")
            
        # Clean and vectorize
        vec_text = self.vectorizer.transform([text])
        
        # Predict probability
        model = self.nb_model if model_type == "nb" else self.lr_model
        probs = model.predict_proba(vec_text)[0] # [P(Ham), P(Spam)]
        
        spam_prob = float(probs[1])
        prediction = "Spam" if spam_prob >= threshold else "Not Spam"
        
        # Confidence score (how far probability is from the decision threshold, normalized)
        # e.g., if threshold is 0.5, spam_prob = 0.9 has a confidence of 0.9.
        # Generally, confidence is the probability of the predicted class.
        confidence = spam_prob if prediction == "Spam" else (1.0 - spam_prob)

        return {
            "prediction": prediction,
            "spam_probability": spam_prob,
            "confidence": confidence,
            "model_type": model_type
        }

    def get_top_features(self, model_type: str = "nb", top_n: int = 15) -> list:
        """
        Returns the top_n words that are strongest predictors for Spam.
        Returns a list of tuples (word, score).
        """
        weights = self.word_weights[model_type]
        sorted_weights = sorted(weights.items(), key=lambda item: item[1], reverse=True)
        return sorted_weights[:top_n]

    def save(self, filepath: str):
        """Saves the trained model state to a pickle file."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        state = {
            "vectorizer": self.vectorizer,
            "nb_model": self.nb_model,
            "lr_model": self.lr_model,
            "metrics": self.metrics,
            "word_weights": self.word_weights,
            "is_trained": self.is_trained
        }
        with open(filepath, "wb") as f:
            pickle.dump(state, f)

    def load(self, filepath: str):
        """Loads the model state from a pickle file."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"No saved model found at {filepath}")
            
        with open(filepath, "rb") as f:
            state = pickle.load(f)
            
        self.vectorizer = state["vectorizer"]
        self.nb_model = state["nb_model"]
        self.lr_model = state["lr_model"]
        self.metrics = state["metrics"]
        self.word_weights = state["word_weights"]
        self.is_trained = state["is_trained"]
