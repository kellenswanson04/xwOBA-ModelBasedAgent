# xwOBA Model

This project builds a machine learning model to estimate **expected weighted on-base average (xwOBA)** from batted ball data and generates **team/player reports** based on those predictions.

The workflow:

1. Train a machine learning model from historical batted ball data
2. Use the model to estimate expected outcomes from **exit velocity** and **launch angle**
3. Convert predicted probabilities into **expected wOBA**
4. Generate **PowerPoint and PDF reports** summarizing player performance

The project is designed for **baseball analytics workflows** using Trackman/Statcast-style datasets.

---

# Features

* Trains a **Random Forest model** to predict batted ball outcomes
* Computes **expected wOBA (xwOBA)** from predicted probabilities
* Supports **team filtering** for hitters or pitchers
* Automatically generates:

  * PowerPoint reports
  * PDF reports
* Includes a script to evaluate **single batted ball events**


# Model Overview

The model predicts **batted ball outcomes** based on two inputs:

* Exit Velocity (`ExitSpeed`)
* Launch Angle (`Angle`)

Possible predicted outcomes:

| Outcome | Total Bases |
| ------- | ----------- |
| Out     | 0           |
| Single  | 1           |
| Double  | 2           |
| Triple  | 3           |
| HomeRun | 4           |

The model uses a **RandomForestClassifier** to estimate the probability of each outcome.

The predicted probabilities are then converted into **expected wOBA** using standard weights.

Example weights used:

| Event      | wOBA Value |
| ---------- | ---------- |
| Out        | 0.000      |
| Single     | 0.890      |
| Double     | 1.270      |
| Triple     | 1.620      |
| HomeRun    | 2.100      |
| Walk       | 0.690      |
| HitByPitch | 0.720      |

---

# Generating Team Reports

You will be prompted to **select a CSV file** containing game data.

The script will:

1. Load the trained model
2. Process plate appearances
3. Compute:

   * Actual wOBA
   * Expected wOBA
4. Aggregate results by player
5. Generate:

```
output/
   report_name.pptx
   report_name.pdf
```

Reports include:

* Player name
* Plate appearances
* wOBA
* xwOBA

---

# Single Play xwOBA Calculation

You can test the model on a **single batted ball**.

Edit the input values:

```python
test_exit_speed = 65
test_launch_angle = 24
```

Example output:

```
xwOBAcon: 0.512

Outcome likelihoods:
Out: 32%
Single: 40%
Double: 20%
Triple: 3%
HomeRun: 5%
```

# Author

Created by Kellen Swanson
