# import streamlit as st
# import pdfplumber
# import pandas as pd

# # Function to extract tables from PDF and clean them
# def extract_tables_from_pdf(pdf_file):
#     all_data = []
#     previous_header = None  # To store the first row of each page for checking duplicate headers

#     with pdfplumber.open(pdf_file) as pdf:
#         for page in pdf.pages:
#             tables = page.extract_table()
            
#             if tables:
#                 df = pd.DataFrame(tables)
#                 df.dropna(how='all', inplace=True)  # Remove empty rows
#                 df.columns = df.iloc[0]  # Set first row as header
#                 df = df[1:].reset_index(drop=True)  # Remove old header row
                
#                 # Remove header if it repeats from previous pages
#                 if previous_header is not None and df.iloc[0].equals(previous_header):
#                     df = df.iloc[1:]  # Remove the first row if it's a duplicate header
                
#                 previous_header = df.iloc[0]  # Update previous header for next page comparison
#                 all_data.append(df)
    
#     if all_data:
#         final_df = pd.concat(all_data, ignore_index=True)
#         return final_df
#     else:
#         return None

# # Streamlit UI
# st.title("📄 PDF to CSV Converter")

# uploaded_file = st.file_uploader("Upload PDF File", type=["pdf"])

# if uploaded_file:
#     extracted_data = extract_tables_from_pdf(uploaded_file)
    
#     if extracted_data is not None:
#         csv_data = extracted_data.to_csv(index=False).encode('utf-8')
#         st.download_button(
#             label="📥 Download CSV",
#             data=csv_data,
#             file_name="extracted_data.csv",
#             mime="text/csv"
#         )
#     else:
#         st.error("❌ No tables found in the PDF.")
import streamlit as st
import pandas as pd
import json
import io

st.title("📄 JSON to CSV Converter")

# File uploader
uploaded_file = st.file_uploader("Upload your JSON file", type=["json"])

if uploaded_file is not None:
    try:
        # Read and parse the JSON file
        json_data = json.load(uploaded_file)

        # Convert to DataFrame
        df = pd.DataFrame(json_data)

        st.success("JSON file successfully converted to CSV!")
        st.dataframe(df)

        # Convert DataFrame to CSV in memory
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()

        # Download button
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name="converted.csv",
            mime="text/csv"
        )

    except Exception as e:
        st.error(f"Error: {e}")
