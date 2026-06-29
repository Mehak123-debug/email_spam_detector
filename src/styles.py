import streamlit as st

def inject_custom_styles():
    """
    Injects custom CSS to build a premium, mobile-responsive enterprise cybersecurity operations console.
    Features: Top navigation bar, glassmorphism dashboard cards, health progress bars,
    recent activity timeline feed, hover transitions, and dark/light adaptive styling variables.
    """
    css = """
    <!-- FontAwesome Premium Icon library -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    
    <!-- Premium Fonts -->
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    
    <style>
        /* Import premium typography */
        html, body, [class*="css"], .stMarkdown {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        
        h1, h2, h3, h4, h5, h6, .cyber-font {
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 700;
            letter-spacing: -0.02em;
        }

        /* ------------------ Cybersecurity Color Scheme ------------------ */
        :root {
            --cyber-teal: #00D4B2;
            --cyber-red: #FF4B4B;
            --cyber-blue: #007CFF;
            --cyber-dark-bg: #0A192F;
            --cyber-card-dark: rgba(16, 33, 65, 0.65);
            --cyber-glow-teal: rgba(0, 212, 178, 0.25);
            --cyber-glow-red: rgba(255, 75, 75, 0.25);
            --cyber-glow-blue: rgba(0, 124, 255, 0.25);
        }

        /* ------------------ Premium Landing Page UI ------------------ */
        .landing-container {
            padding: 2rem 1rem;
            max-width: 1200px;
            margin: 0 auto;
            animation: fadeIn 0.8s ease-out;
        }
        
        .landing-navbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 2rem;
            background: rgba(20, 20, 35, 0.4);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(128, 128, 128, 0.15);
            border-radius: 12px;
            margin-bottom: 3rem;
        }
        
        .landing-brand {
            font-size: 1.4rem;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: var(--text-color);
        }
        
        .landing-brand i {
            color: var(--cyber-teal);
            filter: drop-shadow(0 0 5px var(--cyber-teal));
        }

        .landing-hero {
            text-align: center;
            margin-bottom: 4rem;
        }
        
        .landing-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            background: rgba(0, 212, 178, 0.1);
            border: 1px solid var(--cyber-teal);
            color: var(--cyber-teal);
            padding: 0.4rem 1rem;
            border-radius: 50px;
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 1.5rem;
            animation: pulse-glow-teal 2.5s infinite;
        }
        
        .landing-title {
            font-size: 3.5rem;
            line-height: 1.1;
            background: linear-gradient(120deg, #00D4B2 0%, #007CFF 50%, #FF4B4B 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 1rem;
        }
        
        .landing-subtitle {
            font-size: 1.25rem;
            color: gray;
            max-width: 700px;
            margin: 0 auto 2.5rem auto;
            line-height: 1.6;
        }
        
        .landing-cta-btn {
            display: inline-block;
            background: linear-gradient(135deg, var(--cyber-teal) 0%, var(--cyber-blue) 100%);
            color: white !important;
            padding: 0.85rem 2.5rem;
            font-size: 1.1rem;
            font-weight: 600;
            border-radius: 8px;
            text-decoration: none;
            box-shadow: 0 8px 25px rgba(0, 212, 178, 0.25);
            transition: all 0.3s ease;
            border: none;
        }
        
        .landing-cta-btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 30px rgba(0, 212, 178, 0.4);
        }
        
        .features-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 2rem;
            margin-top: 2rem;
            margin-bottom: 4rem;
        }
        
        .feature-card {
            background: var(--secondary-background-color);
            border: 1px solid rgba(128, 128, 128, 0.15);
            border-radius: 16px;
            padding: 2rem;
            text-align: left;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }
        
        .feature-card:hover {
            transform: translateY(-5px);
            border-color: var(--cyber-teal);
            box-shadow: 0 8px 30px rgba(0, 212, 178, 0.08);
        }
        
        .feature-icon-wrapper {
            width: 50px;
            height: 50px;
            border-radius: 12px;
            background: rgba(0, 212, 178, 0.1);
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 1.5rem;
            font-size: 1.3rem;
            color: var(--cyber-teal);
        }

        .feature-card:hover .feature-icon-wrapper {
            background: var(--cyber-teal);
            color: white;
            box-shadow: 0 0 15px var(--cyber-teal);
        }

        .feature-title {
            font-size: 1.2rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
        }
        
        .feature-desc {
            color: gray;
            font-size: 0.92rem;
            line-height: 1.5;
        }

        /* ------------------ Login / Signup UI Card ------------------ */
        .auth-wrapper {
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 70vh;
            padding: 1rem;
        }
        
        .auth-card {
            background: var(--secondary-background-color);
            border: 1px solid rgba(128, 128, 128, 0.15);
            border-radius: 20px;
            padding: 2.5rem;
            width: 100%;
            max-width: 420px;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
            animation: fadeIn 0.6s ease-out;
            position: relative;
        }
        
        .auth-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 5px;
            background: linear-gradient(90deg, var(--cyber-teal), var(--cyber-blue));
            border-radius: 20px 20px 0 0;
        }
        
        .auth-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        
        .auth-logo {
            font-size: 2.5rem;
            color: var(--cyber-teal);
            margin-bottom: 0.5rem;
            filter: drop-shadow(0 0 8px var(--cyber-glow-teal));
        }

        /* ------------------ Enterprise Navigation Bar ------------------ */
        .cyber-top-nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.75rem 2rem;
            background: rgba(16, 33, 65, 0.45);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(128, 128, 128, 0.15);
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.03);
            animation: slideDown 0.6s ease-out;
        }

        .nav-logo-group {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--text-color);
        }

        .nav-logo-group i {
            color: var(--cyber-teal);
            filter: drop-shadow(0 0 4px var(--cyber-glow-teal));
        }

        .nav-logo-group .badge-enterprise {
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 2px 8px;
            border-radius: 4px;
            background: rgba(0, 124, 255, 0.15);
            border: 1px solid var(--cyber-blue);
            color: var(--cyber-blue);
            margin-left: 0.5rem;
        }

        .nav-actions-group {
            display: flex;
            align-items: center;
            gap: 1.25rem;
        }

        .nav-action-item {
            font-size: 1.05rem;
            color: gray;
            cursor: pointer;
            transition: color 0.2s ease;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .nav-action-item:hover {
            color: var(--cyber-teal);
        }

        .nav-action-item .alert-badge {
            width: 7px;
            height: 7px;
            background-color: var(--cyber-red);
            border-radius: 50%;
            position: absolute;
            top: -2px;
            right: -2px;
            box-shadow: 0 0 6px var(--cyber-red);
            animation: blinker-dot 1.2s infinite;
        }

        .nav-profile-menu {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.88rem;
            font-weight: 600;
            padding: 0.35rem 0.85rem;
            background: rgba(128, 128, 128, 0.1);
            border: 1px solid rgba(128, 128, 128, 0.15);
            border-radius: 50px;
        }

        .status-dot-active {
            width: 8px;
            height: 8px;
            background-color: var(--cyber-teal);
            border-radius: 50%;
            box-shadow: 0 0 8px var(--cyber-teal);
            animation: blinker-dot 1.5s infinite;
        }

        /* ------------------ Dynamic Statistics Cards ------------------ */
        .cyber-dashboard-metric {
            background-color: var(--secondary-background-color);
            border: 1px solid rgba(128, 128, 128, 0.15);
            border-radius: 16px;
            padding: 1.5rem;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.02);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
            display: flex;
            align-items: center;
            gap: 1.25rem;
            min-height: 110px;
        }

        .cyber-dashboard-metric::before {
            content: "";
            position: absolute;
            left: 0;
            top: 0;
            height: 100%;
            width: 4px;
            background: var(--metric-color, var(--cyber-teal));
            box-shadow: 0 0 8px var(--metric-color, var(--cyber-teal));
        }

        .metric-icon-box {
            width: 50px;
            height: 50px;
            border-radius: 12px;
            background: var(--metric-bg, rgba(0, 212, 178, 0.1));
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.4rem;
            color: var(--metric-color, var(--cyber-teal));
            transition: all 0.3s ease;
        }

        .cyber-dashboard-metric:hover {
            transform: translateY(-4px);
            box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.08);
            border-color: var(--metric-color, var(--cyber-teal));
        }

        .cyber-dashboard-metric:hover .metric-icon-box {
            background: var(--metric-color, var(--cyber-teal));
            color: white;
            box-shadow: 0 0 15px var(--metric-color, var(--cyber-teal));
        }

        .metric-content-box {
            flex-grow: 1;
        }

        /* ------------------ System Health Monitor ------------------ */
        .health-bar-container {
            margin-bottom: 1.25rem;
        }

        .health-bar-label {
            display: flex;
            justify-content: space-between;
            font-size: 0.85rem;
            font-weight: 600;
            color: gray;
            margin-bottom: 0.4rem;
        }

        .health-bar-bg {
            width: 100%;
            height: 8px;
            background: rgba(128, 128, 128, 0.1);
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid rgba(128, 128, 128, 0.05);
        }

        .health-bar-fill {
            height: 100%;
            border-radius: 10px;
            background: linear-gradient(90deg, var(--health-start, var(--cyber-blue)), var(--health-end, var(--cyber-teal)));
            box-shadow: 0 0 8px var(--health-end, var(--cyber-teal));
            width: var(--health-value, 0%);
            transition: width 1.5s cubic-bezier(0.1, 0.8, 0.2, 1);
        }

        /* ------------------ Recent Activity Timeline ------------------ */
        .timeline-container {
            position: relative;
            padding-left: 1.5rem;
            margin-top: 1rem;
            border-left: 2px dashed rgba(128, 128, 128, 0.2);
        }

        .timeline-item {
            position: relative;
            margin-bottom: 1.25rem;
            animation: fadeIn 0.5s ease-out;
        }

        .timeline-item::before {
            content: "";
            position: absolute;
            left: calc(-1.5rem - 6px);
            top: 5px;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background-color: var(--timeline-color, var(--cyber-teal));
            border: 2px solid var(--secondary-background-color);
            box-shadow: 0 0 8px var(--timeline-color, var(--cyber-teal));
        }

        .timeline-time {
            font-size: 0.75rem;
            font-weight: 600;
            color: gray;
            margin-bottom: 0.15rem;
        }

        .timeline-title {
            font-size: 0.9rem;
            font-weight: 700;
            color: var(--text-color);
        }

        .timeline-desc {
            font-size: 0.82rem;
            color: gray;
            margin-top: 0.1rem;
        }

        /* ------------------ Glassmorphism Cards & Lists ------------------ */
        .glass-card {
            background-color: var(--secondary-background-color);
            border: 1px solid rgba(128, 128, 128, 0.15);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.02);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
        }
        
        .glass-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 4px;
            background: linear-gradient(90deg, transparent, var(--cyber-teal), transparent);
            opacity: 0;
            transition: opacity 0.3s ease;
        }
        
        .glass-card:hover::before {
            opacity: 1;
        }
        
        .glass-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.06);
            border-color: rgba(0, 212, 178, 0.4);
        }

        .highlighted-box {
            background-color: var(--background-color);
            border: 1px dashed rgba(128, 128, 128, 0.25);
            border-radius: 12px;
            padding: 1.25rem;
            line-height: 1.7;
            font-size: 1.05rem;
            max-height: 350px;
            overflow-y: auto;
        }

        /* ------------------ Keyframe Animations ------------------ */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(12px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        @keyframes slideDown {
            from { opacity: 0; transform: translateY(-20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes pulse-glow-teal {
            0% { box-shadow: 0 0 5px rgba(0, 212, 178, 0.2); }
            50% { box-shadow: 0 0 15px rgba(0, 212, 178, 0.5); }
            100% { box-shadow: 0 0 5px rgba(0, 212, 178, 0.2); }
        }

        @keyframes blinker-dot {
            0% { opacity: 0.4; }
            50% { opacity: 1; }
            100% { opacity: 0.4; }
        }

        @keyframes laser-sweep {
            0% { top: 0%; }
            50% { top: 100%; }
            100% { top: 0%; }
        }

        /* ------------------ Sidebar Visual Overrides ------------------ */
        [data-testid="stSidebar"] {
            border-right: 1px solid rgba(128, 128, 128, 0.15) !important;
            background-color: rgba(10, 25, 47, 0.9) !important;
        }

        /* Overrides for Streamlit form buttons */
        div.stButton > button {
            background: linear-gradient(135deg, var(--cyber-teal) 0%, var(--cyber-blue) 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 0.6rem 2rem !important;
            font-weight: 600 !important;
            box-shadow: 0 4px 15px rgba(0, 212, 178, 0.2) !important;
            transition: all 0.2s ease !important;
            width: 100%;
        }
        
        div.stButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 20px rgba(0, 212, 178, 0.4) !important;
        }

        .logout-btn-wrapper div.stButton > button {
            background: transparent !important;
            color: var(--text-color) !important;
            border: 1px solid rgba(128, 128, 128, 0.3) !important;
            padding: 0.3rem 1rem !important;
            box-shadow: none !important;
            font-size: 0.85rem !important;
            width: auto;
        }
        .logout-btn-wrapper div.stButton > button:hover {
            border-color: var(--cyber-red) !important;
            color: var(--cyber-red) !important;
            transform: none !important;
        }

        /* ------------------ Results Badges ------------------ */
        .prediction-badge {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.6rem;
            padding: 0.75rem 2rem;
            border-radius: 50px;
            font-size: 1.3rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin: 1rem 0;
            text-align: center;
            animation: pulse-glow 2s infinite;
        }
        
        .badge-spam {
            background: linear-gradient(135deg, #FF4B4B 0%, #FF2B2B 100%);
            color: white !important;
            box-shadow: 0 8px 25px -5px rgba(255, 75, 75, 0.4);
            --badge-glow-color: rgba(255, 75, 75, 0.4);
            border: 1px solid rgba(255, 75, 75, 0.2);
        }
        
        .badge-ham {
            background: linear-gradient(135deg, #00D4B2 0%, #00B395 100%);
            color: white !important;
            box-shadow: 0 8px 25px -5px rgba(0, 212, 178, 0.4);
            --badge-glow-color: rgba(0, 212, 178, 0.4);
            border: 1px solid rgba(0, 212, 178, 0.2);
        }

        .laser-scanner-line {
            position: relative;
            overflow: hidden;
        }
        .laser-scanner-line::after {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 2px;
            background-color: var(--cyber-teal);
            box-shadow: 0 0 8px var(--cyber-teal);
            animation: laser-sweep 2.5s linear infinite;
        }

        /* ------------------ Mobile Viewport Responsiveness ------------------ */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 1.25rem;
            margin-top: 1rem;
        }

        @media (max-width: 992px) {
            .cyber-top-nav {
                padding: 0.75rem 1.25rem;
            }
        }

        @media (max-width: 768px) {
            .landing-title {
                font-size: 2.3rem !important;
            }
            .landing-subtitle {
                font-size: 1.05rem !important;
            }
            .features-grid {
                grid-template-columns: 1fr;
                gap: 1.25rem;
            }
            .cyber-top-nav {
                flex-direction: column;
                gap: 0.75rem;
                align-items: flex-start;
            }
            .nav-actions-group {
                width: 100%;
                justify-content: space-between;
            }
            .stats-grid {
                grid-template-columns: 1fr 1fr;
            }
        }

        @media (max-width: 480px) {
            .stats-grid {
                grid-template-columns: 1fr;
            }
            .prediction-badge {
                font-size: 1.05rem !important;
                padding: 0.5rem 1.25rem !important;
            }
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
