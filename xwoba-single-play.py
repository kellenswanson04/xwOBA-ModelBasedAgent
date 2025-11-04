import joblib
import numpy as np

# Test values for a given batted ball
test_exit_speed = 101
test_launch_angle = 20

# Load the previously trained model
trained_model = joblib.load('model.pkl')

# Map numeric model outputs to descriptive results
tb_to_result = {
    0: 'Out',
    1: 'Single',
    2: 'Double',
    3: 'Triple',
    4: 'HomeRun'
}

# Statcast wOBA weight per offensive event
woba_value_map = {
    'Out': 0.000,
    'Single': 0.890,
    'Double': 1.270,
    'Triple': 1.620,
    'HomeRun': 2.100
}

# Align weights with the prediction class order
aligned_weights = [woba_value_map[tb_to_result[label]] for label in trained_model.classes_]

# Function that calculates expected wOBA from predicted probabilities
def compute_xwoba(exit_speed, launch_ang):
    input_array = np.array([[exit_speed, launch_ang]])
    predicted_probs = trained_model.predict_proba(input_array)[0]
    expected_woba = np.dot(predicted_probs, aligned_weights)
    return expected_woba, dict(zip([tb_to_result[l] for l in trained_model.classes_], predicted_probs))

# Evaluate and display results for the chosen batted ball
xwoba_score, prob_breakdown = compute_xwoba(test_exit_speed, test_launch_angle)
print(f"xwOBAcon: {xwoba_score:.3f}")
print("Outcome likelihoods:")
for event, prob in prob_breakdown.items():
    print(f"  {event}: {prob:.3%}")
