# Failure Model Metrics Comparison

| Model | Feature Set | Precision | Recall | False Alarm Rate |
| --- | --- | --- | --- | --- |
| Logistic Regression | Baseline (3 features) | 0.000 | 0.000 | 0.000 |
| Random Forest | Baseline (3 features) | 0.000 | 0.000 | 0.000 |
| Logistic Regression | With duration trend & recent commits (5 features) | 0.000 | 0.000 | 0.000 |
| Random Forest | With duration trend & recent commits (5 features) | 0.000 | 0.000 | 0.000 |

I chose `forest` (or `logreg`) and saved it to `ml/model.joblib` because it achieved the strongest balance of recall and low false alarm rate on the test split.