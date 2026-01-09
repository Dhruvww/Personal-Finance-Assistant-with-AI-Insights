import pickle
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor

# ✅ Load training data
df = pd.read_csv("1111.csv")

# ✅ Define feature columns (NO Start/End Date, NO User ID)
feature_columns = ["Income", "Goal_Category", "User_name"]
categorical_columns = ["Goal_Category", "User_name"]
target_columns = ["Goal_Value", "Completion_Time"]  # 🎯 Multiple targets

# ✅ Ensure all target columns exist
missing_targets = [col for col in target_columns if col not in df.columns]
if missing_targets:
    raise KeyError(f"❌ Missing target columns: {missing_targets}. Available columns: {df.columns.tolist()}")

# ✅ Feature Processing
X_train = df[feature_columns]
X_train = pd.get_dummies(X_train, columns=categorical_columns, drop_first=True)  # One-hot encoding

# ✅ Scale Features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_train)

# ✅ Multi-Output Model
y_train = df[target_columns]  # 🎯 Multi-output target
model = MultiOutputRegressor(RandomForestRegressor(n_estimators=100, random_state=42))
model.fit(X_scaled, y_train)  # Train model

# ✅ Save Model, Scaler, and Feature Names
pickle.dump(model, open("saved_models1/goal_prediction_model.pkl", "wb"))
pickle.dump(scaler, open("saved_models1/scaler.pkl", "wb"))
pickle.dump(list(X_train.columns), open("saved_models1/feature_names.pkl", "wb"))

print("✅ Model trained & saved successfully!")
