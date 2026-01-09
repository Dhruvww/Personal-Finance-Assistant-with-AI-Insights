import pandas as pd
import joblib
import os
from pymongo import MongoClient
from xgboost import XGBRegressor
from sklearn.metrics import r2_score
from sklearn.preprocessing import LabelEncoder
import django

# Set up Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")  # Change "Project" to your actual project name
django.setup()

from myapp.models import Ex_Pridict

# Database connection details
MONGO_URI = "mongodb://localhost:27017"  # Change if using a remote DB
DB_NAME = "Project"
COLLECTION_NAME = "myapp_Ex2"
PREDICTION_COLLECTION = "expanse_pridict"

# Define model directory
MODEL_DIR = "saved_models1"
GLOBAL_MODEL_PATH = os.path.join(MODEL_DIR, "global_expense_model.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "label_encoder.pkl")

# Connect to MongoDB
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]
prediction_collection = db[PREDICTION_COLLECTION]


def load_global_model():
    """Load the global expense prediction model and label encoder."""
    if os.path.exists(GLOBAL_MODEL_PATH) and os.path.exists(ENCODER_PATH):
        model = joblib.load(GLOBAL_MODEL_PATH)
        label_encoder = joblib.load(ENCODER_PATH)
        return model, label_encoder
    else:
        print("⚠ Model or encoder not found. Train the model first.")
        return None, None


def fetch_expense_data():
    """Fetch input data from myapp_Ex2 collection."""
    data = list(collection.find())
    if not data:
        print("⚠ No expense data found in MongoDB.")
        return pd.DataFrame()
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    df['year_month'] = df['date'].dt.to_period('M')
    return df


def predict_expenses_for_user(user_id, monthly_expenses):
    """Predict next month's expenses for a given user using the saved global model."""
    model, encoder = load_global_model()
    if model is None or encoder is None:
        return []

    user_data = monthly_expenses[monthly_expenses['user_id'] == user_id]
    if user_data.empty:
        print(f"⚠ No past data found for user {user_id}. Cannot predict.")
        return []

    user_data = user_data.sort_values(['year_month']).tail(12)
    X = user_data[['period', 'category_encoded']]
    y = user_data['value']

    predictions = []
    for category, category_data in user_data.groupby('expense_category'):
        next_period = category_data['period'].max() + 1
        category_encoded = encoder.transform([category])[0] if category in encoder.classes_ else -1
        predicted_value = \
        model.predict(pd.DataFrame({'period': [next_period], 'category_encoded': [category_encoded]}))[0]
        max_expense = user_data['max_expense'].max()
        predicted_value = min(max(round(predicted_value, 2), 0), max_expense)
        r2 = round(r2_score(y, model.predict(X)), 4)
        predictions.append({
            'user_id': user_id,
            'user_name': user_data['user_name'].iloc[0],
            'expense_category': category,
            'predicted_expense': predicted_value,
            'r2_score': r2,
            'prediction_month': pd.Timestamp.now().date() + pd.offsets.MonthBegin(1)
        })
    return predictions


# Fetch and preprocess data
df = fetch_expense_data()
if df.empty:
    exit()

df_grouped = df.groupby(['user_id', 'user_name', 'expense_category', 'year_month'])['value'].sum().reset_index()
df_grouped['period'] = df_grouped.groupby(['user_id', 'expense_category']).cumcount() + 1

df_grouped['category_encoded'] = LabelEncoder().fit_transform(df_grouped['expense_category'])
max_expense_per_user = df_grouped.groupby('user_id')['value'].max().reset_index().rename(
    columns={'value': 'max_expense'})
df_grouped = df_grouped.merge(max_expense_per_user, on=['user_id'], how='left')

# Run prediction
user_id_to_predict = 8  # Change this to any user ID
predictions = predict_expenses_for_user(user_id_to_predict, df_grouped)
if predictions:
    prediction_collection.insert_many(predictions)
    print(f"✅ Predictions saved in MongoDB for user {user_id_to_predict}.")
else:
    print(f"⚠ No predictions generated for user {user_id_to_predict}.")
