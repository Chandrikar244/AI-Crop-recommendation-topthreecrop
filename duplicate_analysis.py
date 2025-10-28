import pandas as pd

def analyze_duplicates():
    print("=== COMPREHENSIVE DUPLICATE ANALYSIS ===")

    # Load the dataset
    df = pd.read_csv('data_season.csv')
    print('Dataset shape:', df.shape)
    print()

    # Check for exact duplicates
    exact_duplicates = df.duplicated().sum()
    print('1. Exact duplicate rows:', exact_duplicates)

    # Check for duplicates based on key columns (excluding price which might vary)
    key_columns = ['Year', 'Location', 'Area', 'Rainfall', 'Temperature', 'Soil type', 'Irrigation', 'yields', 'Humidity', 'Crops', 'Season']
    key_duplicates = df.duplicated(subset=key_columns).sum()
    print('2. Duplicates based on key columns (excluding price):', key_duplicates)

    if key_duplicates > 0:
        print('Key duplicate rows:')
        print(df[df.duplicated(subset=key_columns, keep=False)].sort_values(key_columns))
    else:
        print('No duplicates found based on key columns')

    print()
    print('3. Checking for potential data inconsistencies:')

    # Check for same location, crop, season but different yields
    location_crop_season = df.groupby(['Location', 'Crops', 'Season']).size().reset_index(name='count')
    multiple_entries = location_crop_season[location_crop_season['count'] > 1]
    print('Locations with multiple entries for same crop and season:', len(multiple_entries))

    # Check for same location, crop, season with very similar yields (potential duplicates)
    if len(multiple_entries) > 0:
        print('\nSample of multiple entries:')
        for idx, row in multiple_entries.head().iterrows():
            subset = df[(df['Location'] == row['Location']) & (df['Crops'] == row['Crops']) & (df['Season'] == row['Season'])]
            print(f"{row['Location']} - {row['Crops']} - {row['Season']}: {len(subset)} entries")
            print(subset[['Year', 'Area', 'Rainfall', 'yields', 'price']].head(3))
            print()

    # Check for identical records with different prices (data inconsistency)
    print('4. Checking for identical records with different prices:')
    identical_but_different_price = df.groupby(key_columns)['price'].nunique().reset_index()
    inconsistent_records = identical_but_different_price[identical_but_different_price['price'] > 1]

    if len(inconsistent_records) > 0:
        print(f'Found {len(inconsistent_records)} groups with identical conditions but different prices')
        for idx, row in inconsistent_records.head().iterrows():
            condition = {col: row[col] for col in key_columns}
            matching_rows = df[
                (df['Year'] == condition['Year']) &
                (df['Location'] == condition['Location']) &
                (df['Area'] == condition['Area']) &
                (df['Rainfall'] == condition['Rainfall']) &
                (df['Temperature'] == condition['Temperature']) &
                (df['Soil type'] == condition['Soil type']) &
                (df['Irrigation'] == condition['Irrigation']) &
                (df['yields'] == condition['yields']) &
                (df['Humidity'] == condition['Humidity']) &
                (df['Crops'] == condition['Crops']) &
                (df['Season'] == condition['Season'])
            ]
            print(f"Condition: {condition}")
            print(f"Prices found: {matching_rows['price'].unique()}")
            print()
    else:
        print('No identical records with different prices found')

    print('5. Summary Statistics:')
    print(f'Total records: {len(df)}')
    print(f'Unique locations: {df[\"Location\"].nunique()}')
    print(f'Unique crops: {df[\"Crops\"].nunique()}')
    print(f'Unique seasons: {df[\"Season\"].nunique()}')
    print(f'Date range: {df[\"Year\"].min()} - {df[\"Year\"].max()}')

if __name__ == '__main__':
    analyze_duplicates()
