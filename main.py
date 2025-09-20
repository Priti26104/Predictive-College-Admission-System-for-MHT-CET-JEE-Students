import pandas as pd

# Load the uploaded CSV file
file_path = r"C:\Users\vadde\Downloads\2019ENGG_CAP1_AI_CutOff (1).csv"

# Read the CSV file
df = pd.read_csv(file_path)

# Display the first few rows to understand the structure
df.head()
# Attempt to read the file with a different encoding
try:
    df = pd.read_csv(file_path, encoding="ISO-8859-1")
    df.head()
except Exception as e:
    str(e)

