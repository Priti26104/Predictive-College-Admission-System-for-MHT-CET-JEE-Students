import pandas as pd
import streamlit as st
import os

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

# -------------------- Data Loading --------------------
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

# -------------------- Streamlit App --------------------
st.title("🎯 JEE Main CAP Round Predictor")
st.markdown("Analyze admission chances across CAP rounds for IIITs & NITs")

# -------------------- User Inputs --------------------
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
if st.button("Analyze Selected CAP Rounds"):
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
                st.dataframe(result_df[["Institute", "Academic Program Name", "Closing Rank"]])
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
                st.dataframe(result_df[["Institute", "Academic Program Name", "Closing Rank"]])
        else:
            st.warning("No NIT options found in selected CAP rounds")