import streamlit as st

def apply_custom_styles():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Inter:wght@400;500&display=swap');

        /* Global Reset & Fonts */
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #F8FAFC;
        }
        
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Outfit', sans-serif;
            font-weight: 700;
            color: #F8FAFC;
        }

        /* -------------------------------------------------------------
           Background & Main Container
           ------------------------------------------------------------- */
        .stApp {
            background-color: #0F172A;
            background-image: 
                radial-gradient(at 0% 0%, rgba(139, 92, 246, 0.15) 0px, transparent 50%),
                radial-gradient(at 100% 0%, rgba(56, 189, 248, 0.15) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(139, 92, 246, 0.10) 0px, transparent 50%),
                radial-gradient(at 0% 100%, rgba(56, 189, 248, 0.10) 0px, transparent 50%);
            background-attachment: fixed;
        }

        /* -------------------------------------------------------------
           Sidebar Styling
           ------------------------------------------------------------- */
        [data-testid="stSidebar"] {
            background-color: rgba(15, 23, 42, 0.6);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-right: 1px solid rgba(255, 255, 255, 0.05);
            box-shadow: 5px 0 25px rgba(0,0,0,0.1);
        }
        
        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
             color: #E2E8F0;
        }

        /* -------------------------------------------------------------
           Input Fields & Select Boxes
           ------------------------------------------------------------- */
        .stTextInput > div > div > input, 
        .stTextArea > div > div > textarea, 
        .stSelectbox > div > div > div {
            background-color: rgba(30, 41, 59, 0.5) !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(148, 163, 184, 0.2) !important;
            border-radius: 12px !important;
            backdrop-filter: blur(4px);
            transition: all 0.3s ease;
        }

        .stTextInput > div > div > input:focus, 
        .stTextArea > div > div > textarea:focus,
        .stSelectbox > div > div > div[aria-expanded="true"] {
             border-color: #8B5CF6 !important;
             box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.25) !important;
             background-color: rgba(30, 41, 59, 0.8) !important;
        }

        /* Placeholder Color */
        ::placeholder {
            color: #94A3B8 !important;
        }

        /* -------------------------------------------------------------
           Buttons
           ------------------------------------------------------------- */
        
        /* Primary Button */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #8B5CF6 0%, #6366F1 100%);
            color: white !important;
            border: none;
            border-radius: 12px;
            padding: 0.6rem 1.2rem;
            font-weight: 600;
            box-shadow: 0 4px 14px 0 rgba(139, 92, 246, 0.39);
            transition: all 0.2s ease-in-out;
        }

        .stButton > button[kind="primary"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(139, 92, 246, 0.23);
        }
        
        /* Secondary Button */
        .stButton > button[kind="secondary"] {
            background-color: rgba(255, 255, 255, 0.05);
            color: #F8FAFC !important;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            transition: all 0.2s ease;
        }
        
        .stButton > button[kind="secondary"]:hover {
            background-color: rgba(255, 255, 255, 0.1);
            border-color: rgba(255, 255, 255, 0.2);
            color: #FFFFFF !important;
        }
        
        /* General Buttons (default fallback) */
        .stButton > button {
             border-radius: 10px;
        }

        /* -------------------------------------------------------------
           Cards & Containers
           ------------------------------------------------------------- */
        /* Info/Success/Warning/Error boxes */
        .stAlert {
            background-color: rgba(30, 41, 59, 0.6);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            color: #E2E8F0;
        }
        
        /* Custom Card Class (Usage: <div class="glass-card">...</div>) */
        .glass-card {
            background: rgba(30, 41, 59, 0.4);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.1);
        }

        /* Expander */
        .streamlit-expanderHeader {
            background-color: rgba(255, 255, 255, 0.02) !important;
            border-radius: 8px !important;
            color: #E2E8F0 !important;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: transparent;
        }
        
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            background-color: transparent;
            border: none;
            color: #94A3B8;
            border-radius: 8px;
            font-weight: 500;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background-color: rgba(255, 255, 255, 0.03);
            color: #E2E8F0;
        }
        
        .stTabs [aria-selected="true"] {
            background-color: rgba(139, 92, 246, 0.1) !important;
            color: #8B5CF6 !important;
        }

        /* -------------------------------------------------------------
           Text & Headers
           ------------------------------------------------------------- */
        .gradient-text {
            background: linear-gradient(135deg, #8B5CF6 0%, #38BDF8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-weight: 800;
        }
        
        /* Divider */
        hr {
            border-color: rgba(255, 255, 255, 0.1);
        }

        </style>
    """, unsafe_allow_html=True)
