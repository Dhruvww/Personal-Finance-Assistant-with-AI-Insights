import xgboost as xgb
import pickle

# Load from pickle
with open("saved_models/global_expense_model.pkl", "rb") as file:
    model = pickle.load(file)

# Save in XGBoost format
model.save_model("saved_model/model.json")

print("Model successfully saved as model.json")
