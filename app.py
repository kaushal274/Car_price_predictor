import json
import os
import pickle
import sys
import threading
import webbrowser

import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
    RESOURCE_DIR = getattr(sys, "_MEIPASS", BASE_DIR)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RESOURCE_DIR = BASE_DIR

MODEL_PATH = os.path.join(RESOURCE_DIR, "LinearRegressionModel.pkl")
DATA_PATH = os.path.join(RESOURCE_DIR, "quikr_car.csv")

app = Flask(
    __name__,
    template_folder=os.path.join(RESOURCE_DIR, "templates"),
    static_folder=os.path.join(RESOURCE_DIR, "static"),
)


def load_cleaned_data(csv_path: str) -> pd.DataFrame:
    """Load and clean quikr_car.csv using the same preprocessing as main.ipynb."""
    car = pd.read_csv(csv_path)
    car = car[car["year"].astype(str).str.isnumeric()]
    car["year"] = car["year"].astype(int)

    car = car[car["Price"] != "Ask For Price"]
    car["Price"] = car["Price"].astype(str).str.replace(",", "", regex=False).astype(int)

    car["kms_driven"] = (
        car["kms_driven"].astype(str).str.split(" ").str.get(0).str.replace(",", "", regex=False)
    )
    car = car[car["kms_driven"].str.isnumeric()]
    car["kms_driven"] = car["kms_driven"].astype(int)

    car = car[~car["fuel_type"].isna()]
    car["name"] = car["name"].astype(str).str.split(" ").str.slice(0, 3).str.join(" ")
    car = car[car["Price"] < 6_000_000].reset_index(drop=True)
    return car


def format_inr(amount: float) -> str:
    """Format a numeric value using the Indian numbering system (e.g. ₹2,06,892)."""
    rounded = max(0, int(round(amount)))
    s = str(rounded)
    if len(s) <= 3:
        return f"₹{s}"
    last_three = s[-3:]
    rest = s[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    return f"₹{','.join(reversed(groups))},{last_three}"


with open(MODEL_PATH, "rb") as f:
    model = pickle.load(f)

car_df = load_cleaned_data(DATA_PATH)
COMPANIES = sorted(car_df["company"].unique().tolist())
COMPANY_MODELS = {
    company: sorted(car_df.loc[car_df["company"] == company, "name"].unique().tolist())
    for company in COMPANIES
}
YEARS = sorted([int(y) for y in car_df["year"].unique().tolist()], reverse=True)
FUEL_TYPES = sorted(car_df["fuel_type"].unique().tolist())

MODEL_STATS = {
    name: {
        "count": int(group["Price"].count()),
        "avg": round(float(group["Price"].mean())),
        "min": int(group["Price"].min()),
        "max": int(group["Price"].max()),
    }
    for name, group in car_df.groupby("name")
}

COMPANY_STATS = {
    comp: {
        "count": int(group["Price"].count()),
        "avg": round(float(group["Price"].mean())),
        "min": int(group["Price"].min()),
        "max": int(group["Price"].max()),
    }
    for comp, group in car_df.groupby("company")
}


def predict_price(name: str, company: str, year: int, kms_driven: int, fuel_type: str) -> float:
    """Predict car resale price in INR (exponentiating model's log-price output)."""
    input_df = pd.DataFrame(
        [[name, company, year, kms_driven, fuel_type]],
        columns=["name", "company", "year", "kms_driven", "fuel_type"],
    )
    log_price = float(model.predict(input_df)[0])
    return float(np.exp(log_price))


def _base_context() -> dict:
    return {
        "companies": COMPANIES,
        "company_models_json": json.dumps(COMPANY_MODELS),
        "model_stats_json": json.dumps(MODEL_STATS),
        "company_stats_json": json.dumps(COMPANY_STATS),
        "years": YEARS,
        "fuel_types": FUEL_TYPES,
        "total_listings": len(car_df),
        "total_models": int(car_df["name"].nunique()),
    }


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", **_base_context())


@app.route("/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) if request.is_json else request.form

    company = (payload.get("company") or "").strip()
    car_model = (payload.get("car_model") or payload.get("name") or "").strip()
    fuel_type = (payload.get("fuel_type") or "").strip()
    year_raw = payload.get("year")
    kms_raw = payload.get("kms_driven")

    errors = []
    if not company:
        errors.append("Please select a car company.")
    if not car_model:
        errors.append("Please select a car model.")
    if not fuel_type:
        errors.append("Please select a fuel type.")

    try:
        year = int(year_raw)
        if year < 1990 or year > 2030:
            errors.append("Please enter a valid manufacturing year (1990–2030).")
    except (TypeError, ValueError):
        errors.append("Manufacturing year must be a valid number.")
        year = 0

    try:
        kms_cleaned = str(kms_raw).replace(",", "").strip()
        kms_driven = int(float(kms_cleaned))
        if kms_driven < 0 or kms_driven > 2_000_000:
            errors.append("Kilometers driven must be between 0 and 2,000,000.")
    except (TypeError, ValueError):
        errors.append("Kilometers driven must be a valid number.")
        kms_driven = 0

    if errors:
        if request.is_json:
            return jsonify({"error": " ".join(errors)}), 400
        return render_template(
            "index.html",
            **_base_context(),
            error=" ".join(errors),
        ), 400

    price = predict_price(car_model, company, year, kms_driven, fuel_type)
    formatted = format_inr(price)
    lakhs = round(price / 100_000, 2)

    newer_delta = None
    if year < 2030:
        newer_price = predict_price(car_model, company, year + 1, kms_driven, fuel_type)
        newer_delta = round(newer_price - price)

    fewer_kms_delta = None
    if kms_driven > 0:
        reduced_kms = max(0, kms_driven - 15000)
        fewer_price = predict_price(car_model, company, year, reduced_kms, fuel_type)
        fewer_kms_delta = round(fewer_price - price)

    market_ref = MODEL_STATS.get(car_model) or COMPANY_STATS.get(company)

    result = {
        "predicted_price": round(price, 2),
        "formatted_price": formatted,
        "lakhs": lakhs,
        "band_low": format_inr(price * 0.92),
        "band_high": format_inr(price * 1.08),
        "insights": {
            "newer_year_delta": newer_delta,
            "fewer_kms_delta": fewer_kms_delta,
            "market_ref": market_ref,
        },
        "inputs": {
            "company": company,
            "car_model": car_model,
            "year": year,
            "kms_driven": kms_driven,
            "fuel_type": fuel_type,
        },
    }

    if request.is_json:
        return jsonify(result)

    return render_template(
        "index.html",
        **_base_context(),
        prediction=result,
    )


if __name__ == "__main__":
    url = "http://127.0.0.1:5000"
    if not os.environ.get("NO_BROWSER"):
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    print(f"CarValuate UI is running at {url}")
    print("Press Ctrl+C to stop the server.")

    try:
        from waitress import serve

        serve(app, host="127.0.0.1", port=5000)
    except ImportError:
        app.run(debug=False, host="127.0.0.1", port=5000)
