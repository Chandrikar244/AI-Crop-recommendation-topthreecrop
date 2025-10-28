import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import LabelEncoder
import joblib
from difflib import get_close_matches

def fuzzy_match(user_input, label_list):
    if not isinstance(user_input, str):
        user_input = str(user_input)
    matches = get_close_matches(user_input.lower(), [str(label).lower() for label in label_list], n=1, cutoff=0.6)
    if matches:
        for label in label_list:
            if str(label).lower() == matches[0]:
                return label
    return None

def train_price_model():
    # Load the data
    data = pd.read_csv('data_season.csv')

    # Display basic info
    print("Data shape:", data.shape)
    print("Columns:", list(data.columns))
    print("Data types:\n", data.dtypes)
    print("First 5 rows:\n", data.head())

    # Preprocessing
    # Encode categorical variables
    categorical_cols = ['Location', 'Soil type', 'Irrigation', 'Crops', 'Season']
    label_encoders = {}
    for col in categorical_cols:
        le = LabelEncoder()
        data[col] = le.fit_transform(data[col])
        label_encoders[col] = le

    # Save label encoders
    joblib.dump(label_encoders, 'label_encoders.pkl')

    # Features and target
    X = data.drop(['price', 'Irrigation', 'Soil type', 'Temperature'], axis=1)
    # Rename 'yields' to 'yeilds' to match the typo in the model
    X = X.rename(columns={'yields': 'yeilds'})
    y = data['price']

    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train the model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate the model
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"Mean Squared Error: {mse}")
    print(f"R-squared: {r2}")

    # Save the model
    joblib.dump(model, 'price_prediction_model.pkl')
    print("Model saved as 'price_prediction_model.pkl'")

def predict_price(year, location, area, rainfall, yields, humidity, crop, season):
    # Load model and encoders
    model = joblib.load('price_prediction_model.pkl')
    label_encoders = joblib.load('label_encoders.pkl')

    # Fuzzy match for categorical inputs
    matched_location = fuzzy_match(location, label_encoders['Location'].classes_)
    matched_crop = fuzzy_match(crop, label_encoders['Crops'].classes_)
    matched_season = fuzzy_match(season, label_encoders['Season'].classes_)

    if not matched_location:
        raise ValueError(f"Location '{location}' not found in training data.")
    if not matched_crop:
        raise ValueError(f"Crop '{crop}' not found in training data.")
    if not matched_season:
        raise ValueError(f"Season '{season}' not found in training data.")

    # Encode matched inputs
    location_encoded = label_encoders['Location'].transform([matched_location])[0]
    crop_encoded = label_encoders['Crops'].transform([matched_crop])[0]
    season_encoded = label_encoders['Season'].transform([matched_season])[0]

    # Create input DataFrame
    sample_input = pd.DataFrame({
        'Year': [year],
        'Location': [location_encoded],
        'Area': [area],
        'Rainfall': [rainfall],
        'yeilds': [yields],  # Note: 'yeilds' is a typo in the model, kept for compatibility
        'Humidity': [humidity],
        'Crops': [crop_encoded],
        'Season': [season_encoded]
    })

    # Predict
    predicted_price = model.predict(sample_input)[0]
    return predicted_price

if __name__ == '__main__':
    train_price_model()

    # Optional interactive prediction for testing
    print("\nEnter the following details for price prediction:")
    year = int(input("Year: "))
    location = input("Location: ")
    area = float(input("Area: "))
    rainfall = float(input("Rainfall: "))
    yields = float(input("Yields: "))
    humidity = float(input("Humidity: "))
    crop = input("Crop: ")
    season = input("Season: ")

    predicted_price = predict_price(year, location, area, rainfall, yields, humidity, crop, season)
    print(f"Predicted price: {predicted_price}")
