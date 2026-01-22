"""
🎓 University Student Information Chatbot
=========================================
Refactored Architecture
"""
import streamlit as st
import os
import time
import json
import extra_streamlit_components as stx
from datetime import datetime, timedelta

# Local Modules
from src.database.connection import init_db, get_db
from src.database.models import User
from src.styles import get_main_styles, get_chat_styles
from src.chatbot.ml_simple import SimpleMLChatbot

# Views
from src.views.auth import login_page, logout_user
from src.views.student import student_chat_interface
from src.views.admin import main_admin_dashboard, dept_admin_dashboard

# ============================================================================
# 1. LAYOUT & STYLING
# ============================================================================
st.set_page_config(
    page_title="University Chatbot",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject CSS
st.markdown(get_main_styles(), unsafe_allow_html=True)
st.markdown(get_chat_styles(), unsafe_allow_html=True)

# ============================================================================
# 2. INITIALIZATION
# ============================================================================
# Initialize Database
init_db()

# Initialize ML Model
@st.cache_resource
def load_ml_bot():
    bot = SimpleMLChatbot()
    try:
        if bot.load_model():
            print("[+] ML Model loaded")
        elif os.path.exists('data/ml_intents.json'):
            print("[*] Training new ML model...")
            bot.train_model()
    except Exception as e:
        print(f"[!] ML Error: {e}")
    return bot

ml_bot = load_ml_bot()

# Load Config
try:
    with open('data/ml_config.json', 'r') as f:
        ml_config = json.load(f)
        ml_bot.CONFIDENCE_THRESHOLD = ml_config.get('confidence_threshold', 0.60)
except:
    pass

# ============================================================================
# 3. SESSION & AUTHENTICATION
# ============================================================================
cookie_manager = stx.CookieManager()

# Initialize Session State
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'is_admin' not in st.session_state:
    st.session_state.is_admin = False
if 'user_name' not in st.session_state:
    st.session_state.user_name = None
if 'logged_out' not in st.session_state:
    st.session_state.logged_out = False
if 'role' not in st.session_state:
    st.session_state.role = None

# Restore session from cookie
if not st.session_state.user_id and not st.session_state.logged_out:
    try:
        time.sleep(0.1) # Yield to cookie manager
        user_token = cookie_manager.get('user_token')
        if user_token:
            with get_db() as session:
                user = session.query(User).filter_by(id=int(user_token)).first()
                if user:
                    st.session_state.user_id = user.id
                    st.session_state.is_admin = user.is_admin
                    st.session_state.user_name = user.name
                    st.session_state.role = user.role
    except Exception as e:
        print(f"Cookie restore error: {e}")

# ============================================================================
# 4. ROUTING
# ============================================================================

if not st.session_state.user_id:
    # --- GUEST / LOGIN ---
    login_page(cookie_manager)

else:
    # --- LOGGED IN ---
    
    # 1. College Admin
    if st.session_state.is_admin:
        # Check if actually dept admin or super admin
        if st.session_state.role == 'college_admin' or st.session_state.role == 'admin': # default admin might have different role name
             main_admin_dashboard(ml_bot, cookie_manager)
        elif st.session_state.role == 'dept_admin':
             dept_admin_dashboard(cookie_manager)
        else:
             # Fallback for generic admin
             main_admin_dashboard(ml_bot, cookie_manager)
    
    # 2. Student
    else:
        student_chat_interface(ml_bot, cookie_manager)
