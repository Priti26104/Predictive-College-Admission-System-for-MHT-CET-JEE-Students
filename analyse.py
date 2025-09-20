import pandas as pd
import streamlit as st
import re
import os
from streamlit_option_menu import option_menu
import plotly.express as px

# -------------------- Common Functions --------------------
def extract_city(institute_name, is_pharmacy=False):
    patterns = [
        r",\s*([^,]+)$",
        r"Dist\.\s*([^\s,]+)",
        r"Tal\.\s*([^\s,]+)",
        r"in\s*([^\s,]+)",
        r"at\s*([^\s,]+)",
    ]
    
    for pattern in patterns:
        match = re.search(pattern, institute_name)
        if match:
            return match.group(1).strip()
    
    cities = ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Kolhapur", 
             "Solapur", "Amravati", "Sangli", "Ahmednagar", "Jalgaon", "Latur"]
    
    for city in cities:
        if city in institute_name:
            return city
    
    return "Other"

# -------------------- Data Loading Functions --------------------
def load_engineering_data(cap_round):
    files = {
        "CAP 1": "D:\majorproject\capround1.csv",
        "CAP 2": "D:\majorproject\capround2.csv",
        "CAP 3": "D:\majorproject\capround3.csv"
    }
    try:
        df = pd.read_csv(files[cap_round], encoding="utf-8")
    except:
        df = pd.read_csv(files[cap_round], encoding="latin1")
    
    df.columns = df.columns.str.replace("\n", " ").str.strip()
    
    column_mapping = {
        "Sr. No": "Rank",
        "All India Merit": "Score",
        "Choice Code": "College_Code",
        "Institute Name": "Institute",
        "Course Name": "Course",
        "Exam(JEE/ MHT-CET)": "Exam",
        "Seat Type": "Seat_Type",
    }
    df = df.rename(columns=column_mapping)
    
    df["Percentile"] = df["Score"].str.extract(r'\((\d+\.\d+)\)').astype(float)
    df["City"] = df["Institute"].apply(lambda x: extract_city(x))
    df["Exam"] = df["Exam"].replace({"JEE(Main)": "JEE"})
    
    return df[["Institute", "Course", "Percentile", "Exam", "Seat_Type", "City"]].dropna()

def load_pharmacy_data(cap_round):
    files = {
        "CAP 1": "D:\majorproject\P_cap1.csv",
        "CAP 2": "D:\majorproject\p_cap2.csv",
        "CAP 3": "D:\majorproject\P_cap3.csv"
    }
    try:
        df = pd.read_csv(files[cap_round], encoding="utf-8")
    except:
        df = pd.read_csv(files[cap_round], encoding="latin1")
    
    df.columns = df.columns.str.replace("\n", " ").str.strip()
    
    column_mapping = {
        "Sr. No": "Rank",
        "All India Merit (NEET Score)": "NEET_Score",
        "Choice Code": "College_Code",
        "Institute Name": "Institute",
        "Course Name": "Course"
    }
    df = df.rename(columns=column_mapping)
    
    df[["Rank", "Percentile"]] = df["NEET_Score"].str.extract(r'(\d+)\s*\((\d+\.\d+)\)')
    df["Rank"] = df["Rank"].astype(int)
    df["Percentile"] = df["Percentile"].astype(float)
    df["City"] = df["Institute"].apply(lambda x: extract_city(x, True))
    
    return df[["Institute", "City", "Percentile", "Rank", "College_Code", "Course"]]

@st.cache_data
def load_csv_data(path):
    if not os.path.exists(path):
        st.warning(f"File not found: {path}. Using sample data instead.")
        return pd.DataFrame({
            "Institute": ["Sample IIIT", "Sample NIT"],
            "Branch": ["Computer Science", "Electrical"],
            "Closing Rank": [10000, 20000],
            "Category": ["OPEN", "OBC-NCL"],
            "Gender": ["Gender-Neutral", "Female-only"],
        })
    try:
        return pd.read_csv(path)
    except Exception as e:
        st.error(f"Error loading {path}: {str(e)}")
        return pd.DataFrame()

@st.cache_data
def load_all_cap_data():
    iiit_data = {}
    nit_data = {}
    
    for round_name, path in IIIT_CAP_PATHS.items():
        df = load_csv_data(path)
        if not df.empty:
            iiit_data[round_name] = df
    
    for round_name, path in NIT_CAP_PATHS.items():
        df = load_csv_data(path)
        if not df.empty:
            nit_data[round_name] = df
    
    return iiit_data, nit_data

