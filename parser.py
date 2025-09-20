import pandas as pd
import streamlit as st
import re

# -------------------- File Paths for CAP Rounds --------------------
cap_files = {
    "CAP 1": "D:\majorproject\capround1.csv", 
    "CAP 2": "D:\majorproject\capround2.csv",
    "CAP 3": "D:\majorproject\cutoff3.csv"
}

# -------------------- Function to extract city from institute name --------------------
def extract_city(institute_name):
    # Common patterns to extract city
    patterns = [
        r",\s*([^,]+)$",  # Last part after comma
        r"Dist\.\s*([^\s,]+)",  # After Dist.
        r"Tal\.\s*([^\s,]+)",  # After Tal.
        r"in\s*([^\s,]+)",  # After "in"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, institute_name)
        if match:
            return match.group(1).strip()
    
    # Common city names to check for
    major_cities = ["Pune", "Mumbai", "Nagpur", "Nashik", "Aurangabad", "Kolhapur", 
                   "Solapur", "Amravati", "Sangli", "Ahmednagar", "Jalgaon", "Latur"]
    
    for city in major_cities:
        if city in institute_name:
            return city
    
    return "Other"

# -------------------- Streamlit UI --------------------
st.title("🎓 College Predictor - MHT CET & JEE AI Seats")
st.write("Predict your eligible colleges based on percentile, branch, and city.")

# Select CAP round dynamically
cap_round = st.selectbox("Select CAP Round:", options=list(cap_files.keys()))

# -------------------- Load Selected CAP Round Data --------------------
try:
    df = pd.read_csv(cap_files[cap_round], encoding="utf-8")
except UnicodeDecodeError:
    df = pd.read_csv(cap_files[cap_round], encoding="latin1")

# -------------------- Clean Column Names --------------------
df.columns = df.columns.str.replace("\n", " ").str.strip()  # Remove newlines and spaces

# Correct column mapping
column_mapping = {
    "Sr. No": "Sr.No",
    "All India Merit": "Cut Off Merit (Score)",
    "Choice Code": "Choice Code",
    "Institute Name": "Institute",
    "Course Name": "Course Name",
    "Exam(JEE/ MHT-CET)": "Exam",
    "Type": "Type",
    "Seat Type": "Seat Type",
}

df_cleaned = df.rename(columns=column_mapping)

# Drop first row if it contains headers
df_cleaned = df_cleaned.iloc[1:].reset_index(drop=True)

# Extract percentile from "Cut Off Merit (Score)"
df_cleaned["Percentile"] = df_cleaned["Cut Off Merit (Score)"].str.extract(r'\((\d+\.\d+)\)').astype(float)

# Extract city from Institute names
df_cleaned["City"] = df_cleaned["Institute"].apply(extract_city)

# Keep only relevant columns
df_filtered = df_cleaned[["Institute", "Course Name", "Percentile", "Exam", "Seat Type", "City"]]

# Standardize Exam Names
df_filtered["Exam"] = df_filtered["Exam"].replace({"JEE(Main)": "JEE"})

# Get available branches and cities
df_filtered = df_filtered.dropna(subset=["Percentile", "Course Name", "Exam"])
available_branches = sorted(df_filtered["Course Name"].unique().tolist())
available_cities = sorted(df_filtered["City"].unique().tolist())

# -------------------- User Inputs --------------------
col1, col2 = st.columns(2)
with col1:
    percentile_input = st.number_input("Enter Your Percentile:", min_value=0.0, max_value=100.0, step=0.1)
    branch_input = st.selectbox("Select Desired Branch:", options=available_branches)
with col2:
    exam_input = st.radio("Select Exam Type:", options=["MHT CET", "JEE"], horizontal=True)
    city_input = st.multiselect("Select Preferred Cities (leave empty for all):", 
                               options=available_cities, 
                               default=[])

# -------------------- Find Eligible Colleges --------------------
if st.button("Find Colleges"):
    # Filter based on percentile, branch, and exam type
    branch_exam_filtered = df_filtered[
        (df_filtered["Percentile"] <= percentile_input) &
        (df_filtered["Course Name"] == branch_input) &
        (df_filtered["Exam"] == exam_input)
    ]
    
    # Apply city filter if any cities are selected
    if city_input:
        branch_exam_filtered = branch_exam_filtered[branch_exam_filtered["City"].isin(city_input)]

    if not branch_exam_filtered.empty:
        st.write(f"### 🎯 Possible Colleges for {branch_input} ({exam_input}) in {cap_round}:")
        
        # Sort by percentile and display
        result_df = branch_exam_filtered.sort_values(by="Percentile", ascending=False)
        
        # Display in a nicer format
        st.dataframe(result_df[["Institute", "City", "Percentile", "Seat Type"]].reset_index(drop=True))
        
        # Show statistics
        st.write(f"**Found {len(result_df)} colleges matching your criteria**")
        st.write(f"**Highest Percentile in results:** {result_df['Percentile'].max():.2f}")
        st.write(f"**Lowest Percentile in results:** {result_df['Percentile'].min():.2f}")

        # Convert DataFrame to CSV for download
        csv_branch = result_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download College List", 
            data=csv_branch, 
            file_name=f"filtered_colleges_{cap_round}.csv", 
            mime="text/csv"
        )
    else:
        st.warning(f"No matching colleges found for {branch_input} ({exam_input}). Try different criteria!")