from flask import Flask, render_template, request, jsonify
import pandas as pd
import pickle
import os
from datetime import datetime

app = Flask(__name__)

# -------------------------------------------------
# File Paths
# -------------------------------------------------

MODEL_PATH = os.path.join("model", "ML_project.save")

DATA_PATH = "women_clothing_cleaned.csv"

# If cleaned dataset is not found, use original dataset
if not os.path.exists(DATA_PATH):
    DATA_PATH = "women_Clothing.csv"


# -------------------------------------------------
# Load Model
# -------------------------------------------------

with open(MODEL_PATH, "rb") as file:
    model = pickle.load(file)


# -------------------------------------------------
# Load Dataset
# -------------------------------------------------

df = pd.read_csv(DATA_PATH)

#--------------------------------
# Prediction History
#--------------------------------

prediction_history = []

# -------------------------------------------------
# Home Page
# -------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html",total_products=len(df))


# -------------------------------------------------
# About Page
# -------------------------------------------------

@app.route("/about")
def about():
    return render_template("about.html")


# -------------------------------------------------
# Dashboard Page
# -------------------------------------------------

@app.route("/dashboard")
def dashboard():

    # Category-wise units sold
    category = (
        df.groupby("category")["units_sold"]
        .sum()
        .sort_values(ascending=False)
    )

    # Season-wise units sold
    season = (
        df.groupby("season")["units_sold"]
        .sum()
        .sort_values(ascending=False)
    )

    # Top 10 subcategories
    subcat = (
        df.groupby("subcategory")["units_sold"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    # Top 10 styles
    style = (
        df.groupby("style")["units_sold"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    return render_template(
        "dashboard.html",

        # -----------------------------
        # KPI VALUES
        # -----------------------------

        total_products=len(df),

        total_units=int(
            df["units_sold"].sum()
        ),

        average_price=round(
            df["price_usd"].mean(), 2
        ),

        average_rating=round(
            df["rating"].mean(), 2
        ),

        average_discount=round(
            df["discount_percent"].mean(), 2
        ),

        average_stock=round(
            df["stock_quantity"].mean(), 2
        ),

        average_reviews=round(
            df["review_count"].mean(), 0
        ),

        average_return_rate=round(
            df["return_rate"].mean(), 2
        ),


        # -----------------------------
        # CATEGORY CHART
        # -----------------------------

        category_names=category.index.tolist(),

        category_values=category.tolist(),


        # -----------------------------
        # SEASON CHART
        # -----------------------------

        season_names=season.index.tolist(),

        season_values=season.tolist(),


        # -----------------------------
        # SUBCATEGORY CHART
        # -----------------------------

        subcat_names=subcat.index.tolist(),

        subcat_values=subcat.tolist(),


        # -----------------------------
        # STYLE CHART
        # -----------------------------

        style_names=style.index.tolist(),

        style_values=style.tolist()
    )

# -------------------------------------------------
# Data Page
# -------------------------------------------------

@app.route("/data")
def data():
    preview = df.head(20)

    return render_template(
        "data.html",
        rows=len(df),
        columns=df.columns.tolist(),
        table=preview.to_html(
            classes="data-table",
            index=False
        )
    )


# -------------------------------------------------
# History Page
# -------------------------------------------------

@app.route("/history")
def history():
    return render_template(
        "history.html",
        history=prediction_history
    
    )


# -------------------------------------------------
# Get Dropdown Values
# -------------------------------------------------

@app.route("/get-values")
def get_values():
 
    column = request.args.get("column")

    allowed_columns = [
        "category",
        "subcategory",
        "material",
        "color",
        "size",
        "season",
        "style"
    ]

    if column not in allowed_columns:
        return jsonify([])

    values = sorted(
        df[column].dropna().astype(str).unique().tolist()
    )

    return jsonify(values)


# -------------------------------------------------
# Prediction
# -------------------------------------------------

# -------------------------------------------------
# Prediction
# -------------------------------------------------

@app.route("/prediction", methods=["GET", "POST"])
@app.route("/predict", methods=["GET", "POST"])
def predict():

    # Open Prediction page
    if request.method == "GET":
        
        

        category = sorted(
            df["category"].dropna().astype(str).unique().tolist()
        )

        material = sorted(
             df["material"].dropna().astype(str).unique().tolist()
        )

        color = sorted(
             df["color"].dropna().astype(str).unique().tolist()
        )

        size = sorted(
        df["size"].dropna().astype(str).unique().tolist()
        )

        season = sorted(
        df["season"].dropna().astype(str).unique().tolist()
        )

        style = sorted(
        df["style"].dropna().astype(str).unique().tolist()
        )

        return render_template(
            "prediction.html",
        category=category,
        material=material,
        color=color,
        size=size,
        season=season,
        style=style
        )

    try:

        data = request.get_json()

        # Categorical Inputs
        category = data["category"]
        subcategory = data["subcategory"]
        material = data["material"]
        color = data["color"]
        size = data["size"]
        season = data["season"]
        style = data["style"]

        # Numerical Inputs
        price_usd = float(data["price_usd"])
        discount_percent = float(data["discount_percent"])
        rating = float(data["rating"])
        review_count = int(data["review_count"])
        stock_quantity = int(data["stock_quantity"])
        return_rate = float(data["return_rate"])

        # Create input DataFrame
        X_val = pd.DataFrame({
            "category": [category],
            "subcategory": [subcategory],
            "material": [material],
            "color": [color],
            "size": [size],
            "season": [season],
            "style": [style],
            "price_usd": [price_usd],
            "discount_percent": [discount_percent],
            "rating": [rating],
            "review_count": [review_count],
            "stock_quantity": [stock_quantity],
            "return_rate": [return_rate]
        })

        # One-Hot Encoding
        X_val = pd.get_dummies(
            X_val,
            columns=[
                "category",
                "subcategory",
                "material",
                "color",
                "size",
                "season",
                "style"
            ],
            drop_first=True
        )

        # Match training columns
        X_val = X_val.reindex(
            columns=model.feature_names_in_,
            fill_value=0
        )

             # Prediction
        prediction = model.predict(X_val)[0]

        # Save prediction to history
        prediction_history.append({
            "date": datetime.now().strftime("%d-%b-%Y %H:%M"),
            "category": category,
            "subcategory": subcategory,
            "price": price_usd,
            "rating": rating,
            "stock": stock_quantity,
            "predicted_units": round(float(prediction), 2)
        })

        return jsonify({
            "success": True,
            "prediction": float(prediction)
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 400     

@app.route("/options")
def options():
    
         category = request.args.get("category")
         subcategory = request.args.get("subcategory")

         filtered_df = df.copy()

         if category:
             
             filtered_df = filtered_df[
                 filtered_df["category"].astype(str) == category
             ]

         if subcategory:
             filtered_df = filtered_df[
                 filtered_df["subcategory"].astype(str) == subcategory
             ]

         return jsonify({
              "subcategory": sorted(
                  filtered_df["subcategory"].dropna().astype(str).unique().tolist()
             ),
             "material": sorted(
                  filtered_df["material"].dropna().astype(str).unique().tolist()
             ),
             "color": sorted(
                 filtered_df["color"].dropna().astype(str).unique().tolist()
             ),
                 "size": sorted(
                      filtered_df["size"].dropna().astype(str).unique().tolist()
             ),
                 "season": sorted(
                      filtered_df["season"].dropna().astype(str).unique().tolist()
             ),
                 "style": sorted(
                     filtered_df["style"].dropna().astype(str).unique().tolist()
             )
         })
#--------------------------------------------
# Run Application
# -------------------------------------------------

if __name__ == "__main__":
    app.run(
        debug=False,
        host="127.0.0.1",
        port=5000
    )