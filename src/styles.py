
def get_main_styles():
    return """
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
<style>
    /* Global Bright Theme */
    .stApp {
        background-color: #f8fafc;
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    }
    
    /* Card Component */
    .card {
        background-color: #ffffff;
        border: 1px solid rgba(226, 232, 240, 0.6);
        border-radius: 0.75rem;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: all 0.3s ease;
    }
    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.02);
        border-color: rgba(99, 102, 241, 0.4);
    }
    
    /* Statistics Cards */
    .stat-card {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(226, 232, 240, 0.8);
        border-radius: 1rem;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    .stat-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(to right, #4f46e5, #9333ea);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .stat-label {
        color: #64748b;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }
    
    /* Custom Profile Header */
    .profile-header {
        display: flex;
        align-items: center;
        background: rgba(255, 255, 255, 0.8);
        padding: 1.5rem;
        border-radius: 1rem;
        border: 1px solid rgba(226, 232, 240, 0.8);
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
    }
    .profile-avatar {
        width: 80px;
        height: 80px;
        background: linear-gradient(135deg, #818cf8, #c084fc);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2rem;
        color: white;
        margin-right: 1.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Glassmorphism Card (Container with Border) */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: rgba(255, 255, 255, 0.7) !important;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.6) !important;
        border-radius: 16px !important;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05) !important;
    }
    
    /* Custom Chat Message Styling */
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
        animation: fadeIn 0.5s ease-out;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Utility Classes */
    .bg-warning { background-color: rgba(251, 191, 36, 0.2) !important; }
    .bg-success { background-color: rgba(34, 197, 94, 0.2) !important; }
    .bg-info { background-color: rgba(59, 130, 246, 0.2) !important; }
    .text-warning { color: #d97706 !important; }
    .text-success { color: #15803d !important; }
    .text-info { color: #2563eb !important; }
    
    /* Button Customization */
    .stButton>button {
        background-color: #ffffff;
        color: #334155;
        border-radius: 8px;
        font-weight: 600;
        letter-spacing: 0.025em;
        padding: 0.5rem 1rem;
        transition: all 0.1s ease-in-out;
        border: 1px solid #cbd5e1;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    }
    .stButton>button:hover {
        transform: translateY(-1px);
        border-color: #94a3b8;
        background-color: #f1f5f9;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    .stButton>button:active, .stButton>button:focus {
        background-color: #e2e8f0 !important;
        border-color: #64748b !important;
        transform: translateY(1px) !important;
        box-shadow: inset 0 2px 4px 0 rgba(0, 0, 0, 0.06) !important;
    }
    
    /* Primary Action Button (Global) - Simplified Selector */
    button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
        border: none !important;
        color: white !important;
        box-shadow: 0 4px 10px rgba(79, 70, 229, 0.4) !important;
    }
    button[kind="primary"]:hover {
        box-shadow: 0 10px 15px rgba(79, 70, 229, 0.5) !important;
        transform: translateY(-2px) !important;
    }
    button[kind="primary"]:active {
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.2) !important;
        transform: translateY(1px) !important;
    }

    /* Container/Card Refinement (Login Box) */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border: 2px solid #4f46e5 !important; /* Visible Indigo Border */
        border-radius: 16px !important;
        padding: 20px !important;
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.05) !important;
    }
    
    /* Typography */
    h1 {
        background: linear-gradient(to right, #1e293b, #475569);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Inter', sans-serif !important;
        letter-spacing: -0.01em !important;
    }
    h2, h3, p, div, span {
        color: #334155;
    }
    
    /* Professional Form Inputs - Light Theme */
    .stTextInput>div>div>input, .stSelectbox>div>div>div {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        color: #1e293b !important;
        border-radius: 8px !important;
        padding: 0.6rem 1rem !important;
        font-size: 0.95rem !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
    }
    .stTextInput>div>div>input:focus, .stSelectbox>div>div>div:focus-within {
        border-color: #8b5cf6 !important;
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2) !important;
        background-color: #ffffff !important;
    }
    
    /* Tab Navigation Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
        padding-bottom: 5px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 4px;
        color: #64748b;
        font-size: 1.3rem !important;
        font-weight: 700 !important;
        padding: 0.75rem 1.5rem;
        transition: all 0.2s ease;
    }
    /* Target inner text specifically */
    .stTabs [data-baseweb="tab"] p, .stTabs [data-baseweb="tab"] div {
        font-size: 1.3rem !important;
        color: inherit !important;
    }

    /* Student List Row Styling - Formal Table Style */
    .student-row {
        background-color: #ffffff;
        border-bottom: 1px solid #e2e8f0;
        padding: 10px 0;
        margin-bottom: 0;
        transition: all 0.2s;
        display: flex;
        align-items: center;
    }
    .student-row:hover {
        background-color: #f8fafc;
    }
    
    /* Avatar */
    .row-avatar {
        width: 42px;
        height: 42px;
        border-radius: 50%;
        object-fit: cover;
        border: 2px solid #e2e8f0;
    }
    
    /* Typography Helpers */
    .row-main-text {
        color: #1e293b;
        font-weight: 700;
        font-size: 1rem;
        margin-bottom: 2px;
    }
    .row-sub-text {
        color: #64748b;
        font-size: 0.8rem;
        font-weight: 400;
    }
    
    /* Status Badge */
    .status-badge-active {
        background-color: #ecfdf5;
        color: #059669;
        border: 1px solid #a7f3d0;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        display: inline-block;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(241, 245, 249, 0.5);
        color: #475569;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff !important;
        color: #4f46e5 !important; /* Indigo accent */
        border-bottom: 2px solid #4f46e5;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
</style>
"""