# -------------------- Configuration --------------------
IIIT_CAP_PATHS = {
    "CAP Round 1": "IIITcap1.csv",  # Update paths as needed
    "CAP Round 2": "IIITcap2.csv",
    "CAP Round 3": "IIITcap3.csv",
}

NIT_CAP_PATHS = {
    "CAP Round 1": "nitcap1.csv",
    "CAP Round 2": "nitcap2.csv",
    "CAP Round 3": "nitcap3.csv",
    "CAP Round 4": "nitcap4.csv",
    "CAP Round 5": "nitcap5.csv",
}

# -------------------- UI Configuration --------------------
st.set_page_config(
    page_title="EduPredict Pro",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS with better color contrast and visibility
# -------------------- Dark Theme CSS --------------------
st.markdown("""
<style>
    /* Main content area */
    .main {
        background-color: #121212 !important;
        color: white !important;
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background-color: #1a1a1a !important;
        color: white !important;
    }
    
    /* Text elements */
    p, h1, h2, h3, h4, h5, h6, div, span, .stMarkdown, .stText {
        color: white !important;
    }
    
    /* Sidebar text */
    .sidebar .sidebar-content .st-b7, 
    .sidebar .sidebar-content .stMarkdown,
    .sidebar .sidebar-content .stText {
        color: white !important;
    }
    
    /* Cards and containers */
    .predictor-card {
        border-radius: 12px;
        box-shadow: 0 6px 12px 0 rgba(0,0,0,0.15);
        padding: 25px;
        margin-bottom: 25px;
        background-color: #1e1e1e !important;
        border-left: 5px solid #3498db;
        color: white !important;
    }
    
    /* Headers */
    .header {
        color: #3498db !important;
        padding-bottom: 12px;
        border-bottom: 3px solid #3498db;
        font-weight: 600;
    }
    
    /* Tables */
    .stDataFrame, .dataframe {
        width: 100% !important;
        color: white !important;
    }
    
    /* Form elements */
    .stTextInput, .stNumberInput, .stSelectbox, .stRadio, .stMultiselect {
        background-color: #2d2d2d !important;
        color: white !important;
        border: 1px solid #444 !important;
    }
    
    /* Input labels */
    .stTextInput label, .stNumberInput label, .stSelectbox label, .stRadio label, .stMultiselect label {
        color: white !important;
    }
    
    /* Fix Streamlit's default widget colors */
    .css-1aumxhk {
        background-color: #1a1a1a !important;
        background-image: none;
        color: white !important;
    }
    
    .css-1v3fvcr {
        padding: 1.5rem;
        color: white !important;
        background-color: #1e1e1e !important;
    }
    
    /* Alert messages */
    .stAlert .st-b7 {
        color: #27ae60 !important;
    }
    .stAlert .st-bw {
        color: #e67e22 !important;
    }
    .stAlert .st-bx {
        color: #e74c3c !important;
    }
    
    /* Expandable sections */
    .stExpander {
        background-color: #1e1e1e !important;
        border: 1px solid #444 !important;
        border-radius: 8px;
        color: white !important;
    }
    
    .stExpander label {
        color: white !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #2d2d2d !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 10px 20px;
        color: white !important;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #3498db !important;
        color: white !important;
    }
    
    /* Buttons */
    .stButton button {
        background-color: #3498db !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 500 !important;
    }
    
    .stButton button:hover {
        background-color: #2980b9 !important;
    }
    
    /* Dataframe styling */
    .dataframe {
        font-size: 14px !important;
        background-color: #1e1e1e !important;
    }
    
    .dataframe th {
        background-color: #3498db !important;
        color: white !important;
    }
    
    .dataframe tr:nth-child(even) {
        background-color: #2d2d2d !important;
    }
    
    .dataframe tr:hover {
        background-color: #3d3d3d !important;
    }
    
    /* Plotly chart styling */
    .js-plotly-plot .plotly, .js-plotly-plot .plotly div {
        background-color: #1e1e1e !important;
    }
    
    .gtitle, .xtitle, .ytitle, .legendtext {
        fill: white !important;
    }
    
    .xtick text, .ytick text {
        fill: white !important;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- Main App --------------------
with st.sidebar:
    selected = option_menu(
        "EduPredict Pro",
        ["Dashboard", "Engineering Predictor", "Pharmacy Predictor", "JEE Main Predictor", "College Analytics"],
        icons=["speedometer2", "cpu", "capsule", "trophy", "graph-up"],
        menu_icon="book",
        default_index=0,
        styles={
            "container": {
                "padding": "8px", 
                "background-color": "#2c3e50",
                "border-radius": "10px"
            },
            "icon": {
                "color": "#3498db", 
                "font-size": "20px"
            }, 
            "nav-link": {
                "font-size": "16px", 
                "text-align": "left", 
                "margin": "5px 0",
                "color": "#ecf0f1",
                "background-color": "#2c3e50",
                "border-radius": "8px",
                "padding": "10px 15px"
            },
            "nav-link-selected": {
                "background-color": "#3498db",
                "color": "white",
                "font-weight": "500",
                "box-shadow": "0 2px 5px rgba(0,0,0,0.2)"
            },
        }
    )

if selected == "Dashboard":
    st.title("🎓 EduPredict Pro - College Admission Dashboard")
    st.markdown("""
    <div class="predictor-card">
        <h3 class="header">Welcome to EduPredict Pro</h3>
        <p style="font-size: 16px; line-height: 1.6;">Your comprehensive solution for engineering and pharmacy college predictions based on entrance exam scores.</p>
        <p style="font-size: 16px; line-height: 1.6;">Use the sidebar to navigate between different predictors and analytics.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="predictor-card">
            <h4 class="header">Engineering Colleges</h4>
            <p style="font-size: 15px; line-height: 1.6;">Predict engineering colleges based on MHT-CET or JEE scores</p>
            <ul style="font-size: 15px; line-height: 1.8;">
                <li>Filter by branch, percentile, and city</li>
                <li>View cutoff trends</li>
                <li>Compare multiple CAP rounds</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="predictor-card">
            <h4 class="header">Pharmacy Colleges</h4>
            <p style="font-size: 15px; line-height: 1.6;">Predict pharmacy colleges based on NEET scores</p>
            <ul style="font-size: 15px; line-height: 1.8;">
                <li>Filter by course type and rank/percentile</li>
                <li>View college distributions</li>
                <li>Download filtered results</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="predictor-card">
        <h4 class="header">Key Features</h4>
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px;">
            <div style="padding: 15px; border-left: 5px solid #3498db; background-color: #f8f9fa; border-radius: 8px;">
                <h5 style="color: #2980b9;">Multi-CAP Round Analysis</h5>
                <p style="font-size: 14px;">Compare across all CAP rounds</p>
            </div>
            <div style="padding: 15px; border-left: 5px solid #e74c3c; background-color: #f8f9fa; border-radius: 8px;">
                <h5 style="color: #c0392b;">City-wise Filtering</h5>
                <p style="font-size: 14px;">Find colleges in preferred locations</p>
            </div>
            <div style="padding: 15px; border-left: 5px solid #2ecc71; background-color: #f8f9fa; border-radius: 8px;">
                <h5 style="color: #27ae60;">Interactive Visualizations</h5>
                <p style="font-size: 14px;">Explore data with charts and graphs</p>
            </div>
            <div style="padding: 15px; border-left: 5px solid #9b59b6; background-color: #f8f9fa; border-radius: 8px;">
                <h5 style="color: #8e44ad;">JEE Main Predictor</h5>
                <p style="font-size: 14px;">Analyze IIIT & NIT admissions</p>
            </div>
            <div style="padding: 15px; border-left: 5px solid #f39c12; background-color: #f8f9fa; border-radius: 8px;">
                <h5 style="color: #d35400;">Detailed Analytics</h5>
                <p style="font-size: 14px;">Comprehensive college statistics</p>
            </div>
            <div style="padding: 15px; border-left: 5px solid #1abc9c; background-color: #f8f9fa; border-radius: 8px;">
                <h5 style="color: #16a085;">Data Export</h5>
                <p style="font-size: 14px;">Download filtered results</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

elif selected == "Engineering Predictor":
    st.title(" 🏗 Engineering College Predictor")
    
    with st.expander("📌 How to use this predictor", expanded=True):
        st.markdown("""
        <div style="font-size: 15px; line-height: 1.8;">
            <ol>
                <li>Select the CAP round you're interested in</li>
                <li>Enter your percentile/score</li>
                <li>Choose your desired engineering branch</li>
                <li>Select your exam type (MHT-CET or JEE)</li>
                <li>Optionally filter by preferred cities</li>
                <li>Click "Find Colleges" to see your results</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        cap_round = st.selectbox("Select CAP Round:", ["CAP 1", "CAP 2", "CAP 3"])
        
        try:
            eng_df = load_engineering_data(cap_round)
            
            available_branches = sorted(eng_df["Course"].unique().tolist())
            available_cities = sorted(eng_df["City"].unique().tolist())
            
            with st.form("eng_pred_form"):
                col1, col2 = st.columns(2)
                with col1:
                    percentile = st.number_input("Your Percentile:", min_value=0.0, max_value=100.0, step=0.1, format="%.1f")
                    branch = st.selectbox("Desired Branch:", options=available_branches)
                with col2:
                    exam = st.radio("Exam Type:", options=["MHT CET", "JEE"], horizontal=True)
                    cities = st.multiselect("Preferred Cities:", options=available_cities)
                
                submitted = st.form_submit_button("Find Colleges", use_container_width=True)
                
                if submitted:
                    filtered = eng_df[
                        (eng_df["Percentile"] <= percentile) &
                        (eng_df["Course"] == branch) &
                        (eng_df["Exam"] == exam)
                    ]
                    
                    if len(cities) > 0:
                        filtered = filtered[filtered["City"].isin(cities)]
                    
                    if not filtered.empty:
                        filtered = filtered.sort_values("Percentile", ascending=False)
                        
                        st.success(f"Found {len(filtered)} colleges matching your criteria")
                        
                        # Display results with Plotly
                        fig = px.bar(
                            filtered.head(20),
                            x="Institute",
                            y="Percentile",
                            color="City",
                            hover_data=["Seat_Type"],
                            title=f"Top Colleges for {branch} ({exam})",
                            color_discrete_sequence=px.colors.qualitative.Pastel
                        )
                        fig.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(color="#ffffff")
                        )
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Detailed table view with expanded width
                        st.markdown("### College Results")
                        st.dataframe(
                            filtered[["Institute", "City", "Percentile", "Seat_Type"]],
                            use_container_width=True,
                            height=min(400, len(filtered) * 35 + 40)
                        )
                        
                        # Download option
                        csv = filtered.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            "Download Results",
                            csv,
                            f"engineering_colleges_{branch}_{cap_round}.csv",
                            "text/csv",
                            use_container_width=True
                        )
                    else:
                        st.warning("No colleges found matching your criteria")
            
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")

elif selected == "Pharmacy Predictor":
    st.title("💊 Pharmacy College Predictor")
    
    with st.expander("📌 How to use this predictor", expanded=True):
        st.markdown("""
        <div style="font-size: 15px; line-height: 1.8;">
            <ol>
                <li>Select the CAP round you're interested in</li>
                <li>Enter your NEET percentile or rank</li>
                <li>Choose your desired course (Pharmacy/Pharm D)</li>
                <li>Optionally filter by preferred cities</li>
                <li>Click "Find Colleges" to see your results</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        cap_round = st.selectbox("Select CAP Round:", ["CAP 1", "CAP 2", "CAP 3"])
        
        try:
            pharma_df = load_pharmacy_data(cap_round)
            
            available_courses = sorted(pharma_df["Course"].unique().tolist())
            available_cities = sorted(pharma_df["City"].unique().tolist())
            
            with st.form("pharma_pred_form"):
                col1, col2 = st.columns(2)
                with col1:
                    percentile = st.number_input("Your NEET Percentile:", min_value=0.0, max_value=100.0, step=0.1, format="%.1f")
                    rank = st.number_input("Your NEET Rank (optional):", min_value=1, value=None)
                with col2:
                    course = st.selectbox("Desired Course:", options=available_courses)
                    cities = st.multiselect("Preferred Cities:", options=available_cities)
                
                submitted = st.form_submit_button("Find Colleges", use_container_width=True)
                
                if submitted:
                    if rank:
                        filtered = pharma_df[
                            (pharma_df["Rank"] >= rank) &
                            (pharma_df["Course"] == course)
                        ]
                    else:
                        filtered = pharma_df[
                            (pharma_df["Percentile"] <= percentile) &
                            (pharma_df["Course"] == course)
                        ]
                    
                    if len(cities) > 0:
                        filtered = filtered[filtered["City"].isin(cities)]
                    
                    if not filtered.empty:
                        sort_by = "Rank" if rank else "Percentile"
                        ascending = True if rank else False
                        filtered = filtered.sort_values(sort_by, ascending=ascending)
                        
                        st.success(f"Found {len(filtered)} colleges matching your criteria")
                        
                        # Visualize results
                        fig = px.scatter(
                            filtered.head(50),
                            x="Institute",
                            y="Percentile" if not rank else "Rank",
                            color="City",
                            size_max=20,
                            title=f"Pharmacy Colleges for {course}",
                            color_discrete_sequence=px.colors.qualitative.Pastel
                        )
                        fig.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(color="#2c3e50")
                        )
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Detailed table view with expanded width
                        st.markdown("### College Results")
                        st.dataframe(
                            filtered[["Institute", "City", "Percentile", "Rank"]],
                            use_container_width=True,
                            height=min(400, len(filtered) * 35 + 40)
                        )
                        
                        # Download option
                        csv = filtered.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            "Download Results",
                            csv,
                            f"pharmacy_colleges_{course}_{cap_round}.csv",
                            "text/csv",
                            use_container_width=True
                        )
                    else:
                        st.warning("No colleges found matching your criteria")
            
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")

elif selected == "JEE Main Predictor":
    st.title("🎯 JEE Main CAP Round Predictor")
    st.markdown("Analyze admission chances across CAP rounds for IIITs & NITs")
    
    with st.expander("📌 How to use this predictor", expanded=True):
        st.markdown("""
        <div style="font-size: 15px; line-height: 1.8;">
            <ol>
                <li>Enter your JEE Main rank</li>
                <li>Select your category and gender</li>
                <li>Choose your preferred branch</li>
                <li>Select which CAP rounds to analyze</li>
                <li>Click the analyze button to see results</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        jee_rank = st.number_input(
            "Your JEE Main Rank:", 
            min_value=1, 
            max_value=500000, 
            value=25000,
            help="Enter your All India Rank (AIR)"
        )
        
        institute_type = st.radio(
            "Institute Type:",
            ["IIITs", "NITs", "Both"],
            index=2,
            horizontal=True
        )
        
        selected_rounds = st.multiselect(
            "Select CAP Rounds to Analyze:",
            list(IIIT_CAP_PATHS.keys()),
            default=["CAP Round 1", "CAP Round 3"],
            help="Compare multiple rounds to see trends"
        )

    with col2:
        category = st.selectbox(
            "Category:",
            ["OPEN", "OBC-NCL", "SC", "ST", "EWS"],
            index=0
        )
        
        gender = st.selectbox(
            "Gender:",
            ["Gender-Neutral", "Female-only"],
            index=0
        )

        branch = st.selectbox(
            "Preferred Branch:",
            ["Computer Science", "Electrical", "Mechanical", "Civil", "All Branches"],
            index=0
        )

    # -------------------- Main Analysis --------------------
    if st.button("Analyze Selected CAP Rounds", use_container_width=True):
        iiit_data, nit_data = load_all_cap_data()
        
        if not selected_rounds:
            st.warning("Please select at least one CAP round")
            st.stop()
        
        # -------------------- IIIT Analysis --------------------
        if institute_type in ["IIITs", "Both"]:
            st.subheader("🏛 IIIT Analysis")
            iiit_results = {}
            
            for round_name in selected_rounds:
                if round_name in iiit_data:
                    df = iiit_data[round_name]
                    filtered = df[
                        (df["Closing Rank"] >= jee_rank) &
                        (df["Seat Type"] == category) &
                        (df["Gender"] == gender)
                    ]
                    
                    if branch != "All Branches":
                        filtered = filtered[
                            filtered["Academic Program Name"].str.contains(branch, case=False)
                        ]
                    
                    if not filtered.empty:
                        iiit_results[round_name] = filtered.sort_values("Closing Rank")
            
            if iiit_results:
                for round_name, result_df in iiit_results.items():
                    st.markdown(f"**{round_name} - {len(result_df)} Options**")
                    st.dataframe(
                        result_df[["Institute", "Academic Program Name", "Closing Rank"]],
                        use_container_width=True,
                        height=min(400, len(result_df) * 35 + 40)
                    )
            else:
                st.warning("No IIIT options found in selected CAP rounds")

        # -------------------- NIT Analysis --------------------
        if institute_type in ["NITs", "Both"]:
            st.subheader("🏫 NIT Analysis")
            nit_results = {}
            
            for round_name in selected_rounds:
                if round_name in nit_data:
                    df = nit_data[round_name]
                    filtered = df[
                        (df["Closing Rank"] >= jee_rank) &
                        (df["Seat Type"] == category) &
                        (df["Gender"] == gender)
                    ]
                    
                    if branch != "All Branches":
                        filtered = filtered[
                            filtered["Academic Program Name"].str.contains(branch, case=False)
                        ]
                    
                    if not filtered.empty:
                        nit_results[round_name] = filtered.sort_values("Closing Rank")
            
            if nit_results:
                for round_name, result_df in nit_results.items():
                    st.markdown(f"**{round_name} - {len(result_df)} Options**")
                    st.dataframe(
                        result_df[["Institute", "Academic Program Name", "Closing Rank"]],
                        use_container_width=True,
                        height=min(400, len(result_df) * 35 + 40)
                    )
            else:
                st.warning("No NIT options found in selected CAP rounds")

elif selected == "College Analytics":
    st.title("📊 College Analytics")
    
    tab1, tab2 = st.tabs(["Engineering Analytics", "Pharmacy Analytics"])
    
    with tab1:
        st.subheader("Engineering College Trends")
        
        cap_round = st.selectbox("Select CAP Round for Engineering:", ["CAP 1", "CAP 2", "CAP 3"])
        
        try:
            eng_df = load_engineering_data(cap_round)
            
            col1, col2 = st.columns(2)
            with col1:
                # Branch distribution
                branch_counts = eng_df["Course"].value_counts().reset_index()
                branch_counts.columns = ["Branch", "Count"]
                fig1 = px.pie(
                    branch_counts, 
                    values="Count", 
                    names="Branch", 
                    title="Branch Distribution",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig1.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color="#2c3e50")
                )
                st.plotly_chart(fig1, use_container_width=True)
            
            with col2:
                # City distribution
                city_counts = eng_df["City"].value_counts().reset_index()
                city_counts.columns = ["City", "Count"]
                fig2 = px.bar(
                    city_counts, 
                    x="City", 
                    y="Count", 
                    title="City-wise College Distribution",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig2.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color="#2c3e50")
                )
                st.plotly_chart(fig2, use_container_width=True)
            
            # Percentile trends by branch
            selected_branches = st.multiselect(
                "Select branches to compare:",
                options=eng_df["Course"].unique(),
                default=["Computer Engineering", "Mechanical Engineering", "Electronics and Telecommunication Engg"]
            )
            
            if selected_branches:
                filtered = eng_df[eng_df["Course"].isin(selected_branches)]
                fig3 = px.box(
                    filtered, 
                    x="Course", 
                    y="Percentile", 
                    title="Percentile Distribution by Branch",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig3.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color="#2c3e50")
                )
                st.plotly_chart(fig3, use_container_width=True)
        
        except Exception as e:
            st.error(f"Error loading engineering data: {str(e)}")
    
    with tab2:
        st.subheader("Pharmacy College Trends")
        
        cap_round = st.selectbox("Select CAP Round for Pharmacy:", ["CAP 1", "CAP 2", "CAP 3"])
        
        try:
            pharma_df = load_pharmacy_data(cap_round)
            
            col1, col2 = st.columns(2)
            with col1:
                # Course distribution
                course_counts = pharma_df["Course"].value_counts().reset_index()
                course_counts.columns = ["Course", "Count"]
                fig1 = px.pie(
                    course_counts, 
                    values="Count", 
                    names="Course", 
                    title="Course Distribution",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig1.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color="#2c3e50")
                )
                st.plotly_chart(fig1, use_container_width=True)
            
            with col2:
                # City distribution
                city_counts = pharma_df["City"].value_counts().reset_index()
                city_counts.columns = ["City", "Count"]
                fig2 = px.bar(
                    city_counts, 
                    x="City", 
                    y="Count", 
                    title="City-wise College Distribution",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig2.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color="#2c3e50")
                )
                st.plotly_chart(fig2, use_container_width=True)
            
            # Percentile vs Rank analysis
            fig3 = px.scatter(
                pharma_df,
                x="Rank",
                y="Percentile",
                color="Course",
                hover_name="Institute",
                title="Rank vs Percentile Distribution",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig3.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#2c3e50")
            )
            st.plotly_chart(fig3, use_container_width=True)
        
        except Exception as e:
            st.error(f"Error loading pharmacy data: {str(e)}")