import os
import sys

# Priority resolution for local path imports (prevents clashes with global/system modules)
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Import modular project components
from src.model import SpamClassifierModel
from src.utils import get_email_stats, highlight_suspicious_words
from src.styles import inject_custom_styles
from src.history import add_to_history, get_history, clear_history
from src.auth import (
    authenticate_user, register_user, change_password, get_user_info,
    update_profile_info, delete_user_account, log_activity, get_activity_logs
)

# Setup Streamlit page configuration
st.set_page_config(
    page_title="GuardianMail AI - Email Spam Shield",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state variables
if "reload_model_counter" not in st.session_state:
    st.session_state.reload_model_counter = 0

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "current_page" not in st.session_state:
    st.session_state.current_page = "landing"

# Settings defaults
if "settings_theme" not in st.session_state:
    st.session_state.settings_theme = "Teal"
if "settings_mode" not in st.session_state:
    st.session_state.settings_mode = "Dark Mode"
if "settings_notify_email" not in st.session_state:
    st.session_state.settings_notify_email = True
if "settings_notify_sound" not in st.session_state:
    st.session_state.settings_notify_sound = False
if "settings_lang" not in st.session_state:
    st.session_state.settings_lang = "English"

# Inject custom styles for glassmorphism, cybersecurity elements, and responsive designs
inject_custom_styles()

theme_color_map = {
    "Teal": "#00D4B2",
    "Blue": "#007CFF",
    "Cyan": "#00F0FF",
    "Red": "#FF4B4B",
    "Purple": "#A800FF"
}
selected_color = theme_color_map.get(st.session_state.settings_theme, "#00D4B2")

# Apply dynamic custom variables overrides
st.markdown(f"""
<style>
    :root {{
        --cyber-teal: {selected_color} !important;
        --cyber-glow-teal: rgba({','.join(str(int(selected_color.lstrip('#')[i:i+2], 16)) for i in (0, 2, 4))}, 0.25) !important;
    }}
</style>
""", unsafe_allow_html=True)

# Apply Light mode styling overrides if selected
if st.session_state.settings_mode == "Light Mode (Standard)":
    st.markdown("""
    <style>
        :root {
            --background-color: #F4F6F9 !important;
            --secondary-background-color: #FFFFFF !important;
            --text-color: #1E293B !important;
        }
        .glass-card, .cyber-dashboard-metric {
            background-color: #FFFFFF !important;
            box-shadow: 0 4px 20px rgba(0,0,0,0.05) !important;
            border: 1px solid rgba(0,0,0,0.08) !important;
        }
        div[data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid rgba(0,0,0,0.08) !important;
        }
        .nav-profile-menu {
            background: rgba(0,0,0,0.05) !important;
            border: 1px solid rgba(0,0,0,0.08) !important;
        }
    </style>
    """, unsafe_allow_html=True)

MODEL_PATH = "models/spam_model.pkl"
DATASET_PATH = "data/spam_dataset.csv"

@st.cache_resource
def get_model(reload_trigger=0):
    """
    Cached model loader. If the model file is not found, it trains
    one on the fly using the pre-packaged dataset.
    """
    model = SpamClassifierModel()
    if not os.path.exists(MODEL_PATH):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        if os.path.exists(DATASET_PATH):
            df = pd.read_csv(DATASET_PATH)
        else:
            from generate_dataset import generate_dataset
            generate_dataset()
            df = pd.read_csv(DATASET_PATH)
        model.train(df)
        model.save(MODEL_PATH)
    else:
        model.load(MODEL_PATH)
    return model

# Load the cached model state
try:
    classifier = get_model(st.session_state.reload_model_counter)
except Exception as e:
    st.error(f"Failed to load machine learning model: {str(e)}")
    classifier = None

# ==============================================================================
# ROUTER SYSTEM
# ==============================================================================

# --- 1. LANDING PAGE ---
if st.session_state.current_page == "landing" and not st.session_state.logged_in:
    st.markdown("<div class='landing-container'>", unsafe_allow_html=True)
    
    # Custom Responsive Navbar inside Landing Page
    col_nav1, col_nav2 = st.columns([3, 1])
    with col_nav1:
        st.markdown("<div class='landing-brand'><i class='fa-solid fa-shield-halved'></i> GuardianMail AI</div>", unsafe_allow_html=True)
    with col_nav2:
        sub_col1, sub_col2 = st.columns(2)
        with sub_col1:
            if st.button("Log In", key="nav_login"):
                st.session_state.current_page = "login"
                st.rerun()
        with sub_col2:
            if st.button("Sign Up", key="nav_signup"):
                st.session_state.current_page = "signup"
                st.rerun()

    # Hero Section
    st.markdown("""
    <div class='landing-hero'>
        <span class='landing-badge'><i class='fa-solid fa-network-wired'></i> Zero Trust Inbox Guard</span>
        <h1 class='landing-title'>Intelligent Email Defenses & Phishing Safeguard</h1>
        <p class='landing-subtitle'>Empower your business and local inbox with machine learning filters. GuardianMail AI uses natural language processing (NLP) to parse, statistics-profile, and block deceptive spam and dangerous links instantly.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Large Hero CTA button
    col_cta, _ = st.columns([1, 3])
    with col_cta:
        if st.button("Launch Security Console 🚀", key="hero_cta"):
            st.session_state.current_page = "login"
            st.rerun()
            
    # Key Features
    st.markdown("### Security Features")
    st.markdown("""
    <div class="features-grid">
        <div class="feature-card">
            <div class="feature-icon-wrapper"><i class="fa-solid fa-magnifying-glass-chart"></i></div>
            <h4 class="feature-title">Real-Time Threat Scans</h4>
            <p class="feature-desc">Scan messages instantly. GuardianMail flags malicious vocab tokens based on conditional class weights.</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon-wrapper"><i class="fa-solid fa-server"></i></div>
            <h4 class="feature-title">Batch Auditing CSV</h4>
            <p class="feature-desc">Process heavy email sheets or database pools at once. Export clean, labeled reports in standard format.</p>
        </div>
        <div class="feature-card">
            <div class="feature-icon-wrapper"><i class="fa-solid fa-gears"></i></div>
            <h4 class="feature-title">Performance Metrics</h4>
            <p class="feature-desc">Evaluate model accuracy details, precision matrices, and dynamically retrain classifiers on customized datasets.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Live Stats Banner
    st.markdown("""
    <div style="text-align: center; margin-top: 2rem; margin-bottom: 2rem;">
        <h3 style="margin-bottom: 1.5rem;"><i class="fa-solid fa-heartbeat" style="color:var(--cyber-teal);"></i> Sentinel Node Status</h3>
        <div class="stats-grid">
            <div class="glass-card" style="text-align:center;">
                <div class="metric-label">Spam Catch Rate</div>
                <div class="metric-value" style="color:var(--cyber-teal);">94.7%</div>
            </div>
            <div class="glass-card" style="text-align:center;">
                <div class="metric-label">Scan Latency</div>
                <div class="metric-value" style="color:var(--cyber-blue);">&lt; 0.05s</div>
            </div>
            <div class="glass-card" style="text-align:center;">
                <div class="metric-label">Security Engine</div>
                <div class="metric-value">Active</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

# --- 2. LOGIN PAGE ---
elif st.session_state.current_page == "login" and not st.session_state.logged_in:
    st.markdown("<div class='auth-wrapper'>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div class="auth-header">
            <div class="auth-logo"><i class="fa-solid fa-user-shield"></i></div>
            <h2>Console Login</h2>
            <p style="color:gray;">Access security console</p>
        </div>
        """, unsafe_allow_html=True)
        
        login_user = st.text_input("Agent Username", placeholder="Enter username", key="login_username_input")
        login_pass = st.text_input("Password", type="password", placeholder="Enter password", key="login_password_input")
        
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        
        if st.button("Log In", key="login_submit_btn"):
            if authenticate_user(login_user, login_pass):
                st.session_state.logged_in = True
                st.session_state.username = login_user
                st.session_state.current_page = "app"
                st.success("Access Granted. Initializing console...")
                st.rerun()
            else:
                st.error("Access Denied: Invalid credentials.")
        
        st.markdown("<div style='text-align: center; margin-top: 1rem;'>", unsafe_allow_html=True)
        if st.button("Need an account? Sign Up", key="login_goto_signup"):
            st.session_state.current_page = "signup"
            st.rerun()
        if st.button("← Back to Home", key="login_to_landing"):
            st.session_state.current_page = "landing"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("</div>", unsafe_allow_html=True)

# --- 3. SIGNUP PAGE ---
elif st.session_state.current_page == "signup" and not st.session_state.logged_in:
    st.markdown("<div class='auth-wrapper'>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div class="auth-header">
            <div class="auth-logo"><i class="fa-solid fa-key"></i></div>
            <h2>Agent Registration</h2>
            <p style="color:gray;">Establish console access</p>
        </div>
        """, unsafe_allow_html=True)
        
        reg_user = st.text_input("Choose Username", placeholder="Minimum 3 characters", key="signup_username_input")
        reg_pass = st.text_input("Create Password", type="password", placeholder="Minimum 6 characters", key="signup_password_input")
        reg_confirm = st.text_input("Confirm Password", type="password", placeholder="Repeat password", key="signup_confirm_input")
        
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        
        if st.button("Register Account", key="signup_submit_btn"):
            if reg_pass != reg_confirm:
                st.error("Error: Passwords do not match.")
            else:
                success, msg = register_user(reg_user, reg_pass)
                if success:
                    st.success(msg)
                    st.session_state.current_page = "login"
                    st.rerun()
                else:
                    st.error(msg)
        
        st.markdown("<div style='text-align: center; margin-top: 1rem;'>", unsafe_allow_html=True)
        if st.button("Already registered? Log In", key="signup_goto_login"):
            st.session_state.current_page = "login"
            st.rerun()
        if st.button("← Back to Home", key="signup_to_landing"):
            st.session_state.current_page = "landing"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("</div>", unsafe_allow_html=True)

# --- 4. SECURE OPERATIONS CONSOLE DASHBOARD ---
elif st.session_state.logged_in and st.session_state.current_page == "app":
    # Premium Enterprise Cybersecurity Navigation Bar
    st.markdown(
        f"""
        <div class='cyber-top-nav'>
            <div class='nav-logo-group'>
                <i class='fa-solid fa-shield-halved'></i>
                <span>GUARDIANMAIL AI</span>
                <span class='badge-enterprise'>Enterprise v1.0</span>
            </div>
            <div class='nav-actions-group'>
                <div class='nav-action-item' title='Active Security Notifications'>
                    <i class='fa-solid fa-bell'></i>
                    <span class='alert-badge'></span>
                </div>
                <div class='nav-action-item' title='Configuration Settings'>
                    <i class='fa-solid fa-sliders'></i>
                </div>
                <div class='nav-profile-menu'>
                    <span class='status-dot-active'></span>
                    <span>SECURE LOG: {st.session_state.username.upper()}</span>
                </div>
            </div>
        </div>
        """, 
        unsafe_allow_html=True
    )
    
    # Sidebar Setup
    st.sidebar.markdown(
        "<div style='text-align: center; padding: 1rem 0;'>"
        "<h2 style='margin: 0; color: var(--cyber-teal);'><i class='fa-solid fa-terminal'></i> GuardianMail</h2>"
        "<p style='color: gray; font-size: 0.9rem;'>Operations Command</p>"
        "</div>",
        unsafe_allow_html=True
    )
    st.sidebar.markdown("---")

    # Console Navigation
    st.sidebar.subheader("Security Navigation")
    menu_selection = st.sidebar.radio(
        "Operations:",
        [
            "🖥️ Command Center (Dashboard)",
            "📩 Single Email Predictor",
            "📊 Batch CSV Predictor",
            "⚙️ Model Dashboard & Retraining",
            "📜 Prediction History",
            "👤 User Profile",
            "🛠️ System Settings",
            "📋 Activity Logs"
        ],
        label_visibility="collapsed"
    )

    st.sidebar.markdown("---")

    # Global configurations in Sidebar
    st.sidebar.subheader("Classifier Engine")
    model_type_select = st.sidebar.selectbox(
        "Algorithm:",
        ["Naive Bayes (Default)", "Logistic Regression"],
        index=0
    )
    model_type = "nb" if "Naive Bayes" in model_type_select else "lr"

    threshold_slider = st.sidebar.slider(
        "Sensitivity (Spam Threshold):",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
        help="Higher threshold decreases spam flags. Lower threshold increases spam detection sensitivity."
    )

    st.sidebar.markdown("---")
    
    # Sidebar logout wrapper
    st.sidebar.markdown("<div class='logout-btn-wrapper'>", unsafe_allow_html=True)
    if st.sidebar.button("Logout 🚪", key="logout_session"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.current_page = "landing"
        st.rerun()
    st.sidebar.markdown("</div>", unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    st.sidebar.info(
        "**Secure Shield Active**: Token weighting computes log-likelihoods "
        "conditioned on the active vocabulary vectors."
    )

    # ----------------- APP TAB 0: COMMAND CENTER (DASHBOARD) -----------------
    if menu_selection == "🖥️ Command Center (Dashboard)":
        history_df = get_history()
        total_scans = len(history_df)
        if not history_df.empty:
            spam_count = len(history_df[history_df["Prediction"] == "Spam"])
            ham_count = len(history_df[history_df["Prediction"] == "Not Spam"])
            deflect_rate = (spam_count / total_scans * 100) if total_scans > 0 else 94.7
        else:
            spam_count = 0
            ham_count = 0
            deflect_rate = 94.7
            
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>Operations Command Center</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Real-time security analytics, model node status, and recent log events.</p>", unsafe_allow_html=True)
        
        st.markdown(
            f"""
            <div class='stats-grid'>
                <div class='cyber-dashboard-metric' style='--metric-color: var(--cyber-teal); --metric-bg: rgba(0, 212, 178, 0.08);'>
                    <div class='metric-icon-box'><i class='fa-solid fa-envelope-open-text'></i></div>
                    <div class='metric-content-box'>
                        <div class='metric-label'>Scans Checked</div>
                        <div class='metric-value'>{total_scans}</div>
                    </div>
                </div>
                <div class='cyber-dashboard-metric' style='--metric-color: var(--cyber-red); --metric-bg: rgba(255, 75, 75, 0.08);'>
                    <div class='metric-icon-box'><i class='fa-solid fa-shield-virus'></i></div>
                    <div class='metric-content-box'>
                        <div class='metric-label'>Threats Blocked</div>
                        <div class='metric-value'>{spam_count}</div>
                    </div>
                </div>
                <div class='cyber-dashboard-metric' style='--metric-color: var(--cyber-blue); --metric-bg: rgba(0, 124, 255, 0.08);'>
                    <div class='metric-icon-box'><i class='fa-solid fa-circle-check'></i></div>
                    <div class='metric-content-box'>
                        <div class='metric-label'>Safe Inboxes</div>
                        <div class='metric-value'>{ham_count}</div>
                    </div>
                </div>
                <div class='cyber-dashboard-metric' style='--metric-color: purple; --metric-bg: rgba(128, 0, 128, 0.08);'>
                    <div class='metric-icon-box'><i class='fa-solid fa-bolt'></i></div>
                    <div class='metric-content-box'>
                        <div class='metric-label'>Deflect Ratio</div>
                        <div class='metric-value'>{deflect_rate:.1f}%</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
        
        col_dash1, col_dash2 = st.columns([3, 2])
        
        with col_dash1:
            st.markdown("### Threat Classification Summary")
            
            col_sub1, col_sub2 = st.columns(2)
            
            with col_sub1:
                st.markdown(f"""
                <div class='glass-card'>
                    <h4 style='margin-top:0; color:var(--cyber-red);'><i class='fa-solid fa-triangle-exclamation'></i> High-Risk Targets</h4>
                    <p style='color:gray; font-size:0.9rem; margin-bottom:1.5rem;'>Phishing and malware vectors detected in incoming flows.</p>
                    <div style='display:flex; justify-content:space-between; align-items:baseline;'>
                        <span style='font-size:2rem; font-weight:700;'>{spam_count}</span>
                        <span style='color:var(--cyber-red); font-size:0.85rem; font-weight:600;'>FLAGGED</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
            with col_sub2:
                vocab_size = len(classifier.vectorizer.vocabulary_) if classifier and classifier.is_trained else 0
                st.markdown(f"""
                <div class='glass-card'>
                    <h4 style='margin-top:0; color:var(--cyber-teal);'><i class='fa-solid fa-database'></i> Database Signatures</h4>
                    <p style='color:gray; font-size:0.9rem; margin-bottom:1.5rem;'>Active vocabulary indexes registered in TF-IDF vectors.</p>
                    <div style='display:flex; justify-content:space-between; align-items:baseline;'>
                        <span style='font-size:2rem; font-weight:700;'>{vocab_size}</span>
                        <span style='color:var(--cyber-teal); font-size:0.85rem; font-weight:600;'>TOKENS</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
            st.markdown(f"""
            <div class='glass-card'>
                <h4 style='margin-top:0;'><i class='fa-solid fa-info-circle' style='color:var(--cyber-blue);'></i> Quick Operational Overview</h4>
                <p style='color:gray; font-size:0.92rem; line-height:1.6;'>The GuardianMail AI platform uses specialized <strong>TfidfVectorizer tokenization</strong> and <strong>Multinomial Naive Bayes classification</strong> to detect deceptive email flows. When threat scans are performed, the lexical cleaner filters out noise, analyzes links/capital ratios, and highlights suspicious words based on conditional probabilities. All events are registered persistently in the SQLite databases.</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col_dash2:
            st.markdown("### System Health Monitor")
            
            db_ok = os.path.exists("models/guardian_auth.db")
            model_ok = os.path.exists("models/spam_model.pkl")
            
            db_label = "Online" if db_ok else "Offline"
            db_health = 100 if db_ok else 0
            
            model_label = "Loaded" if model_ok else "Missing"
            model_health = 100 if model_ok else 0
            
            st.markdown(f"""
            <div class='glass-card'>
                <div class='health-bar-container'>
                    <div class='health-bar-label'>
                        <span>SQLite DB Connectivity</span>
                        <span style='color: var(--cyber-teal); font-weight:700;'>{db_label}</span>
                    </div>
                    <div class='health-bar-bg'>
                        <div class='health-bar-fill' style='--health-value: {db_health}%; --health-end: var(--cyber-teal);'></div>
                    </div>
                </div>
                
                <div class='health-bar-container'>
                    <div class='health-bar-label'>
                        <span>ML Model Pickle Node</span>
                        <span style='color: var(--cyber-teal); font-weight:700;'>{model_label}</span>
                    </div>
                    <div class='health-bar-bg'>
                        <div class='health-bar-fill' style='--health-value: {model_health}%; --health-end: var(--cyber-teal);'></div>
                    </div>
                </div>
                
                <div class='health-bar-container'>
                    <div class='health-bar-label'>
                        <span>Memory Allocation (Vocab)</span>
                        <span style='color: var(--cyber-blue); font-weight:700;'>{(vocab_size / 5000 * 100):.1f}%</span>
                    </div>
                    <div class='health-bar-bg'>
                        <div class='health-bar-fill' style='--health-value: {(vocab_size / 5000 * 100)}%; --health-end: var(--cyber-blue);'></div>
                    </div>
                </div>
                
                <div class='health-bar-container'>
                    <div class='health-bar-label'>
                        <span>Mock CPU Core Load</span>
                        <span style='color: var(--cyber-blue); font-weight:700;'>5.4%</span>
                    </div>
                    <div class='health-bar-bg'>
                        <div class='health-bar-fill' style='--health-value: 5%; --health-end: var(--cyber-blue);'></div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("### Recent Activity Logs")
            
            activity_html = []
            if not history_df.empty:
                recent_runs = history_df.head(5)
                for idx, row in recent_runs.iterrows():
                    timestamp = row["Timestamp"]
                    snippet = row["Email Snippet"]
                    prediction = row["Prediction"]
                    prob = row["Spam Probability"]
                    conf = row["Confidence"]
                    
                    color = "var(--cyber-red)" if prediction == "Spam" else "var(--cyber-teal)"
                    icon = "fa-shield-virus" if prediction == "Spam" else "fa-circle-check"
                    log_label = "Spam Blocked" if prediction == "Spam" else "Scan Safe"
                    
                    activity_html.append(f"""
                    <div class="timeline-item" style="--timeline-color: {color};">
                         <div class="timeline-time">{timestamp}</div>
                         <div class="timeline-title" style="color: {color}; font-size:0.88rem;">
                             <i class="fa-solid {icon}"></i> {log_label} ({conf})
                         </div>
                         <div class="timeline-desc" style="font-size:0.8rem;">"{snippet}"</div>
                    </div>
                    """)
            else:
                activity_html.append("""
                <div class="timeline-item" style="--timeline-color: var(--cyber-blue);">
                     <div class="timeline-time">SYSTEM</div>
                     <div class="timeline-title" style="color:var(--cyber-blue);"><i class="fa-solid fa-circle-info"></i> Log Session Initialized</div>
                     <div class="timeline-desc">Deflector active. No logs registered in session.</div>
                </div>
                """)
                
            st.markdown(
                f"""
                <div class='glass-card'>
                    <div class='timeline-container'>
                        {"".join(activity_html)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # ----------------- APP TAB 1: SINGLE EMAIL PREDICTOR -----------------
    elif menu_selection == "📩 Single Email Predictor":
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>Inbox Threat Inspector</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Scan incoming email structures, identify threat patterns, and highlight high-risk vocabulary.</p>", unsafe_allow_html=True)
        
        # Preset Templates
        presets = {
            "None": "",
            "🚨 Phishing Warning (Spam)": "Subject: SECURITY ALERT: Your PayPal account has been suspended! We detected suspicious activity from an unrecognized IP address. Click here to verify your identity immediately or your funds will be permanently frozen: http://paypal-secure-identity-login.com",
            "💸 Sweepstakes Winner (Spam)": "Subject: Congratulations! You won $10,000,000 in our Grand Promotion. Reply with your full name, banking details, and address to claim your cash award.",
            "💊 Marketing Pitch (Spam)": "Subject: Melt away belly fat instantly. Try our natural herbal pills today with an exclusive 80% discount! Limited quantity available, act now!",
            "📅 Meeting Invite (Not Spam)": "Hi Sarah, are you available for a quick sync today at 2 PM to discuss the new design assets for the client landing page? Let me know if that works.",
            "💻 GitHub Ticket (Not Spam)": "Subject: [GitHub] Issue #498 assigned to you. Fix the mobile responsive menu layout and verify on staging environment.",
            "📦 Shipping Confirmation (Not Spam)": "Subject: Order Confirmation #98234. Your purchase has been shipped and is on its way. Track your package using the link below."
        }
        
        selected_preset = st.selectbox("Quick Test Templates:", list(presets.keys()))
        preset_text = presets[selected_preset]
        
        # Input box
        email_input = st.text_area(
            "Email Body Content:", 
            value=preset_text,
            height=200, 
            placeholder="Paste or type email body..."
        )
        
        col_btn, _ = st.columns([1, 4])
        with col_btn:
            analyze_clicked = st.button("🛡️ Execute Security Scan")
            
        if email_input:
            if analyze_clicked or (selected_preset != "None" and email_input == preset_text):
                if classifier is None or not classifier.is_trained:
                    st.error("Model state invalid. Check dashboard.")
                else:
                    # Scan effect wrapper
                    st.markdown("<div class='laser-scanner-line'>", unsafe_allow_html=True)
                    with st.spinner("Executing lexical analysis and security rules..."):
                        # Get prediction
                        pred_res = classifier.predict(
                            email_input, 
                            model_type=model_type, 
                            threshold=threshold_slider
                        )
                        
                        # Log prediction to history
                        add_to_history(
                            email_input,
                            pred_res["prediction"],
                            pred_res["spam_probability"],
                            pred_res["confidence"],
                            model_type
                        )
                        
                        log_activity(
                            st.session_state.username, 
                            "Spam Scan", 
                            f"Single scan. Tag: {pred_res['prediction'].upper()} (Prob: {pred_res['spam_probability']:.2f}, Engine: {model_type})"
                        )
                        
                        # Compute stats
                        stats = get_email_stats(email_input)
                        st.markdown("</div>", unsafe_allow_html=True) # End laser scanner
                        
                        # Display Results
                        st.markdown("### Threat Assessment Report")
                        
                        col1, col2 = st.columns([2, 3])
                        
                        with col1:
                            # Glowing Badge
                            if pred_res["prediction"] == "Spam":
                                st.markdown(
                                    f"<div style='text-align: center;'>"
                                    f"<span class='prediction-badge badge-spam'><i class='fa-solid fa-triangle-exclamation'></i> THREAT INBOUND: SPAM</span>"
                                    f"</div>", 
                                    unsafe_allow_html=True
                                )
                            else:
                                st.markdown(
                                    f"<div style='text-align: center;'>"
                                    f"<span class='prediction-badge badge-ham'><i class='fa-solid fa-circle-check'></i> INBOX SAFE (HAM)</span>"
                                    f"</div>", 
                                    unsafe_allow_html=True
                                )
                            
                            # Gauge Chart
                            fig = go.Figure(go.Indicator(
                                mode = "gauge+number",
                                value = pred_res["spam_probability"] * 100,
                                domain = {'x': [0, 1], 'y': [0, 1]},
                                title = {'text': "Threat Level %", 'font': {'size': 18, 'family': 'Space Grotesk'}},
                                gauge = {
                                    'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "gray"},
                                    'bar': {'color': "#FF4B4B" if pred_res["prediction"] == "Spam" else "#00D4B2"},
                                    'bgcolor': "rgba(128, 128, 128, 0.1)",
                                    'borderwidth': 2,
                                    'bordercolor': "gray",
                                    'steps': [
                                        {'range': [0, threshold_slider * 100], 'color': 'rgba(0, 212, 178, 0.1)'},
                                        {'range': [threshold_slider * 100, 100], 'color': 'rgba(255, 75, 75, 0.1)'}
                                    ],
                                    'threshold': {
                                        'line': {'color': "orange", 'width': 4},
                                        'thickness': 0.75,
                                        'value': threshold_slider * 100
                                    }
                                }
                            ))
                            
                            fig.update_layout(
                                height=250, 
                                margin=dict(l=20, r=20, t=40, b=20),
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                font={'color': 'gray'}
                            )
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # Confidence display
                            st.markdown(
                                f"<div class='glass-card' style='text-align: center; padding: 1rem;'>"
                                f"<div class='metric-label'>Threat Confidence</div>"
                                f"<div class='metric-value'>{pred_res['confidence']*100:.1f}%</div>"
                                f"<div style='font-size:0.85rem; color:gray; margin-top:0.3rem;'>"
                                f"Sensitivity: {threshold_slider:.2f} | Engine: {model_type_select}</div>"
                                f"</div>",
                                unsafe_allow_html=True
                            )
                            
                        with col2:
                            st.markdown("#### High-Risk Key Terms Highlight")
                            st.caption("Lexical vectors color mapping based on probability weights.")
                            
                            # Legend
                            st.markdown(
                                "<div style='display: flex; gap: 1rem; margin-bottom: 0.8rem; font-size: 0.85rem; font-weight:600;'>"
                                "<span>Legend:</span>"
                                "<span><span style='background-color: rgba(255, 75, 75, 0.2); border-bottom: 2px solid #FF4B4B; padding: 1px 4px; border-radius: 4px; color:#FF4B4B;'>Suspicious Spam Indicator</span></span>"
                                "<span><span style='background-color: rgba(0, 212, 178, 0.2); border-bottom: 2px solid #00D4B2; padding: 1px 4px; border-radius: 4px; color:#00D4B2;'>Safe Ham Indicator</span></span>"
                                "</div>",
                                unsafe_allow_html=True
                            )
                            
                            # Highlight words
                            highlighted_html = highlight_suspicious_words(
                                email_input, 
                                classifier.word_weights[model_type],
                                threshold=0.60
                            )
                            
                            st.markdown(
                                f"<div class='highlighted-box'>{highlighted_html}</div>", 
                                unsafe_allow_html=True
                            )
                        
                        # Structural Stats Grid
                        st.markdown("#### Structural Threat Profiling")
                        st.markdown(
                            f"""
                            <div class='stats-grid'>
                                <div class='glass-card' style='padding:1rem; text-align:center;'>
                                    <div class='metric-label'>Word Count</div>
                                    <div class='metric-value'>{stats['word_count']}</div>
                                </div>
                                <div class='glass-card' style='padding:1rem; text-align:center;'>
                                    <div class='metric-label'>Char Count</div>
                                    <div class='metric-value'>{stats['char_count']}</div>
                                </div>
                                <div class='glass-card' style='padding:1rem; text-align:center;'>
                                    <div class='metric-label'>Links Found</div>
                                    <div class='metric-value' style="color: {'#FF4B4B' if stats['link_count'] > 2 else 'var(--text-color)'}">{stats['link_count']}</div>
                                </div>
                                <div class='glass-card' style='padding:1rem; text-align:center;'>
                                    <div class='metric-label'>ALL CAPS Pct</div>
                                    <div class='metric-value' style="color: {'#FF4B4B' if stats['uppercase_pct'] > 30 else 'var(--text-color)'}">{stats['uppercase_pct']}%</div>
                                </div>
                                <div class='glass-card' style='padding:1rem; text-align:center;'>
                                    <div class='metric-label'>Exclamations</div>
                                    <div class='metric-value' style="color: {'#FF4B4B' if stats['exclamation_count'] > 3 else 'var(--text-color)'}">{stats['exclamation_count']}</div>
                                </div>
                                <div class='glass-card' style='padding:1rem; text-align:center;'>
                                    <div class='metric-label'>Currency Signs</div>
                                    <div class='metric-value' style="color: {'#FF4B4B' if stats['currency_count'] > 1 else 'var(--text-color)'}">{stats['currency_count']}</div>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

    # ----------------- APP TAB 2: BATCH CSV PREDICTOR -----------------
    elif menu_selection == "📊 Batch CSV Predictor":
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>Bulk Threat Auditing</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Process large batch CSV email text pools, evaluate threat spreads, and export prediction sheets.</p>", unsafe_allow_html=True)
        
        st.markdown("#### Step 1: Upload Scan File (CSV)")
        uploaded_file = st.file_uploader("Upload CSV", type=["csv"], key="batch_csv_uploader")
        
        if uploaded_file is not None:
            try:
                df_uploaded = pd.read_csv(uploaded_file)
                st.success("CSV file successfully loaded into console memory.")
                
                st.markdown("#### Step 2: Audit Configurations")
                col_sel1, col_sel2 = st.columns(2)
                
                with col_sel1:
                    text_column = st.selectbox(
                        "Target Email Column:",
                        df_uploaded.columns
                    )
                with col_sel2:
                    preview_rows = st.slider("Preview Limit:", min_value=3, max_value=20, value=5)
                    
                st.markdown("##### Selected File Preview")
                st.dataframe(df_uploaded.head(preview_rows), use_container_width=True)
                
                st.markdown("#### Step 3: Run Audit Engine")
                run_batch = st.button("🚀 Process Batch Security Audit")
                
                if run_batch:
                    if classifier is None or not classifier.is_trained:
                        st.error("Classifier state invalid.")
                    else:
                        with st.spinner("Auditing email batch..."):
                            texts = df_uploaded[text_column].astype(str).tolist()
                            predictions = []
                            probabilities = []
                            confidences = []
                            
                            prog_bar = st.progress(0)
                            total_texts = len(texts)
                            
                            for idx, text in enumerate(texts):
                                res = classifier.predict(text, model_type=model_type, threshold=threshold_slider)
                                predictions.append(res["prediction"])
                                probabilities.append(res["spam_probability"])
                                confidences.append(res["confidence"])
                                prog_bar.progress(int((idx + 1) / total_texts * 100))
                                
                            # Create result dataframe
                            df_res = df_uploaded.copy()
                            df_res["Predicted Label"] = predictions
                            df_res["Spam Probability"] = probabilities
                            df_res["Confidence"] = confidences
                            
                            st.success(f"Security audit completed for {total_texts} rows.")
                            
                            log_activity(
                                st.session_state.username, 
                                "Spam Scan", 
                                f"Batch scan run. Processed {total_texts} inboxes (Spam: {spam_count}, Safe: {ham_count})."
                            )
                            
                            # --- Audit Dashboard ---
                            st.markdown("### Batch Security Report Summary")
                            
                            spam_count = predictions.count("Spam")
                            ham_count = predictions.count("Not Spam")
                            spam_pct = (spam_count / total_texts) * 100
                            avg_conf = np.mean(confidences) * 100
                            
                            # KPI Cards
                            st.markdown(
                                f"""
                                <div class='stats-grid'>
                                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                                        <div class='metric-label'>Audited Inboxes</div>
                                        <div class='metric-value'>{total_texts}</div>
                                    </div>
                                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                                        <div class='metric-label'>Spam Caught</div>
                                        <div class='metric-value' style='color:#FF4B4B;'>{spam_count}</div>
                                    </div>
                                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                                        <div class='metric-label'>Safe E-mails</div>
                                        <div class='metric-value' style='color:#00D4B2;'>{ham_count}</div>
                                    </div>
                                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                                        <div class='metric-label'>Threat Spread %</div>
                                        <div class='metric-value'>{spam_pct:.1f}%</div>
                                    </div>
                                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                                        <div class='metric-label'>Average Confidence</div>
                                        <div class='metric-value'>{avg_conf:.1f}%</div>
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
                            
                            col_chart1, col_chart2 = st.columns(2)
                            
                            with col_chart1:
                                fig_pie = px.pie(
                                    names=["Safe (Ham)", "Spam"],
                                    values=[ham_count, spam_count],
                                    color=["Safe (Ham)", "Spam"],
                                    color_discrete_map={"Safe (Ham)": "#00D4B2", "Spam": "#FF4B4B"},
                                    title="Audit Threat Spread Breakdown"
                                )
                                fig_pie.update_layout(
                                    paper_bgcolor='rgba(0,0,0,0)',
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    font={'color': 'gray'}
                                )
                                st.plotly_chart(fig_pie, use_container_width=True)
                                
                            with col_chart2:
                                fig_dist = px.histogram(
                                    df_res,
                                    x="Spam Probability",
                                    color="Predicted Label",
                                    color_discrete_map={"Not Spam": "#00D4B2", "Spam": "#FF4B4B"},
                                    nbins=20,
                                    title="Probability Threat Density Map"
                                )
                                fig_dist.update_layout(
                                    paper_bgcolor='rgba(0,0,0,0)',
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    font={'color': 'gray'},
                                    xaxis_title="Probability score",
                                    yaxis_title="Message Count"
                                )
                                st.plotly_chart(fig_dist, use_container_width=True)
                                
                            # Download Report CSV
                            st.markdown("#### Step 4: Export Scan Logs")
                            csv_output = df_res.to_csv(index=False)
                            st.download_button(
                                label="📥 Export Complete Audit CSV",
                                data=csv_output,
                                file_name=f"guardian_audit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv",
                                on_click=lambda: log_activity(st.session_state.username, "Download", f"Exported batch scan report CSV with {total_texts} rows.")
                            )
                            
                            st.markdown("##### Detailed Labeled Audit Table")
                            st.dataframe(df_res, use_container_width=True)
                            
            except Exception as e:
                st.error(f"Error reading uploaded dataset: {str(e)}")
        else:
            # Download Template
            st.markdown("---")
            st.markdown("##### Download Sample Template to Test Batch Audit:")
            if os.path.exists(DATASET_PATH):
                df_template = pd.read_csv(DATASET_PATH)
                df_template_clean = df_template[['text']].rename(columns={'text': 'Email Content'})
                csv_template = df_template_clean.head(15).to_csv(index=False)
                st.download_button(
                    label="📥 Download Sample Emails Template",
                    data=csv_template,
                    file_name="guardian_emails_template.csv",
                    mime="text/csv"
                )

    # ----------------- APP TAB 3: MODEL PERFORMANCE & RETRAINING -----------------
    elif menu_selection == "⚙️ Model Dashboard & Retraining":
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>Model Operations & Performance</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Track F1 validation levels, evaluate confusion matrix clusters, and retrain ML models.</p>", unsafe_allow_html=True)
        
        if classifier is None or not classifier.is_trained:
            st.warning("Classifier state invalid.")
        else:
            eval_model_select = st.selectbox(
                "Select active evaluator engine:",
                ["Naive Bayes (NB)", "Logistic Regression (LR)"]
            )
            eval_key = "nb" if "Naive Bayes" in eval_model_select else "lr"
            metrics = classifier.metrics[eval_key]
            
            # Grid of stats
            st.markdown(
                f"""
                <div class='stats-grid'>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>Accuracy Score</div>
                        <div class='metric-value' style='color:var(--cyber-teal);'>{metrics['accuracy']*100:.1f}%</div>
                    </div>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>Precision Score</div>
                        <div class='metric-value'>{metrics['precision']*100:.1f}%</div>
                    </div>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>Recall Score</div>
                        <div class='metric-value'>{metrics['recall']*100:.1f}%</div>
                    </div>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>F1 Threat Index</div>
                        <div class='metric-value'>{metrics['f1']*100:.1f}%</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            col_eval1, col_eval2 = st.columns(2)
            
            with col_eval1:
                # Confusion Matrix Plotly heatmap
                cm = metrics["confusion_matrix"]
                tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]
                
                cm_data = [[tn, fp], [fn, tp]]
                fig_cm = px.imshow(
                    cm_data,
                    labels=dict(x="Predicted Class", y="Actual Class", color="Count"),
                    x=["Not Spam", "Spam"],
                    y=["Not Spam", "Spam"],
                    color_continuous_scale="Viridis",
                    text_auto=True,
                    title="Console Confusion Matrix Heatmap"
                )
                fig_cm.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font={'color': 'gray'}
                )
                st.plotly_chart(fig_cm, use_container_width=True)
                
                st.caption(
                    f"**Cluster Analysis:** True Negatives: **{tn}** | "
                    f"False Positives: **{fp}** (Mistaken flags) | "
                    f"False Negatives: **{fn}** (Missed threats) | "
                    f"True Positives: **{tp}** (Caught spam)."
                )
                
            with col_eval2:
                # Top Features
                top_features = classifier.get_top_features(model_type=eval_key, top_n=15)
                df_features = pd.DataFrame(top_features, columns=["Word", "Spamminess Weight"])
                
                fig_feat = px.bar(
                    df_features.sort_values(by="Spamminess Weight", ascending=True),
                    x="Spamminess Weight",
                    y="Word",
                    orientation='h',
                    title="Top 15 Threat-Indicative Tokens",
                    color="Spamminess Weight",
                    color_continuous_scale="Reds"
                )
                fig_feat.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font={'color': 'gray'},
                    xaxis_title="Conditional Weight P(Spam|Word)"
                )
                st.plotly_chart(fig_feat, use_container_width=True)

        # Retraining
        st.markdown("---")
        st.markdown("### Retrain Security Engines")
        st.info(
            "Upload customized labeled message logs to overwrite the parameters of the active engines. "
            "CSV requires a text body column and a label status column ('spam' or 'ham')."
        )
        
        retrain_file = st.file_uploader("Upload Retraining Dataset (CSV)", type=["csv"], key="dashboard_retrain_uploader")
        
        if retrain_file is not None:
            try:
                df_train = pd.read_csv(retrain_file)
                st.success("Retrain log loaded successfully.")
                
                col_rt1, col_rt2 = st.columns(2)
                with col_rt1:
                    text_col_rt = st.selectbox("Select Text Column:", df_train.columns, index=0, key="rt_text_col")
                with col_rt2:
                    label_col_rt = st.selectbox("Select Label Column:", df_train.columns, index=min(1, len(df_train.columns)-1), key="rt_label_col")
                
                try:
                    counts = df_train[label_col_rt].value_counts()
                    st.write("Class spreads:")
                    st.write(counts)
                except Exception:
                    pass
                    
                trigger_train = st.button("⚙️ Retrain Classifier Models", key="rt_execute_btn")
                
                if trigger_train:
                    with st.spinner("Rebuilding vocabulary arrays and training classifiers..."):
                        df_formatted = df_train[[text_col_rt, label_col_rt]].copy()
                        df_formatted.columns = ['text', 'label']
                        
                        labels_set = set(df_formatted['label'].str.lower().unique())
                        if not any(x in labels_set for x in ['spam', 'ham', 1, 0]):
                            st.error("Error: Labels must map to spam/ham strings or binary 1/0.")
                        else:
                            new_classifier = SpamClassifierModel()
                            new_classifier.train(df_formatted)
                            new_classifier.save(MODEL_PATH)
                            
                            st.session_state.reload_model_counter += 1
                            st.success("Security engines successfully retrained and cached!")
                            
                            log_activity(
                                st.session_state.username, 
                                "Model Retrain", 
                                f"Retrained ML classifier model node with custom CSV: {len(df_formatted)} rows."
                            )
                            st.rerun()
            except Exception as e:
                st.error(f"Failed to process retrain dataset: {str(e)}")

    # ----------------- APP TAB 4: PREDICTION HISTORY LOGS -----------------
    elif menu_selection == "📜 Prediction History":
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>Console Threat Logs</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Audit prediction histories and inspect individual logs recorded in this session.</p>", unsafe_allow_html=True)
        
        history_df = get_history()
        
        if history_df.empty:
            st.info("No threat logs recorded yet. Go to threat inspector to test incoming streams.")
        else:
            col_hist1, col_hist2 = st.columns([1, 4])
            
            with col_hist1:
                if st.button("🗑️ Wipe Console History Logs", help="Deletes the local history log file"):
                    try:
                        clear_history()
                        st.success("Wipe complete.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed: {str(e)}")
            with col_hist2:
                csv_hist = history_df.to_csv(index=False)
                st.download_button(
                    label="📥 Export Full History Log (CSV)",
                    data=csv_hist,
                    file_name=f"guardian_history_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
                
            st.markdown("##### Security Log Entries Table")
            display_cols = ["Timestamp", "Email Snippet", "Model", "Spam Probability", "Prediction", "Confidence"]
            st.dataframe(history_df[display_cols], use_container_width=True)
            
            st.markdown("##### Detailed Log Inspector")
            log_index = st.selectbox("Select Log ID to inspect:", range(len(history_df)))
            selected_log = history_df.iloc[log_index]
            
            st.markdown(
                f"<div class='glass-card'>"
                f"<strong>Audit Timestamp:</strong> {selected_log['Timestamp']}<br>"
                f"<strong>Detector Model:</strong> {selected_log['Model']}<br>"
                f"<strong>Assessed Tag:</strong> {selected_log['Prediction']} | "
                f"<strong>Assessed Probability:</strong> {selected_log['Spam Probability']} | "
                f"<strong>Engine Confidence:</strong> {selected_log['Confidence']}<br><br>"
                f"<strong>Message Log Text:</strong><br>"
                f"<div style='background-color:var(--background-color); border:1px solid rgba(128,128,128,0.1); padding:1rem; border-radius:8px; white-space:pre-wrap; margin-top:0.5rem;'>"
                f"{selected_log['Full Text']}"
                f"</div>"
                f"</div>",
                unsafe_allow_html=True
            )

    # ----------------- APP TAB 5: USER PROFILE -----------------
    elif menu_selection == "👤 User Profile":
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>Agent Operations Profile</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Verify active agent credentials, audit session logs, and perform security code updates.</p>", unsafe_allow_html=True)
        
        user_info = get_user_info(st.session_state.username)
        prof_name = user_info.get("name", "Security Agent")
        prof_email = user_info.get("email", "agent@guardianmail.ai")
        prof_created = user_info.get("created_at", "N/A")
        prof_last_login = user_info.get("last_login", "N/A")
        
        col_prof1, col_prof2 = st.columns([3, 2])
        
        with col_prof1:
            st.markdown(f"""
            <div class='glass-card' style='margin-bottom:1.5rem;'>
                <div style='display:flex; align-items:center; gap:1.5rem; padding:0.5rem 0;'>
                    <div style="width:75px; height:75px; border-radius:50%; background:rgba(0, 212, 178, 0.1); border:2px solid var(--cyber-teal); display:flex; align-items:center; justify-content:center; font-size:2.2rem; color:var(--cyber-teal); box-shadow:0 0 15px var(--cyber-glow-teal);">
                        <i class="fa-solid fa-user-shield"></i>
                    </div>
                    <div>
                        <h3 style='margin:0; font-size:1.4rem;'>{prof_name}</h3>
                        <p style='color:gray; font-size:0.9rem; margin:3px 0 0 0;'>Command Operations Officer</p>
                    </div>
                </div>
                <div style='display:flex; flex-direction:column; gap:0.8rem; margin-top:1.5rem; border-top:1px solid rgba(128,128,128,0.1); padding-top:1rem; font-size:0.9rem;'>
                    <div><strong>Agent Identity Code:</strong> <span style='color:var(--cyber-teal); font-weight:600;'>{st.session_state.username.upper()}</span></div>
                    <div><strong>Operational E-mail:</strong> {prof_email}</div>
                    <div><strong>System Enlistment Time:</strong> {prof_created}</div>
                    <div><strong>Last Login Timestamp:</strong> {prof_last_login if prof_last_login else 'Current Session'}</div>
                    <div><strong>Clearance Verification:</strong> <span class='status-dot-active' style='display:inline-block; vertical-align:middle; margin-right:5px;'></span> SECURED TERMINAL LINK</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Edit Profile details form
            st.markdown("### Update Profile Credentials")
            with st.form("edit_profile_form"):
                new_name = st.text_input("Full Display Name:", value=prof_name)
                new_email = st.text_input("Operational E-mail Address:", value=prof_email)
                save_profile_btn = st.form_submit_button("💾 Save Profile Updates")
                
                if save_profile_btn:
                    success, msg = update_profile_info(st.session_state.username, new_name, new_email)
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                        
            # Delete account console
            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
            st.markdown("### ⚠️ Account Destruction Protocol")
            st.markdown(
                "<div class='glass-card' style='border:1px solid var(--cyber-red);'>"
                "<h4 style='color:var(--cyber-red); margin-top:0;'><i class='fa-solid fa-triangle-exclamation'></i> Critical Danger Alert</h4>"
                "<p style='color:gray; font-size:0.9rem; line-height:1.5;'>Wiping your agent account will permanently delete your login credentials from the SQLite user tables and purge all corresponding command activity logs. This transaction cannot be aborted once executed.</p>"
                "</div>",
                unsafe_allow_html=True
            )
            
            destruct_confirm = st.checkbox("I verify that I want to delete my account and permanently wipe all my data logs.")
            destruct_btn = st.button("🔴 Initiate Self-Destruct & Exit Console")
            
            if destruct_btn:
                if destruct_confirm:
                    success, msg = delete_user_account(st.session_state.username)
                    if success:
                        st.toast("Security log: Account successfully destructed. Disconnecting link.")
                        st.session_state.logged_in = False
                        st.session_state.username = ""
                        st.session_state.current_page = "landing"
                        st.rerun()
                    else:
                        st.error(f"Destruction failed: {msg}")
                else:
                    st.warning("Action Blocked: Please check the verification checkbox first.")
            
        with col_prof2:
            st.markdown("### Update Console Security Code")
            st.caption("All security code updates enforce active cryptographic validation guidelines.")
            
            with st.form("change_password_form"):
                old_pwd = st.text_input("Current Security Code (Password):", type="password", placeholder="Enter current password")
                new_pwd = st.text_input("New Security Code (Password):", type="password", placeholder="Minimum 8 characters")
                confirm_pwd = st.text_input("Confirm New Security Code:", type="password", placeholder="Repeat new password")
                
                st.markdown("<div style='font-size:0.8rem; color:gray; margin-top:0.5rem;'><strong>Password Guidelines:</strong> Minimum 8 characters, including at least one uppercase, lowercase, number, and special character.</div>", unsafe_allow_html=True)
                
                change_pwd_btn = st.form_submit_button("🔒 Apply Security Code Update")
                
                if change_pwd_btn:
                    if new_pwd != confirm_pwd:
                        st.error("Access Refused: New security codes do not match.")
                    else:
                        success, msg = change_password(st.session_state.username, old_pwd, new_pwd)
                        if success:
                            st.success(msg)
                        else:
                            st.error(f"Access Refused: {msg}")

    # ----------------- APP TAB 6: SYSTEM SETTINGS -----------------
    elif menu_selection == "🛠️ System Settings":
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>Console Configuration Panel</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Customize your interface themes, configure operational notification triggers, and set interface localization parameters.</p>", unsafe_allow_html=True)
        
        col_set1, col_set2 = st.columns([3, 2])
        
        with col_set1:
            st.markdown("### Interface & Theme Adjustments")
            with st.form("settings_form"):
                theme_options = ["Teal", "Blue", "Cyan", "Red", "Purple"]
                current_theme_idx = theme_options.index(st.session_state.settings_theme) if st.session_state.settings_theme in theme_options else 0
                selected_theme = st.selectbox("Interface Highlight Theme Color:", theme_options, index=current_theme_idx)
                
                mode_options = ["Dark Mode", "Light Mode (Standard)"]
                current_mode_idx = mode_options.index(st.session_state.settings_mode) if st.session_state.settings_mode in mode_options else 0
                selected_mode = st.selectbox("Console Contrast Mode:", mode_options, index=current_mode_idx)
                
                st.markdown("---")
                st.markdown("### Operational Notification Alerts")
                notif_email = st.checkbox("Email Alert Warnings: dispatch critical reports directly to my inbox.", value=st.session_state.settings_notify_email)
                notif_sound = st.checkbox("Sound Simulation: trigger neon console alerts on high-threat detections.", value=st.session_state.settings_notify_sound)
                
                st.markdown("---")
                st.markdown("### Interface Localization")
                lang_options = ["English", "Spanish", "French", "German"]
                current_lang_idx = lang_options.index(st.session_state.settings_lang) if st.session_state.settings_lang in lang_options else 0
                selected_lang = st.selectbox("Select System Language:", lang_options, index=current_lang_idx)
                
                save_settings_btn = st.form_submit_button("⚙️ Save Console Settings")
                
                if save_settings_btn:
                    # Update session values
                    st.session_state.settings_theme = selected_theme
                    st.session_state.settings_mode = selected_mode
                    st.session_state.settings_notify_email = notif_email
                    st.session_state.settings_notify_sound = notif_sound
                    st.session_state.settings_lang = selected_lang
                    
                    log_activity(
                        st.session_state.username, 
                        "Account Change", 
                        f"Updated Settings: Theme={selected_theme}, Mode={selected_mode}, Lang={selected_lang}"
                    )
                    
                    st.success("Console settings saved successfully! Applying styling parameters...")
                    st.rerun()
                    
        with col_set2:
            st.markdown("### Current System Config")
            st.markdown(f"""
            <div class='glass-card'>
                <h4 style='margin-top:0;'><i class='fa-solid fa-sliders' style='color:var(--cyber-blue);'></i> Active Configuration Info</h4>
                <div style='display:flex; flex-direction:column; gap:0.6rem; font-size:0.88rem; margin-top:1rem;'>
                    <div><strong>Highlight color:</strong> <span style='color:var(--cyber-teal);'>{st.session_state.settings_theme}</span></div>
                    <div><strong>Contrast Layout:</strong> {st.session_state.settings_mode}</div>
                    <div><strong>Email Alerts:</strong> {"ACTIVE" if st.session_state.settings_notify_email else "MUTED"}</div>
                    <div><strong>Sound Alerts:</strong> {"ACTIVE" if st.session_state.settings_notify_sound else "MUTED"}</div>
                    <div><strong>Active Language:</strong> {st.session_state.settings_lang}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ----------------- APP TAB 7: ACTIVITY LOGS -----------------
    elif menu_selection == "📋 Activity Logs":
        st.markdown("<h2 style='margin-bottom: 0.5rem;'>System Activity Logs</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: gray; margin-bottom: 2rem;'>Review detailed history of database transactions, login sequences, scanning events, and download triggers.</p>", unsafe_allow_html=True)
        
        logs_list = get_activity_logs(st.session_state.username)
        
        if not logs_list:
            st.info("No activity records registered in the database for this session.")
        else:
            # Stats Boxes
            total_logs = len(logs_list)
            logins_count = sum(1 for item in logs_list if item["Action"] in ["Login", "Signup"])
            scans_count = sum(1 for item in logs_list if item["Action"] == "Spam Scan")
            downloads_count = sum(1 for item in logs_list if item["Action"] == "Download")
            
            st.markdown(
                f"""
                <div class='stats-grid' style='margin-bottom:2rem;'>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>Total Actions Logged</div>
                        <div class='metric-value'>{total_logs}</div>
                    </div>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>Login/Signup Events</div>
                        <div class='metric-value' style='color:var(--cyber-teal);'>{logins_count}</div>
                    </div>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>Spam Scan Runs</div>
                        <div class='metric-value' style='color:var(--cyber-blue);'>{scans_count}</div>
                    </div>
                    <div class='glass-card' style='padding:1rem; text-align:center;'>
                        <div class='metric-label'>Reports Downloaded</div>
                        <div class='metric-value' style='color:purple;'>{downloads_count}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Interactive Filter
            df_logs = pd.DataFrame(logs_list)
            
            action_categories = list(df_logs["Action"].unique())
            selected_categories = st.multiselect("Filter Activity Type:", action_categories, default=action_categories)
            
            df_logs_filtered = df_logs[df_logs["Action"].isin(selected_categories)]
            
            st.markdown("### Operational Activity Log Grid")
            st.dataframe(df_logs_filtered, use_container_width=True)
            
            # Clear Logs option (just wipes logs from table)
            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
            if st.button("🗑️ Wipe Activity Logs"):
                conn = sqlite3.connect("models/guardian_auth.db")
                cursor = conn.cursor()
                cursor.execute("DELETE FROM activity_logs WHERE username = ?", (st.session_state.username,))
                conn.commit()
                conn.close()
                log_activity(st.session_state.username, "Account Change", "Activity history console wiped manually.")
                st.success("Activity logs cleared!")
                st.rerun()