def get_chat_styles():
    return """
<style>
    /* Chat Container modifications */
    .stChatMessage {
        background-color: transparent !important;
        border: none !important;
    }
    
    /* User Message Bubble (Right Aligned) */
    .user-bubble {
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
        color: white;
        padding: 10px 15px;
        border-radius: 15px 15px 0 15px;
        margin-left: auto;
        margin-bottom: 10px;
        width: fit-content;
        max-width: 60%;
        text-align: left;
        word-wrap: break-word;
        box-shadow: 0 4px 6px -1px rgba(79, 70, 229, 0.3);
    }
    
    /* Assistant Message Bubble (Left Aligned) */
    .bot-bubble {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        color: #334155;
        padding: 12px 15px;
        border-radius: 15px 15px 15px 0;
        margin-right: auto;
        margin-bottom: 10px;
        width: fit-content;
        max-width: 60%;
        font-size: 0.95rem;
        word-wrap: break-word;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    
    /* Sidebar Modernization - Light Theme */
    section[data-testid="stSidebar"] {
        background-color: #f8fafc !important;
        border-right: 1px solid #e2e8f0;
    }
    
    section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] h3 {
        color: #1e293b !important; /* Sidebar header color */
    }

    section[data-testid="stSidebar"] .stRadio > label {
        display: none;
    }
    
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
        gap: 10px;
        padding: 10px 0;
    }
    
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 10px !important;
        padding: 12px 15px !important;
        width: 100% !important;
        transition: all 0.2s ease !important;
        cursor: pointer !important;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.02) !important;
    }
    
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
        background: #f1f5f9 !important;
        border-color: #cbd5e1 !important;
        transform: translateX(5px);
    }
    
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label[data-checked="true"] {
        background: #eff6ff !important;
        border-color: #6366f1 !important;
        box-shadow: 0 4px 6px -1px rgba(99, 102, 241, 0.1) !important;
    }

    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {
        color: #334155 !important;
        font-weight: 500 !important;
        font-size: 1rem !important;
    }
    
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label[data-checked="true"] div[data-testid="stMarkdownContainer"] p {
        color: #4f46e5 !important;
        font-weight: 600 !important;
    }

    /* Modernizing Sidebar Buttons */
    section[data-testid="stSidebar"] .stButton button {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 10px !important;
        color: #64748b !important;
        transition: all 0.2s !important;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.02) !important;
    }

    section[data-testid="stSidebar"] .stButton button:hover {
        background: #fff1f2 !important; /* Rose tint */
        border-color: #fecdd3 !important;
        color: #e11d48 !important;
        box-shadow: 0 4px 6px -1px rgba(225, 29, 72, 0.1) !important;
    }

    section[data-testid="stSidebar"] .stButton button[kind="primary"] {
        background: #fff1f2 !important;
        border-color: #ffe4e6 !important;
        color: #e11d48 !important;
    }
</style>
"""
