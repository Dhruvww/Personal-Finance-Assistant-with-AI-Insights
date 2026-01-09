import pandas as pd
import joblib
import os
from xgboost import XGBRegressor
from sklearn.metrics import r2_score
from sklearn.preprocessing import LabelEncoder
import django
from pymongo import MongoClient

# Set up Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Project.settings")  # Change "PFT" to your actual project name
django.setup()

from myapp.models import Ex_Pridict

# Database connection details
MONGO_URI = "mongodb://localhost:27017"  # Change if using a remote DB
DB_NAME = "Project"
COLLECTION_NAME = "Expanse"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

# Define model directory
MODEL_DIR = "saved_models1"
GLOBAL_MODEL_PATH = os.path.join(MODEL_DIR, "global_expense_model.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "label_encoder.pkl")


def load_global_model():
    """Load the global expense prediction model and label encoder."""
    if os.path.exists(GLOBAL_MODEL_PATH) and os.path.exists(ENCODER_PATH):
        model = joblib.load(GLOBAL_MODEL_PATH)
        label_encoder = joblib.load(ENCODER_PATH)
        return model, label_encoder
    else:
        print("⚠ Model or encoder not found. Train the model first.")
        return None, None


def predict_expenses_for_user(user_id, user_monthly_expenses):
    """Predict next month's expenses for a given user using the saved global model."""
    model, encoder = load_global_model()

    if model is None or encoder is None:
        return []

    user_data = user_monthly_expenses.copy()

    if user_data.empty:
        print(f"⚠ No past data found for user {user_id}. Cannot predict.")
        return []

    user_data = user_data.sort_values(['year_month']).tail(12)
    predictions = []

    for category, category_data in user_data.groupby('expense_category'):
        next_period = category_data['period'].max() + 1

        if category in encoder.classes_:
            category_encoded = encoder.transform([category])[0]
        else:
            print(f"⚠ Warning: Category '{category}' not seen in training data. Assigning -1.")
            category_encoded = -1

        X_pred = pd.DataFrame({'period': [next_period], 'category_encoded': [category_encoded]})
        predicted_value = model.predict(X_pred)[0]
        max_expense = category_data['value'].max()
        predicted_value = min(max(round(predicted_value, 2), 0), max_expense)

        prediction_record = {
            'user_id': user_id,
            'user_name': user_data['user_name'].iloc[0],
            'expanse_category': category,
            'predicted_expense': predicted_value,
            'prediction_month': pd.Timestamp.now().date() + pd.offsets.MonthBegin(1)
        }

        predictions.append(prediction_record)
        # Convert predicted_expense to a standard Python float
        for record in predictions:
            record["predicted_expense"] = float(record["predicted_expense"])  # Ensure float type
            record.pop("_id", None)  # Remove existing _id to avoid duplication

            # Use update_one() to avoid duplicates and allow updates
            collection.update_one(
                {
                    "user_id": record["user_id"],
                    "user_name": record["user_name"],
                    "expanse_category": record["expanse_category"],
                    "prediction_month": record["prediction_month"]
                },
                {"$set": record},  # Update with new data
                upsert=True  # Insert if not found
            )

        # collection.insert_one(prediction_record)  # Insert into MongoDB

    return predictions


# Load dataset
df = pd.read_csv('expenses_data2.csv')
df['date'] = pd.to_datetime(df['date'])
df['year_month'] = df['date'].dt.to_period('M')
print(db.name)
print(collection.name)
print(df.columns)
# Preprocess dataset
monthly_expenses = df.groupby(['user_id', 'user_name', 'expense_category', 'year_month'])['value'].sum().reset_index()
# monthly_expenses = df.groupby(['user_id', 'user_name', 'expanse_category', 'year_month'])['value'].sum().reset_index()
monthly_expenses['period'] = monthly_expenses.groupby(['user_id', 'expense_category']).cumcount() + 1

# Load or create Label Encoder
if os.path.exists(ENCODER_PATH):
    encoder = joblib.load(ENCODER_PATH)
else:
    encoder = LabelEncoder()
    monthly_expenses['category_encoded'] = encoder.fit_transform(monthly_expenses['expanse_category'])
    joblib.dump(encoder, ENCODER_PATH)

monthly_expenses['category_encoded'] = monthly_expenses['expense_category'].apply(
    lambda x: encoder.transform([x])[0] if x in encoder.classes_ else -1
)

# Run prediction
user_id_to_predict = "Sahil"
user_monthly_expenses = monthly_expenses[monthly_expenses['user_name'] == user_id_to_predict].copy()

predictions = predict_expenses_for_user(user_id_to_predict, user_monthly_expenses)

if predictions:
    print(f"✅ Predictions saved for user {user_id_to_predict} into MongoDB.")
else:
    print(f"⚠ No predictions generated for user {user_id_to_predict}.")
