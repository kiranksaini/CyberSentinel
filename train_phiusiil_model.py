import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

print("Loading dataset...")

data = pd.read_csv("dataset/PhiUSIIL_Phishing_URL_Dataset.csv")

print("Rows:", len(data))
print("Columns:", len(data.columns))

# Remove text columns
drop_columns = [
    "FILENAME",
    "URL",
    "Domain",
    "TLD",
    "Title"
]

for col in drop_columns:
    if col in data.columns:
        data.drop(col, axis=1, inplace=True)

# Remove missing values
data.dropna(inplace=True)

# Features
X = data.drop("label", axis=1)

# Labels
y = data["label"]

print("Training samples:", len(X))

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42
)

print("Training...")

model.fit(X_train, y_train)

prediction = model.predict(X_test)

accuracy = accuracy_score(y_test, prediction)

print("\nAccuracy:", round(accuracy*100,2),"%")

print(classification_report(y_test,prediction))

joblib.dump(model,"model/phiusiil_model.pkl")

print("\nModel Saved Successfully!")