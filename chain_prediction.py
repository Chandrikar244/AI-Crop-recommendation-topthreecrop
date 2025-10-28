import sys
from topcrop import predict_top_crops
from price_prediction import predict_price

def main():
    if len(sys.argv) == 10:
        location = sys.argv[1].strip()
        season = sys.argv[2].strip()
        rainfall = float(sys.argv[3])
        temperature = float(sys.argv[4])
        humidity = float(sys.argv[5])
        soil_type = sys.argv[6].strip()
        year = int(sys.argv[7])
        area = float(sys.argv[8])
        crop = sys.argv[9].strip()
        
        top_crops = predict_top_crops(location, season, rainfall, temperature, humidity, soil_type)
        print(f"Top recommended crops: {top_crops}")
        
        price = predict_price(year, location, area, rainfall, 55.0, humidity, crop, season)
        print(f"Predicted price for {crop}: ₹{price:.2f}")
    elif len(sys.argv) == 1:
        # Interactive input mode
        print("Enter the following details for crop recommendation:")
        
        location = input("Location (e.g., Bangalore): ").strip()
        season = input("Season (e.g., Rabi): ").strip()
        
        while True:
            try:
                rainfall = float(input("Rainfall (numeric, e.g., 700): "))
                break
            except ValueError:
                print("Invalid input. Please enter a numeric value for rainfall.")
        
        while True:
            try:
                temperature = float(input("Temperature (numeric, e.g., 26): "))
                break
            except ValueError:
                print("Invalid input. Please enter a numeric value for temperature.")
        
        while True:
            try:
                humidity = float(input("Humidity (numeric, e.g., 70): "))
                break
            except ValueError:
                print("Invalid input. Please enter a numeric value for humidity.")
        
        soil_type = input("Soil type (e.g., loam): ").strip()
        
        top_crops = predict_top_crops(location, season, rainfall, temperature, humidity, soil_type)
        print(f"Top recommended crops: {top_crops}")
        
        print("\nNow enter details for price prediction:")
        
        while True:
            try:
                year = int(input("Year (numeric, e.g., 2023): "))
                break
            except ValueError:
                print("Invalid input. Please enter a numeric value for year.")
        
        while True:
            try:
                area = float(input("Area (numeric, e.g., 10): "))
                break
            except ValueError:
                print("Invalid input. Please enter a numeric value for area.")
        
        crop = input("Crop (e.g., Paddy): ").strip()
        
        price = predict_price(year, location, area, rainfall, 55.0, humidity, crop, season)
        print(f"Predicted price for {crop}: ₹{price:.2f}")
    else:
        print("Usage: python chain_prediction.py <location> <season> <rainfall> <temperature> <humidity> <soil_type> <year> <area> <crop>")
        print("Or run without arguments for interactive input")
        return

if __name__ == '__main__':
    main()
