"""Early experiment: XGBoost model for the heating load (Y1)."""

import pandas as pd
import plotly.express as px
import xgboost as xgb
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from ucimlrepo import fetch_ucirepo

dataset = fetch_ucirepo(id=242)
X = dataset.data.features
y = dataset.data.targets["Y1"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

cv_results = xgb.cv(
    dtrain=xgb.DMatrix(X_train, label=y_train),
    params={"objective": "reg:squarederror"},
    nfold=5,
    num_boost_round=100,
    metrics="rmse",
    as_pandas=True,
    seed=42,
)
print(cv_results.tail())

model = xgb.XGBRegressor(
    objective="reg:squarederror", n_estimators=100, random_state=42
)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
print(f"Mean Squared Error: {mean_squared_error(y_test, y_pred):.2f}")
print(f"R² Score: {r2_score(y_test, y_pred):.2f}")

importance = pd.DataFrame(
    {"Feature": X.columns, "Importance": model.feature_importances_}
).sort_values("Importance", ascending=False)
px.bar(
    importance, x="Importance", y="Feature", orientation="h", title="Feature Importance"
).show()
