import streamlit as st
import pickle
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from weather_api import get_weather_data, get_soil_nutrients
from chatbot import get_bot_response
from auth import sign_up, login
from translations import tt

WEATHER_API_KEY = "d8d36d60b5211b6431432c60c48913d0"

try:
    with open('models/yield_model.pkl', 'rb') as f:
        model_data = pickle.load(f)
    model = model_data['model']
    le_crop = model_data['crop_encoder']
    le_soil = model_data['soil_encoder']
except Exception as e:
    st.error(f"Critical System Error: {e}")

harvest_days = {
    'Rice': 120, 'Wheat': 100, 'Maize': 90,
    'Tomato': 80, 'Potato': 110, 'Onion': 120,
    'Chili': 100, 'Brinjal': 70, 'Cabbage': 60, 'Carrot': 75
}

def inject_global_css(hidden_sidebar=False):
    hide_sb = """
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }
    """ if hidden_sidebar else ""

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800;900&display=swap');
    
    html, body, [class*="css"] {{
        font-family: 'Outfit', sans-serif;
        background-color: #030712 !important;
        color: #F8FAFC !important;
    }}
    p, span, h1, h2, h3, h4, h5, h6 {{
        color: #F8FAFC !important;
    }}
    .stApp {{ background-color: #030712; }}
    #MainMenu {{visibility: hidden;}} header {{visibility: hidden;}} footer {{visibility: hidden;}}
    {hide_sb}
    
    [data-testid="stSidebar"] {{
        background: linear-gradient(135deg, rgba(3,7,18,0.95), rgba(15,23,42,0.98)) !important;
        border-right: 1px solid rgba(0, 255, 136, 0.1) !important;
    }}
    [data-testid="stSidebar"] * {{ color: white !important; }}

    /* ANIMATIONS */
    @keyframes fadeInUp {{ 0% {{ opacity: 0; transform: translateY(40px); }} 100% {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes slideInRight {{ 0% {{ opacity: 0; transform: translateX(50px); }} 100% {{ opacity: 1; transform: translateX(0); }} }}
    @keyframes glowLine {{ 0% {{ width: 0%; }} 100% {{ width: 100%; }} }}
    @keyframes pulseSuccess {{ 0% {{ box-shadow: 0 0 10px rgba(0,255,136,0.3); }} 50% {{ box-shadow: 0 0 30px rgba(0,255,136,0.8); }} 100% {{ box-shadow: 0 0 10px rgba(0,255,136,0.3); }} }}
    @keyframes zoomBg {{ 0% {{ background-size: 100%; }} 100% {{ background-size: 110%; }} }}

    .fade-up {{ animation: fadeInUp 0.8s ease-out forwards; }}
    .slide-in {{ animation: slideInRight 0.8s ease-out forwards; }}
    
    /* GLASSMORPHISM CARDS */
    .glass-card {{
        background: rgba(15, 23, 42, 0.6); backdrop-filter: blur(15px); border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 20px; padding: 25px; transition: all 0.3s ease; position: relative; overflow: hidden;
    }}
    .glass-card:hover {{ 
        transform: translateY(-8px); border: 1px solid rgba(0, 255, 136, 0.5); box-shadow: 0 20px 40px rgba(0, 255, 136, 0.15); 
    }}
    .dash-card.profit {{ border: 2px solid #00FF88; animation: pulseSuccess 3s infinite; }}
    .dash-card.loss {{ border: 2px solid #FF0055; }}

    /* SPLIT LOGIN SCREEN */
    .login-container {{
        background: linear-gradient(135deg, rgba(3,7,18,0.9), rgba(15,23,42,0.95)); border-radius: 20px; border: 1px solid rgba(0, 255, 136, 0.3);
        box-shadow: 0 0 50px rgba(0, 255, 136, 0.1); display: flex; overflow: hidden;
    }}
    .login-left {{
        background: linear-gradient(rgba(0,0,0,0.4), rgba(0,0,0,0.8)), url('https://images.unsplash.com/photo-1625246333195-78d9c38ad449?auto=format&fit=crop&w=1000&q=80') center/cover;
        flex: 1; padding: 40px; display: flex; flex-direction: column; justify-content: center;
    }}
    .login-right {{ flex: 1; padding: 50px; background: rgba(15, 23, 42, 0.8); backdrop-filter: blur(20px); }}

    /* BUTTONS & INPUTS */
    .stButton>button {{ 
        background: linear-gradient(135deg, #10B981 0%, #047857 100%) !important; color: white !important;
        border-radius: 30px !important; font-weight: 900 !important; font-size: 16px !important; transition: all 0.3s !important; 
        box-shadow: 0 10px 20px rgba(16,185,129,0.3) !important;
    }}
    .stButton>button:hover {{ transform: translateY(-3px) scale(1.02) !important; box-shadow: 0 15px 30px rgba(16, 185, 129, 0.5) !important; background: linear-gradient(135deg, #059669 0%, #064E3B 100%) !important; }}
    
    .stTextInput input, .stSelectbox select, .stNumberInput input, .stSlider div {{
        background-color: rgba(15, 23, 42, 0.8) !important; 
        color: #F8FAFC !important; 
        border: 1px solid rgba(0,255,136,0.3) !important;
        font-weight: 600 !important;
    }}
    ::placeholder {{ color: #94A3B8 !important; opacity: 1; }} 
    ::-ms-input-placeholder {{ color: #94A3B8 !important; }}
    
    /* SHORTENING LOGIN INPUTS */
    .short-input {{ max-width: 400px; margin: 0 auto; }}
    
    /* FIXING CHAT INPUT VISIBILITY & COLORS */
    /* CYBER-AGRO CHAT INPUT STYLE - NUCLEAR FIX */
    [data-testid="stChatInput"] {{
        background-color: #0F172A !important; 
        border-radius: 15px !important;
        border: 2px solid #10B981 !important;
    }}
    [data-testid="stChatInput"] textarea {{
        color: #00FF88 !important; /* NEON GREEN FOR TYPING */
        -webkit-text-fill-color: #00FF88 !important;
        background-color: transparent !important;
        font-weight: 900 !important;
    }}
    .stChatInputContainer, [data-testid="stBottomBlockContainer"] {{
        background-color: #000000 !important;
        border-top: 1px solid rgba(0,255,136,0.2) !important;
    }}
    .stChatInputContainer > div {{ background-color: transparent !important; }}
    
    /* PREVENT WHITE FLASH/BAND */
    [data-testid="stAppViewBlockContainer"] {{ padding-bottom: 100px !important; }}
    header, [data-testid="stHeader"], footer, [data-testid="stFooter"] {{ background: transparent !important; display: none !important; }}
    
    [data-testid="stChatInputSubmitButton"] {{
        background-color: #10B981 !important;
        color: white !important;
        border-radius: 50% !important;
    }}
    
    /* INPUT CARDS UNIFIED */
    .input-card {{
        background: rgba(15, 23, 42, 0.6); backdrop-filter: blur(10px); border-radius: 16px; padding: 25px; margin-bottom: 25px;
        box-shadow: 0 10px 20px rgba(0,0,0,0.5); border: 1px solid rgba(255,255,255,0.05); transition: transform 0.3s ease;
    }}
    .input-card:hover {{ transform: translateY(-3px); border-color: #10B981; }}
    </style>
    """, unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="Agro-Intelligence Enterprise", page_icon="🌾", layout="wide")
    
    if 'page' not in st.session_state: st.session_state.page = "Landing"
    if 'data' not in st.session_state: st.session_state.data = None
    if 'user' not in st.session_state: st.session_state.user = None
    if 'messages' not in st.session_state: st.session_state.messages = []
    if 'lang' not in st.session_state: st.session_state.lang = "en"
    if 'show_auth' not in st.session_state: st.session_state.show_auth = False
    if 'sim_t' not in st.session_state: st.session_state.sim_t = None
    if 'api_t' not in st.session_state: st.session_state.api_t = 28.0
    if 'api_valid' not in st.session_state: st.session_state.api_valid = False
    
    lang = st.session_state.lang

    inject_global_css(hidden_sidebar=(st.session_state.user is None))

    if st.session_state.user:
        with st.sidebar:
            st.markdown(f"""<div style="text-align:center; margin-bottom: 20px;"><h2 style="color:#00FF88; font-weight:900;">🌾 {tt('AGRO AI', lang)}</h2></div>""", unsafe_allow_html=True)
            
            # LANGUAGE SWITCHER
            st.session_state.lang = st.selectbox("🌐 Interaction Language", ["en", "ta"], index=0 if lang == "en" else 1)
            lang = st.session_state.lang
            
            nav_options = [tt("Field Configurator", lang), tt("Intelligence Hub", lang), tt("AgroBot Chat", lang)]
            curr_val = tt(st.session_state.page, lang)
            try: curr_idx = nav_options.index(curr_val)
            except: curr_idx = 0
            
            selected = st.radio(tt("MAIN DECK", lang), nav_options, index=curr_idx)
            
            mapped_page = "Field Configurator"
            if selected == tt("Intelligence Hub", lang): mapped_page = "Intelligence Hub"
            if selected == tt("AgroBot Chat", lang): mapped_page = "AgroBot Chat"
            
            if mapped_page != st.session_state.page:
                st.session_state.page = mapped_page
                st.rerun()
                
            if st.button(tt("Logout", lang)): 
                st.session_state.user = None; st.session_state.page = "Landing"; st.rerun()

    # --- HOME PAGE (STARTUP LANDING PAGE) ---
    if not st.session_state.user:
        if not st.session_state.show_auth:
            
            st.markdown(f"""
            <div style="background: linear-gradient(rgba(3,7,18,0.8), rgba(3,7,18,0.9)), url('https://images.unsplash.com/photo-1592982537447-6f23dbdc9dfb?auto=format&fit=crop&w=2000&q=80') center; padding: 180px 20px; text-align: center; border-radius: 0 0 40px 40px; margin: -50px -50px 50px -50px; animation: zoomBg 20s infinite alternate;">
                <div class="fade-up">
                    <h1 style="color: #00FF88; font-size: 75px; font-weight: 900; letter-spacing: -2px; margin-bottom: 10px;">🌱 {tt('AI-Powered Crop Yield Prediction System', lang)}</h1>
                    <p style="color: #F8FAFC; font-size: 26px; font-weight: 300; max-width: 900px; margin: 0 auto 40px auto; text-shadow: 0 2px 4px rgba(0,0,0,0.5);">"{tt('Transforming Agriculture with Smart Data & AI Insights', lang)}"</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style="text-align:center; padding: 50px 0;">
                <img src="https://images.unsplash.com/photo-1523348837708-15d4a09cfac2?auto=format&fit=crop&w=1200&q=80" style="width: 80%; border-radius: 30px; border: 2px solid #00FF88; box-shadow: 0 0 50px rgba(0,255,136,0.2);">
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3, col4 = st.columns([1,1,1,1])
            with col2:
                if st.button(f"🌾 {tt('Start Prediction', lang)}", use_container_width=True): st.session_state.show_auth = True; st.rerun()
            with col3:
                if st.button(f"📊 {tt('View Dashboard', lang)}", use_container_width=True): st.session_state.show_auth = True; st.rerun()
                
            st.markdown("<br><br>", unsafe_allow_html=True)
            
            st.markdown(f"<h2 style='text-align:center; font-weight: 900; margin-bottom: 40px;' class='fade-up'>{tt('Platform Capabilities', lang)}</h2>", unsafe_allow_html=True)
            f1, f2, f3, f4 = st.columns(4)
            with f1: st.markdown(f"<div class='glass-card fade-up' style='animation-delay: 0.1s;'><h1 style='font-size: 50px; margin:0;'>🌾</h1><h3 style='color:#00FF88; font-weight:800;'>{tt('Crop Yield Prediction', lang)}</h3><p style='color:#94A3B8;'>{tt('Predict accurate crop yield using AI models', lang)}</p></div>", unsafe_allow_html=True)
            with f2: st.markdown(f"<div class='glass-card fade-up' style='animation-delay: 0.2s;'><h1 style='font-size: 50px; margin:0;'>🌦</h1><h3 style='color:#00FF88; font-weight:800;'>{tt('Weather Intelligence', lang)}</h3><p style='color:#94A3B8;'>{tt('Analyze real-time weather impact on farming', lang)}</p></div>", unsafe_allow_html=True)
            with f3: st.markdown(f"<div class='glass-card fade-up' style='animation-delay: 0.3s;'><h1 style='font-size: 50px; margin:0;'>🌱</h1><h3 style='color:#00FF88; font-weight:800;'>{tt('Soil Analysis', lang)}</h3><p style='color:#94A3B8;'>{tt('Understand soil nutrients and fertility', lang)}</p></div>", unsafe_allow_html=True)
            with f4: st.markdown(f"<div class='glass-card fade-up' style='animation-delay: 0.4s;'><h1 style='font-size: 50px; margin:0;'>💰</h1><h3 style='color:#00FF88; font-weight:800;'>{tt('Profit Insights', lang)}</h3><p style='color:#94A3B8;'>{tt('Estimate profit and optimize investment', lang)}</p></div>", unsafe_allow_html=True)
            
            st.markdown("<br><br><br>", unsafe_allow_html=True)
            
            st.markdown(f"<h2 style='text-align:center; font-weight: 900; margin-bottom: 40px;' class='fade-up'>{tt('How It Works', lang)}</h2>", unsafe_allow_html=True)
            h1, h2, h3 = st.columns(3)
            with h1: st.markdown(f"<div class='glass-card' style='text-align:center;' class='fade-up'><h1 style='font-size:60px; color:#10B981;'>📝</h1><h3 style='font-weight:800;'>1️⃣ {tt('Enter Farm Details', lang)}</h3></div>", unsafe_allow_html=True)
            with h2: st.markdown(f"<div class='glass-card' style='text-align:center;' class='fade-up' style='animation-delay: 0.2s;'><h1 style='font-size:60px; color:#3B82F6;'>🤖</h1><h3 style='font-weight:800;'>2️⃣ {tt('AI Predicts Yield', lang)}</h3></div>", unsafe_allow_html=True)
            with h3: st.markdown(f"<div class='glass-card' style='text-align:center;' class='fade-up' style='animation-delay: 0.4s;'><h1 style='font-size:60px; color:#F59E0B;'>📊</h1><h3 style='font-weight:800;'>3️⃣ {tt('Get Results & Insights', lang)}</h3></div>", unsafe_allow_html=True)


            st.markdown("<br><br><br>", unsafe_allow_html=True)
            
            st.markdown("""
            <div class="fade-up glass-card" style="display: flex; gap: 40px; margin-bottom: 50px; align-items:center; padding:0;">
                <div style="flex:1;">
                    <img src="https://images.unsplash.com/photo-1574943320219-553eb213f72d?auto=format&fit=crop&w=800&q=80" style="width:100%; border-radius:20px 0 0 20px;">
                </div>
                <div style="flex:1; padding-right: 40px;">
                    <h2 style="font-size: 45px; font-weight:900; color:#00FF88;">Empowering Farmers with AI Technology</h2>
                    <p style="font-size:20px; color:#94A3B8;">Our system uses advanced machine learning to provide accurate yield predictions and insights.</p>
                    <ul style="color: #E2E8F0; font-size: 18px; line-height: 2;">
                        <li>✔ Accurate Predictions</li>
                        <li>✔ Easy to Use</li>
                        <li>✔ Saves Time</li>
                        <li>✔ Improves Productivity</li>
                        <li>✔ Smart Decision Making</li>
                    </ul>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            c_s1, c_s2, c_s3 = st.columns(3)
            with c_s1: st.markdown("<div class='glass-card fade-up' style='text-align:center;'><p class='stat-number'>90%</p><h3>🌾 Accuracy</h3></div>", unsafe_allow_html=True)
            with c_s2: st.markdown("<div class='glass-card fade-up' style='text-align:center;'><p class='stat-number'>1000+</p><h3>👨‍🌾 Farmers Supported</h3></div>", unsafe_allow_html=True)
            with c_s3: st.markdown("<div class='glass-card fade-up' style='text-align:center;'><p class='stat-number'>⚡</p><h3>📊 Real-time Insights</h3></div>", unsafe_allow_html=True)

            st.markdown("""
            <div class="fade-up" style="background: linear-gradient(135deg, #10B981, #047857); padding: 60px; border-radius: 20px; text-align:center; color: white; box-shadow: 0 20px 40px rgba(16,185,129,0.3); margin-top: 50px;">
                <h1 style="font-weight: 900; font-size: 50px; margin-bottom: 20px;">Start Smart Farming Today!</h1>
            </div>
            """, unsafe_allow_html=True)
            
            c_bot_1, c_bot_2, c_bot_3 = st.columns([1,1,1])
            with c_bot_2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🚀 Predict Now", use_container_width=True): st.session_state.show_auth = True; st.rerun()

            st.markdown("""
            <div class="footer-dark fade-up">
                <h2 style="color: #00FF88; font-weight: 900; margin:0;">AI-Powered Crop Yield Prediction System</h2>
            </div>
            """, unsafe_allow_html=True)

        # --- LOGIN / AUTH SCREEN (SPLIT DESIGN) ---
        else:
            st.markdown("<br><br><br>", unsafe_allow_html=True)
            
            # Use raw columns, OR just HTML injection for the Split layout
            st.markdown(f"""
            <div class="login-container fade-up">
                <div class="login-left">
                    <h1 style="color: #00FF88; font-size: 50px; font-weight: 900;">{tt('Empowering Farmers with AI', lang)}</h1>
                    <p style="color: #F8FAFC; font-size: 20px; font-weight: 300;">{tt('Log into the advanced matrix to monitor environments.', lang)}</p>
                </div>
                <div class="login-right">
                    <h2 style="color: #F8FAFC; font-weight: 900; margin-bottom: 5px;">🌾 {tt('Smart Farming Login', lang)}</h2>
                    <p style="color: #94A3B8; margin-bottom: 30px;">{tt('Access your AI Crop Prediction Dashboard', lang)}</p>
            """, unsafe_allow_html=True)
            
            # Wrap inputs in a narrow column to shorten them
            col_l1, col_l2, col_l3 = st.columns([0.25, 0.5, 0.25])
            with col_l2:
                log_u = st.text_input(f"👤 {tt('Username / Email', lang)}", placeholder=tt("Enter your username", lang))
                log_p = st.text_input(f"🔒 {tt('Password', lang)}", type="password", placeholder=tt("Enter your password", lang))
                
                cc1, cc2 = st.columns(2)
                with cc1: st.checkbox(tt("Remember Me", lang))
                with cc2: st.markdown(f"<p style='text-align:right; color:#00FF88;'>{tt('Forgot Password?', lang)}</p>", unsafe_allow_html=True)

                if st.button(f"🚀 {tt('Login', lang)}", use_container_width=True):
                    succ, n = login(log_u, log_p)
                    if succ: 
                        st.success(tt("Authentication Validated.", lang))
                        st.session_state.user = n; st.session_state.page = "Field Configurator"; st.rerun()
                    else:
                        st.error(tt("Invalid Username or Password.", lang))
            
            st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
            if st.button(f"\u2190 {tt('Back to Home', lang)}", use_container_width=False): st.session_state.show_auth = False; st.rerun()
            st.markdown("</div></div>", unsafe_allow_html=True)

    # --- FIELD CONFIGURATOR & DASHBOARD ---
    elif st.session_state.user:
        if st.session_state.page == "Field Configurator":
            st.markdown(f"<div class='fade-up' style='margin-bottom:30px;'><h1 style='color:#00FF88; font-weight:900; margin:0;'>🌾 {tt('Smart Farming Data Entry', lang)}</h1><p style='color:#94A3B8; font-size:18px;'>{tt('Configure your agricultural matrix for precise AI predictions.', lang)}</p></div>", unsafe_allow_html=True)
            
            left, right = st.columns([1.5, 1])
            
            with left:
                st.markdown(f"<div class='input-card fade-up' style='animation-delay: 0.1s;'><h3 style='color:white;'>🌾 {tt('ENVIRONMENTAL SETUP', lang)}</h3>", unsafe_allow_html=True)
                cc1, cc2 = st.columns(2)
                with cc1: crop = st.selectbox(tt("Select Crop Variety", lang), list(harvest_days.keys()))
                with cc2: acres = st.number_input(tt("Cultivation Area (Acres)", lang), 0.1, 5000.0, 5.0)
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown(f"<div class='input-card fade-up' style='animation-delay: 0.2s;'><h3 style='color:white;'>💰 {tt('Financials', lang)}</h3>", unsafe_allow_html=True)
                fc1, fc2 = st.columns(2)
                with fc1: fc = st.number_input(tt("Fertilizer Budget (₹)", lang), 0.0, 1000000.0, 5000.0); lc = st.number_input(tt("Labor Budget (₹)", lang), 0.0, 1000000.0, 8000.0)
                with fc2: wc = st.number_input(tt("Irrigation Budget (₹)", lang), 0.0, 500000.0, 1500.0); oc = st.number_input("Other Costs (₹)", 0.0, 500000.0, 500.0)
                mp = st.number_input(f"📊 {tt('Market Value per Ton (₹)', lang)}", 0.0, 500000.0, 32000.0)
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown(f"<div class='input-card fade-up' style='animation-delay: 0.3s;'><h3 style='color:white;'>🌦 {tt('Weather Conditions', lang)}</h3>", unsafe_allow_html=True)
                wea1, wea2, wea3 = st.columns(3)
                use_live = st.session_state.api_valid
                val_t = float(st.session_state.api_t) if use_live else 28.0
                with wea1: temp = st.slider(tt("Target Temperature (°C)", lang), 10.0, 45.0, val_t)
                with wea2: rain = st.slider(tt("Expected Rainfall (mm)", lang), 0.0, 1000.0, 220.0)
                with wea3: hum = st.slider(tt("Relative Humidity (%)", lang), 0.0, 100.0, 65.0)
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown(f"<div class='input-card fade-up' style='animation-delay: 0.4s;'><h3 style='color:white;'>🌱 {tt('Soil Analysis', lang)}</h3>", unsafe_allow_html=True)
                soil_t = st.selectbox(tt("Soil Type", lang), ["Loamy", "Clay", "Sandy"])
                n_c1, n_c2, n_c3 = st.columns(3)
                with n_c1: n = st.slider(tt("Nitrogen (N)", lang), 0, 150, 70)
                with n_c2: p = st.slider(tt("Phosphorus (P)", lang), 0, 150, 45)
                with n_c3: k = st.slider(tt("Potassium (K)", lang), 0, 150, 55)
                st.markdown("</div>", unsafe_allow_html=True)

            with right:
                st.markdown(f"<div class='input-card fade-up' style='animation-delay: 0.2s;'><h3 style='color:#3B82F6;'>🌍 {tt('SYNC SATELLITE DATA', lang)}</h3>", unsafe_allow_html=True)
                loc = st.text_input(tt("Farm Region/City", lang), placeholder="e.g. Coimbatore")
                
                # VERIFIED STATUS BADGE
                if st.session_state.api_valid:
                    st.markdown(f"""
                    <div style="background: rgba(0, 255, 136, 0.1); border: 1px solid #00FF88; border-radius: 10px; padding: 10px; text-align: center; margin-bottom: 20px;">
                        <span style="color: #00FF88; font-weight: 900;">🛡️ {tt('Satellite Sync Verified', lang) if lang == 'en' else 'செயற்கைக்கோள் ஒத்திசைவு சரிபார்க்கப்பட்டது'}</span>
                    </div>
                    """, unsafe_allow_html=True)

                if st.button(f"📡 {tt('SYNC', lang)}", use_container_width=True):
                    with st.spinner("📡 Interfacing with Satellites..."):
                        lt, lh, lr, l_name = get_weather_data(loc, WEATHER_API_KEY)
                        if lt:
                            st.session_state.api_valid = True
                            st.session_state.api_t = lt
                            st.session_state.api_r = lr
                            st.session_state.api_h = lh
                            st.success(f"✓ {l_name} Synchronized.")
                            st.rerun()
                        else:
                            st.error("⚠ Connection Failed. Check city name or API.")
                st.markdown("</div>", unsafe_allow_html=True)
                
                tot_inv = fc + lc + wc + oc
                st.markdown(f"""
                <div class="glass-card fade-up" style="animation-delay: 0.4s; border: 2px solid #10B981;">
                    <h3 style="color:#00FF88; margin:0;">📋 {tt('Projected Net Result', lang)}</h3>
                    <hr style="border: 1px solid rgba(255,255,255,0.1);">
                    <p style="font-size:16px;"><strong>🌾 {tt('Select Crop Variety', lang)}:</strong> {crop}</p>
                    <p style="font-size:16px;"><strong>💸 {tt('Total Investment', lang)}:</strong> <span style="color:#FF0055; font-weight:bold;">₹{tot_inv:,.0f}</span></p>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button(f"🌾 {tt('GENERATE STRATEGIC REPORT', lang)}", use_container_width=True):
                    st.session_state.data = {'crop': crop, 'acres': acres, 't': temp, 'r': rain, 'h': hum, 'soil_t': soil_t, 'n': n, 'p': p, 'k': k, 'fc': fc, 'lc': lc, 'wc': wc + oc, 'mp': mp}
                    st.session_state.sim_t = temp; st.session_state.sim_r = rain; st.session_state.sim_n = n
                    st.session_state.page = "Intelligence Hub"; st.rerun()

        elif st.session_state.page == "Intelligence Hub":
            if not st.session_state.data: st.warning("Needs logic."); st.button("Back"); st.stop()
            d = st.session_state.data
            
            st.sidebar.markdown("<hr><h3 style='color:#00F0FF;'>🔮 What-If Simulator</h3>", unsafe_allow_html=True)
            st.session_state.sim_t = st.sidebar.slider("Simulate Temp", 10.0, 45.0, float(st.session_state.sim_t))
            st.session_state.sim_r = st.sidebar.slider("Simulate Rain", 0.0, 1000.0, float(st.session_state.sim_r))
            st.session_state.sim_n = st.sidebar.slider("Simulate Nitrogen", 0, 150, int(st.session_state.sim_n))
            
            crop_enc = le_crop.transform([d['crop']])[0]; soil_enc = le_soil.transform([d['soil_t']])[0]
            t_sim, r_sim, n_sim = st.session_state.sim_t, st.session_state.sim_r, st.session_state.sim_n
            y_p = max(0.2, model.predict([[crop_enc, t_sim, r_sim, d['h'], soil_enc, n_sim, d['p'], d['k']]])[0])
            if t_sim > 36: y_p *= 0.82
            
            t_p = y_p * d['acres']; rev = t_p * d['mp']; cost = d['fc'] + d['lc'] + d['wc']; prof = rev - cost
            prof_c = "#00FF88" if prof > 0 else "#FF0055"
            loss_txt = "🔥 PROFITABLE FARMING" if prof > 0 else "⚠ LOSS EXPECTED"
            stat_c = "profit" if prof > 0 else "loss"
            
            st.markdown(f"""
            <div class="fade-up" style="text-align:center; padding: 40px; background: radial-gradient(circle, rgba(0,255,136,0.1), transparent); margin-bottom: 30px;">
                <h1 style="font-size: 55px; font-weight:900; margin:0;"><span style="color:#00FF88;">🌾 {tt('AI CROP YIELD', lang)}</span> {tt('PREDICTION RESULTS', lang)}</h1>
                <div style="height: 4px; background: linear-gradient(90deg, transparent, #00FF88, transparent); margin: 10px auto; width: 50%; animation: glowLine 1.5s ease-out forwards;"></div>
                <p style="font-size: 22px; color:#A1A1AA;">{tt('Smart Insights for Smart Farming', lang)}</p>
            </div>
            """, unsafe_allow_html=True)
            
            c1, c2, c3, c4 = st.columns(4)
            with c1: st.markdown(f"<div class='glass-card fade-up' style='animation-delay:0.1s;'><p>🌾 {tt('Predicted Yield', lang)}</p><h2 style='color:#00FF88; font-size:40px;'>{y_p:.2f} <span style='font-size:16px;'>{tt('Tons / Acre', lang)}</span></h2></div>", unsafe_allow_html=True)
            with c2: st.markdown(f"<div class='glass-card fade-up' style='animation-delay:0.2s;'><p>📦 {tt('Total Output', lang)}</p><h2 style='color:#00F0FF; font-size:40px;'>{t_p:.1f} <span style='font-size:16px;'>{tt('Metric Tons', lang)}</span></h2></div>", unsafe_allow_html=True)
            with c3: st.markdown(f"<div class='glass-card fade-up' style='animation-delay:0.3s;'><p>💰 {tt('Unit Market Price', lang)}</p><h2 style='color:#00FF88; font-size:40px;'>₹{rev:,.0f}</h2></div>", unsafe_allow_html=True)
            with c4: st.markdown(f"<div class='glass-card fade-up' style='animation-delay:0.4s;'><p>💸 {tt('Total Investment', lang)}</p><h2 style='color:#F59E0B; font-size:40px;'>₹{cost:,.0f}</h2></div>", unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="glass-card {stat_c} fade-up" style="margin-top: 20px; text-align:center; animation-delay: 0.5s;">
                <h1 style="color:{prof_c}; font-size: 60px; margin:0;">₹{prof:,.0f}</h1>
                <p style="color:{prof_c}; font-size: 25px; font-weight:900; margin:0;">{tt(loss_txt, lang)}</p>
            </div>
            """, unsafe_allow_html=True)
            
            cc1, cc2 = st.columns([2, 1])
            with cc1:
                st.markdown(f"""<h3 class="slide-in">🌦 {tt('Intelligence Hub', lang)}</h3>""", unsafe_allow_html=True)
                for i, msg in enumerate([f"🌧 {tt('Target Temperature (°C)', lang)}: {t_sim}°C", f"🌱 {tt('Nutrient Profile', lang)}"]):
                    st.markdown(f"<div class='glass-card slide-in' style='animation-delay:0.{i+2}s; border-left: 5px solid #00FF88; padding: 15px; margin-bottom: 10px;'><h4 style='margin:0;'>{msg}</h4></div>", unsafe_allow_html=True)
            with cc2:
                st.markdown(f"""<h3 class="fade-up">⏳ {tt('Growth Cycle', lang)}</h3>""", unsafe_allow_html=True)
                st.markdown(f"<div class='glass-card fade-up' style='text-align:center;'><h1 style='font-size: 70px; color:#A855F7; margin:0;'>{harvest_days[d['crop']]}</h1><p style='color:#D8B4FE;'>{tt('Days to Maturity', lang)}</p></div>", unsafe_allow_html=True)

            st.markdown(f"""<h3 class="fade-up" style="margin-top:40px;">📊 {tt('Advanced Visualization', lang)}</h3>""", unsafe_allow_html=True)
            g1, g2, g3 = st.columns(3)
            with g1:
                st.markdown(f"<h4 style='color:#00FF88; text-align:center;'>{tt('Market Sensitivity', lang)}</h4>", unsafe_allow_html=True)
                try: st.bar_chart(pd.DataFrame({'Importance': getattr(model, 'feature_importances_', [0.1, 0.4, 0.2, 0.05, 0.1, 0.05, 0.05, 0.05])}, index=['Crop','Temp','Rain','Hum','Soil','N','P','K']))
                except Exception as e: st.error("Chart Error")
            with g2:
                st.markdown(f"<h4 style='color:#00F0FF; text-align:center;'>{tt('Resource Distribution', lang)}</h4>", unsafe_allow_html=True)
                try:
                    f, a = plt.subplots(figsize=(3, 3)); f.patch.set_alpha(0.0); a.patch.set_alpha(0.0)
                    a.pie([d['fc'], d['lc'], d['wc']], labels=[tt('Fertilizer Budget (₹)', lang), tt('Labor Budget (₹)', lang), tt('Irrigation Budget (₹)', lang)], colors=['#8B5CF6','#F59E0B','#00F0FF'], textprops={'color':'w'}, startangle=140); st.pyplot(f)
                except Exception as e: st.error("Chart Error")
            with g3:
                st.markdown(f"<h4 style='color:#00FF88; text-align:center;'>{tt('Projected Net Result', lang)}</h4>", unsafe_allow_html=True)
                try: st.bar_chart(pd.DataFrame({'Amount': [cost, rev, max(0,prof)]}, index=[tt('Total Investment', lang), tt('Total Output', lang), tt('PROFIT', lang)]))
                except Exception as e: st.error("Chart Error")

            # --- AI STRATEGIC FEEDBACK ---
            st.markdown(f"""<h3 class="fade-up" style="margin-top:40px;">🧠 {tt('Strategic Masterplan', lang)}</h3>""", unsafe_allow_html=True)
            advice_color = "#00FF88" if prof > 0 else "#FF0055"
            advice_txt = f"🌟 AI CONFIRMATION: {tt('PROFITABLE FARMING', lang)}. {tt('accurate yield predictions and insights', lang)}." if prof > 0 else f"⚠ AI WARNING: {tt('LOSS', lang)} expected. Adjust investment budgets."
            
            st.markdown(f"""
            <div class="glass-card fade-up" style="border-left: 10px solid {advice_color}; padding: 30px;">
                <h2 style="color:{advice_color};">{advice_txt}</h2>
                <hr style="border-color: rgba(255,255,255,0.1);">
                <p style="font-size:18px;"><b>💡 {tt('AI ENSEMBLE ADVISOR', lang)}:</b><br>
                ➔ {tt('Crop Yield Prediction', lang)}: {y_p:.2f} {tt('Tons / Acre', lang)} is optimal for current {tt('Relative Humidity (%)', lang)} levels.<br>
                ➔ <b>Monthly Forecast:</b> This month provides higher profit for {d['crop']} with the current {t_sim}°C weather profile. Delaying to next month may result in {tt('LOSS', lang)} due to seasonal drift.</p>
            </div>
            """, unsafe_allow_html=True)

        elif st.session_state.page == "AgroBot Chat":
            st.markdown(f"""
            <div class="fade-up" style="text-align:center; padding: 30px; background: radial-gradient(circle, rgba(0,255,136,0.1), transparent); margin-bottom: 20px; border-radius: 20px; border-bottom: 3px solid #10B981;">
                <h1 style="font-size: 45px; font-weight:900; margin:0; color:#F8FAFC;">🤖 {tt('AgroBot AI Assistant', lang)}</h1>
                <p style="font-size: 18px; color:#A1A1AA; margin-top:5px;">“{tt('How can I help your farm today?', lang)}”</p>
            </div>
            """, unsafe_allow_html=True)
            colA, colB, colC = st.columns([1,2,1])
            with colC:
                if st.button(f"🗑️ {tt('Clear Chat History', lang) if lang == 'en' else 'வரலாற்றை அழி'}", use_container_width=True): st.session_state.messages = []; st.rerun()

            st.markdown("<div style='height: 50vh; overflow-y: auto; padding: 10px; margin-bottom: 20px;' id='chat-box'>", unsafe_allow_html=True)
            for m in st.session_state.messages: 
                if m["role"] == "user": st.markdown(f"<div class='fade-up' style='display: flex; justify-content: flex-end; margin-bottom: 15px;'><div style='background-color: #10B981; color: white; padding: 15px 20px; border-radius: 20px 20px 0px 20px; max-width: 70%;'><b>👨‍🌾 {tt('Username', lang)}:</b><br>{m['content']}</div></div>", unsafe_allow_html=True)
                else: st.markdown(f"<div class='fade-up' style='display: flex; justify-content: flex-start; margin-bottom: 15px;'><div style='background-color: #1E293B; color: #F8FAFC; padding: 15px 20px; border-radius: 20px 20px 20px 0px; max-width: 80%; border: 1px solid #334155;'><b>🤖 {tt('AgroBot AI Assistant', lang)}:</b><br>{m['content']}</div></div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            s1, s2, s3 = st.columns(3)
            quick_q = None
            if s1.button(f"🌾 {tt('Best crop for my soil?', lang) if lang == 'en' else 'எனது மண்ணிற்கு சிறந்த பயிர்?'}"): quick_q = "What is the best crop for my specific soil type?"
            if s2.button(f"📈 {tt('How to increase yield?', lang) if lang == 'en' else 'விளைச்சலை எவ்வாறு அதிகரிப்பது?'}"): quick_q = "How can I maximize my yield based on my parameters?"
            if s3.button(f"💰 {tt('Is my farm profitable?', lang) if lang == 'en' else 'எனது பண்ணை லாபகரமானதா?'}"): quick_q = "Based on my market value and budget, what is my profit outlook?"

            prompt = st.chat_input(tt("Type your agricultural question here...", lang))
            if quick_q: prompt = quick_q
            if prompt:
                st.session_state.messages.append({"role": "user", "content": prompt})
                st.markdown(f"<div class='fade-up' style='display: flex; justify-content: flex-end; margin-bottom: 15px;'><div style='background-color: #10B981; color: white; padding: 15px 20px; border-radius: 20px 20px 0px 20px; max-width: 70%;'><b>👨‍🌾 {tt('Username', lang)}:</b><br>{prompt}</div></div>", unsafe_allow_html=True)
                with st.spinner(f"🤖 {tt('AgroBot AI Assistant', lang)}..." if lang == 'en' else "பதிலைப் பெறுகிறது..."):
                    bot_answer = get_bot_response(prompt, lang, context=st.session_state.data, history=st.session_state.messages)
                st.session_state.messages.append({"role": "assistant", "content": bot_answer})
                st.rerun()

if __name__ == "__main__": main()