""" Practice Q2. ROC-AUC and Top 3 Random Forest Feature Importances """

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

FEATURES = ["files_changed", "lines_changed", "deps_updated"]

df = pd.read_csv("ml/build_history.csv")
X = df[FEATURES]
y = df["failed"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

models = {
    "logreg": LogisticRegression(max_iter=5000),
    "forest": RandomForestClassifier(random_state=42),
}

for name, model in models.items():
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]

    precision = precision_score(y_test, preds, zero_division=0)
    recall = recall_score(y_test, preds, zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y_test, preds).ravel()
    far = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    roc_auc = roc_auc_score(y_test, probs)

    print(
        f"{name}: precision={precision:.3f}, recall={recall:.3f}, "
        f"far={far:.3f}, roc_auc={roc_auc:.3f}"
    )

    if name == "forest":
        ranked = sorted(
            zip(FEATURES, model.feature_importances_),
            key=lambda pair: pair[1],
            reverse=True,
        )[:3]
        print("Top 3 forest feature importances:")
        for feat, imp in ranked:
            print(f"  {feat}: {imp:.4f}")

joblib.dump(models["logreg"], "ml/model.joblib")