import pandas as pd
from pymongo import MongoClient
from datetime import datetime
import os
import random
from bson import ObjectId  # Import ObjectId to generate unique MongoDB IDs

# Connect to MongoDB
client = MongoClient('mongodb://localhost:27017/')  # Use correct MongoDB URI
db = client['Project']  # Replace with your database name
collection = db['myapp_expanse_user_data_goal']  # Replace with your collection name

# Define CSV file path
csv_file_path = '1111.csv'  # Update with the correct path

# Check if the file exists
if not os.path.exists(csv_file_path):
    print(f"File not found at: {csv_file_path}")
    exit()  # Stop execution if the file is missing

print(f"File found at: {csv_file_path}")

# Read CSV into DataFrame
df = pd.read_csv(csv_file_path)

# Print first few rows for debugging
print("CSV Data Preview:")
print(df.head())

# Strip spaces from column names to avoid errors due to extra spaces
df.columns = df.columns.str.strip()

# Handle missing "date" column (Rename 'Start Date' to 'date')
if 'Start Date' in df.columns:
    df.rename(columns={"Start Date": "date"}, inplace=True)

# Convert 'date' column to datetime format
if 'date' in df.columns:
    df['date'] = pd.to_datetime(df['date'], format='%d/%m/%Y', errors='coerce')

    # Fill missing dates with a random date in 2024
    def random_2024_date():
        return datetime(2024, random.randint(1, 12), 1)  # 1st day of a random month in 2024

    df.loc[df['date'].isna(), 'date'] = df['date'].apply(lambda x: random_2024_date() if pd.isna(x) else x)

# Convert "End Date" if it exists
if 'End Date' in df.columns:
    df.rename(columns={"End Date": "end_date"}, inplace=True)
    df['end_date'] = pd.to_datetime(df['end_date'], format='%d/%m/%Y', errors='coerce')

# Convert dates to Python datetime for MongoDB compatibility
for col in ['date', 'end_date']:
    if col in df.columns:
        df[col] = df[col].apply(lambda x: x.to_pydatetime() if pd.notna(x) else None)

# Replace NaN values with None for MongoDB compatibility
df = df.where(pd.notna(df), None)

# Ensure a unique "_id" for MongoDB
if '_id' not in df.columns:
    df['_id'] = [ObjectId() for _ in range(len(df))]  # Generate unique ObjectIds

# Convert DataFrame to list of dictionaries for MongoDB insertion
records = df.to_dict(orient='records')

# Print sample records for debugging
print("Sample Records for Insertion:")
print(records[:5])  # Print first 5 records

# Insert data into MongoDB
if records:
    try:
        collection.insert_many(records, ordered=False)  # ordered=False allows partial insertions
        print(f"Successfully imported {len(records)} records into MongoDB.")
    except Exception as e:
        print("Error inserting records:", e)
else:
    print("No records to insert.")
