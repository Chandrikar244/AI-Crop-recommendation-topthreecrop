import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from difflib import get_close_matches

def train_model():
    # ✅ Load dataset
    df = pd.read_csv('data_season.csv')
    print("Columns in CSV:", df.columns.tolist())

    # 🔠 Encode categorical features
    le_location = LabelEncoder()
    le_season = LabelEncoder()
    le_soil_type = LabelEncoder()
    le_crop = LabelEncoder()

    df['Location_encoded'] = le_location.fit_transform(df['Location'])
    df['Season_encoded'] = le_season.fit_transform(df['Season'])
    df['Soil_type_encoded'] = le_soil_type.fit_transform(df['Soil type'])
    df['Crop_encoded'] = le_crop.fit_transform(df['Crops'])

    # 🎯 Features and target (using yields as target)
    X = df[['Location_encoded', 'Season_encoded', 'Rainfall', 'Temperature', 'Humidity', 'Soil_type_encoded', 'Crop_encoded']]
    y = df['yields']

    # 🧠 Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    # 💾 Save model and encoders
    joblib.dump(model, './yieldModel.pkl')
    joblib.dump(le_location, './le_location_yield.pkl')
    joblib.dump(le_season, './le_season_yield.pkl')
    joblib.dump(le_soil_type, './le_soil_type_yield.pkl')
    joblib.dump(le_crop, './le_crop_yield.pkl')

    print("✅ Model trained and saved.")

def predict_top_crops(input_location, input_season, input_rainfall, input_temperature, input_humidity, input_soil_type):
    # Load model and encoders
    model = joblib.load('./yieldModel.pkl')
    le_location = joblib.load('./le_location_yield.pkl')
    le_season = joblib.load('./le_season_yield.pkl')
    le_soil_type = joblib.load('./le_soil_type_yield.pkl')
    le_crop = joblib.load('./le_crop_yield.pkl')

    # Load df for unique crops
    df = pd.read_csv('data_season.csv')

    # 🧠 Fuzzy matching function
    def fuzzy_match(user_input, label_list):
        if not isinstance(user_input, str):
            user_input = str(user_input)
        matches = get_close_matches(user_input.lower(), [str(label).lower() for label in label_list], n=1, cutoff=0.6)
        if matches:
            for label in label_list:
                if str(label).lower() == matches[0]:
                    return label
        return None

    # ✅ Match input using fuzzy logic
    matched_location = fuzzy_match(input_location, le_location.classes_)
    matched_season = fuzzy_match(input_season, le_season.classes_)
    matched_soil_type = fuzzy_match(input_soil_type, le_soil_type.classes_)

    if not matched_location:
        print(f"❌ Location '{input_location}' not found in training data.")
        print(f"✅ Available locations include: {', '.join(le_location.classes_[:10])}...")
        return []

    if not matched_season:
        print(f"❌ Season '{input_season}' not found in training data.")
        print(f"✅ Available seasons: {', '.join(le_season.classes_)}")
        return []

    if not matched_soil_type:
        print(f"❌ Soil type '{input_soil_type}' not found in training data.")
        print(f"✅ Available soil types: {', '.join(le_soil_type.classes_)}")
        return []

    # ✅ Encode matched labels
    encoded_location = le_location.transform([matched_location])[0]
    encoded_season = le_season.transform([matched_season])[0]
    encoded_soil_type = le_soil_type.transform([matched_soil_type])[0]

    # 🔍 Predict yield for each crop
    unique_crops = df['Crops'].unique()
    results = []

    for crop in unique_crops:
        try:
            encoded_crop = le_crop.transform([crop])[0]
        except ValueError:
            # Skip crops not in the encoder (like 'rice' if not in training)
            continue
        
        input_features = pd.DataFrame([{
            'Location_encoded': encoded_location,
            'Season_encoded': encoded_season,
            'Rainfall': input_rainfall,
            'Temperature': input_temperature,
            'Humidity': input_humidity,
            'Soil_type_encoded': encoded_soil_type,
            'Crop_encoded': encoded_crop
        }])
        
        predicted_yield = model.predict(input_features)[0]
        results.append((crop, predicted_yield))

    # ✅ Sort and show top 3 crops
    top_crops = sorted(results, key=lambda x: x[1], reverse=True)[:3]

    print(f"\n🌾 Recommended Crops for {matched_location} in {matched_season} season:")
    for crop, yield_val in top_crops:
        print(f"✅ {crop}: {yield_val:.2f} yield per acre")

    return top_crops

def main():
    train_model()

    # Load encoders to show available options
    le_location = joblib.load('./le_location_yield.pkl')
    le_season = joblib.load('./le_season_yield.pkl')
    le_soil_type = joblib.load('./le_soil_type_yield.pkl')

    print("\nAvailable Locations:", ', '.join(str(cls) for cls in le_location.classes_))
    print("Available Seasons:", ', '.join(str(cls) for cls in le_season.classes_))
    print("Available Soil Types:", ', '.join(str(cls) for cls in le_soil_type.classes_))

    # Get user input for prediction
    input_location = input("Enter Location (e.g., Bangalore): ").strip()
    input_season = input("Enter Season (e.g., Rabi): ").strip()

    while True:
        try:
            input_rainfall = float(input("Enter Rainfall (numeric, e.g., 700): "))
            break
        except ValueError:
            print("❌ Invalid input. Please enter a numeric value for rainfall.")

    while True:
        try:
            input_temperature = float(input("Enter Temperature (numeric, e.g., 26): "))
            break
        except ValueError:
            print("❌ Invalid input. Please enter a numeric value for temperature.")

    while True:
        try:
            input_humidity = float(input("Enter Humidity (numeric, e.g., 70): "))
            break
        except ValueError:
            print("❌ Invalid input. Please enter a numeric value for humidity.")

    input_soil_type = input("Enter Soil type (e.g., loam): ").strip()

    predict_top_crops(input_location, input_season, input_rainfall, input_temperature, input_humidity, input_soil_type)


if __name__ == '__main__':
    main()
