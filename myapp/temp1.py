import pandas as pd
import joblib
import os
import pymongo
from xgboost import XGBRegressor
from sklearn.metrics import r2_score
from sklearn.preprocessing import LabelEncoder

# MongoDB connection details
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "Project"
COLLECTION_NAME = "myapp_expanse_user_data"

# Define model directory
MODEL_DIR = "saved_models"
GLOBAL_MODEL_PATH = os.path.join(MODEL_DIR, "global_expense_model.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "label_encoder.pkl")


if os.path.exists(GLOBAL_MODEL_PATH):
    print("✅ Model found")
else:
    print("❌ Model not found")

if os.path.exists(ENCODER_PATH):
    print("✅ Encoder found")
else:
    print("❌ Encoder not found")

try:
    model = joblib.load(GLOBAL_MODEL_PATH)
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
# Ensure the model directory exists
os.makedirs(MODEL_DIR, exist_ok=True)

def get_mongodb_connection():
    """Establish connection to MongoDB."""
    client = pymongo.MongoClient(MONGO_URI)
    db = client[DB_NAME]
    return db[COLLECTION_NAME]

def fetch_expenses_from_db():
    """Fetch expenses data from MongoDB and return as DataFrame."""
    collection = get_mongodb_connection()
    data = list(collection.find({}, {"_id": 0}))  # Exclude MongoDB's _id field
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    df['year_month'] = df['date'].dt.to_period('M')
    return df

def load_global_model():
    """Load the global expense prediction model and label encoder."""
    if os.path.exists(GLOBAL_MODEL_PATH) and os.path.exists(ENCODER_PATH):
        model = joblib.load(GLOBAL_MODEL_PATH)
        label_encoder = joblib.load(ENCODER_PATH)
        return model, label_encoder
    else:
        print("⚠ Model or encoder not found. Train the model first.")
        return None, None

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
    predictions = []
    
    for category, category_data in user_data.groupby('expense_category'):
        next_period = category_data['period'].max() + 1
        
        if category in encoder.classes_:
            category_encoded = encoder.transform([category])[0]
        else:
            print(f"⚠ Warning: Category '{category}' not seen in training data. Assigning -1.")
            category_encoded = -1
        
        input_data = pd.DataFrame({'period': [next_period], 'category_encoded': [category_encoded]})
        predicted_value = model.predict(input_data)[0]
        
        max_expense = category_data['value'].max()
        predicted_value = min(max(round(predicted_value, 2), 0), max_expense)
        
        X = category_data[['period', 'category_encoded']]
        y = category_data['value']
        y_pred_train = model.predict(X)
        r2 = round(r2_score(y, y_pred_train), 4)
        
        predictions.append({
            'user_id': user_id,
            'user_name': user_data['user_name'].iloc[0],
            'expense_category': category,
            'predicted_expense': predicted_value,
            'r2_score': r2,
            'prediction_month': pd.Timestamp.now().date() + pd.offsets.MonthBegin(1)
        })
    
    return predictions

# Fetch dataset from MongoDB
df = fetch_expenses_from_db()
monthly_expenses = df.groupby(['user_id', 'user_name', 'expense_category', 'year_month'])['value'].sum().reset_index()
monthly_expenses['period'] = monthly_expenses.groupby(['user_id', 'expense_category']).cumcount() + 1

# Load or fit Label Encoder
if os.path.exists(ENCODER_PATH):
    encoder = joblib.load(ENCODER_PATH)
else:
    encoder = LabelEncoder()
    encoder.fit(monthly_expenses['expense_category'].astype(str).unique())
    joblib.dump(encoder, ENCODER_PATH)

def encode_category(x):
    x = str(x)  # Ensure string format
    if x in encoder.classes_:
        return encoder.transform([x])[0]
    else:
        print(f"⚠ Warning: Category '{x}' not seen in training data. Assigning -1.")
        return -1

monthly_expenses['category_encoded'] = monthly_expenses['expense_category'].astype(str).apply(encode_category)

# Run prediction
user_id_to_predict = 8   # Change this to any user ID
predictions = predict_expenses_for_user(user_id_to_predict, monthly_expenses)

if predictions:
    predictions_df = pd.DataFrame(predictions)
    predictions_df.to_csv(f'predictions_user_{user_id_to_predict}.csv', index=False)
    print(f"✅ Predictions saved for user {user_id_to_predict}:")
    print(predictions_df)
else:
    print(f"⚠ No predictions generated for user {user_id_to_predict}.")
