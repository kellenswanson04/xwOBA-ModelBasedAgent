import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

# Load full dataset csv
df = pd.read_csv('Master2024.csv')

# Filter for only balls that were put into play and have valid outcomes
balls_in_play = df[df['PitchCall'] == 'InPlay']
balls_in_play = balls_in_play[balls_in_play['PlayResult'] != 'Undefined']

# Create Total Bases output column based on hit type
hit_conditions = [
    (balls_in_play['PlayResult'] == 'Single'),
    (balls_in_play['PlayResult'] == 'Double'),
    (balls_in_play['PlayResult'] == 'Triple'),
    (balls_in_play['PlayResult'] == 'HomeRun')
]

# Total bases values per hit type
tb_values = [1, 2, 3, 4]

# Assign total base numbers, defaulting to 0 for fielded outs
balls_in_play['TotalBases'] = np.select(hit_conditions, tb_values, default=0)

# Select the model inputs (features) and what we want to predict
input_features = ['ExitSpeed', 'Angle']
output_label = 'TotalBases'

# Remove rows with missing data in our selected columns
clean_data = balls_in_play.dropna(subset=input_features + [output_label])

X = clean_data[input_features]
y = clean_data[output_label]

# Split into train and test groups for evaluation
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Initialize the machine learning model
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)

# Train using the training set
rf_model.fit(X_train, y_train)

# Predict using the testing set
predictions = rf_model.predict(X_test)

# Generate performance metrics
results_report = classification_report(y_test, predictions, zero_division=1)

# Display metrics and save trained model
print("\nClassification Report:\n", results_report)
joblib.dump(rf_model, 'model.pkl')