import re

# Curated standard English stopwords to keep the project light and robust offline
STOPWORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours", 
    "yourself", "yourselves", "he", "him", "his", "himself", "she", "her", "hers", "herself", 
    "it", "its", "itself", "they", "them", "their", "theirs", "themselves", "what", "which", 
    "who", "whom", "this", "that", "these", "those", "am", "is", "are", "was", "were", "be", 
    "been", "being", "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an", 
    "the", "and", "but", "if", "or", "because", "as", "until", "while", "of", "at", "by", 
    "for", "with", "about", "against", "between", "into", "through", "during", "before", 
    "after", "above", "below", "to", "from", "up", "down", "in", "out", "on", "off", "over", 
    "under", "again", "further", "then", "once", "here", "there", "when", "where", "why", 
    "how", "all", "any", "both", "each", "few", "more", "most", "other", "some", "such", 
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "s", "t", "can", 
    "will", "just", "don", "should", "now", "d", "ll", "m", "o", "re", "ve", "y"
}

def clean_text(text: str) -> str:
    """
    Cleans raw email text for TF-IDF Vectorizer.
    Removes punctuation, numbers, and stopwords, and returns a space-separated string of tokens.
    """
    if not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove URLs/Links
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Keep only letters and spaces
    text = re.sub(r'[^a-z\s]', '', text)
    
    # Tokenize and remove stopwords
    tokens = text.split()
    cleaned_tokens = [w for w in tokens if w not in STOPWORDS and len(w) > 1]
    
    return " ".join(cleaned_tokens)

def get_email_stats(text: str) -> dict:
    """
    Computes visual and structural stats for an email.
    """
    if not text:
        return {
            "char_count": 0,
            "word_count": 0,
            "link_count": 0,
            "uppercase_pct": 0.0,
            "exclamation_count": 0,
            "currency_count": 0
        }
    
    char_count = len(text)
    words = text.split()
    word_count = len(words)
    
    # Find links
    links = re.findall(r'https?://\S+|www\.\S+|\.com|\.net|\.org|\.info', text, re.IGNORECASE)
    link_count = len(links)
    
    # Uppercase letters percentage (ignoring spaces/punctuation)
    alphabetic_chars = [c for c in text if c.isalpha()]
    uppercase_chars = [c for c in alphabetic_chars if c.isupper()]
    uppercase_pct = (len(uppercase_chars) / len(alphabetic_chars) * 100) if alphabetic_chars else 0.0
    
    # Counts of interest
    exclamation_count = text.count('!')
    currency_count = sum(text.count(sym) for sym in ['$', '£', '€', '¥'])
    
    return {
        "char_count": char_count,
        "word_count": word_count,
        "link_count": link_count,
        "uppercase_pct": round(uppercase_pct, 1),
        "exclamation_count": exclamation_count,
        "currency_count": currency_count
    }

def highlight_suspicious_words(text: str, word_weights: dict, threshold: float = 0.65) -> str:
    """
    Tokenizes the input text and highlights suspicious (spam-indicative) words in red
    and safe (ham-indicative) words in green, returning styled HTML.
    
    word_weights: dict mapping lowercase words -> probability of spam P(Spam|Word)
    """
    if not text:
        return ""
    
    # Split text keeping spacing and punctuation intact
    tokens = re.split(r'(\W+)', text)
    highlighted_tokens = []
    
    for token in tokens:
        # Check if token is a word
        if token.isalnum() and not token.isdigit():
            clean_token = token.lower()
            weight = word_weights.get(clean_token, 0.5)
            
            # Highlight spammy words
            if weight >= threshold:
                # Scale intensity of red based on spamminess
                opacity = min(0.4, (weight - threshold) / (1 - threshold) * 0.4 + 0.1)
                color = "#FF4B4B" # Red
                style = (
                    f"background-color: rgba(255, 75, 75, {opacity:.2f}); "
                    f"border-bottom: 2px solid {color}; "
                    f"padding: 1px 3px; "
                    f"border-radius: 4px; "
                    f"color: {color}; "
                    f"font-weight: bold;"
                )
                highlighted_tokens.append(f'<span style="{style}" title="Spam Indicator: {weight:.2f}">{token}</span>')
            
            # Highlight highly hammy words
            elif weight <= (1 - threshold):
                opacity = min(0.4, ((1 - weight) - threshold) / (1 - threshold) * 0.4 + 0.1)
                color = "#00D4B2" # Green
                style = (
                    f"background-color: rgba(0, 212, 178, {opacity:.2f}); "
                    f"border-bottom: 2px solid {color}; "
                    f"padding: 1px 3px; "
                    f"border-radius: 4px; "
                    f"color: {color}; "
                    f"font-weight: bold;"
                )
                highlighted_tokens.append(f'<span style="{style}" title="Ham Indicator: {1 - weight:.2f}">{token}</span>')
            
            else:
                highlighted_tokens.append(token)
        else:
            # Punctuation/whitespace
            # Replace newlines with <br> for HTML rendering
            formatted_token = token.replace("\n", "<br>")
            highlighted_tokens.append(formatted_token)
            
    return "".join(highlighted_tokens)
