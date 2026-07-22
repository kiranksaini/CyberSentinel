import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import joblib

# Load dataset
data = pd.read_csv("dataset/PhiUSIIL_Phishing_URL_Dataset.csv")

X = data["url"]
y = data["label"]

# Convert URLs into numerical features
vectorizer = TfidfVectorizer()

X_vector = vectorizer.fit_transform(X)

# Train model
model = LogisticRegression()

model.fit(X_vector, y)

# Save model and vectorizer
joblib.dump(model, "model/model.pkl")
joblib.dump(vectorizer, "model/vectorizer.pkl")

print("Model trained successfully!")