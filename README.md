# Fashion ML Project - FastAPI

This is the FastAPI website version. It does not use Flask or Streamlit.

1. Put `women_Clothing.csv` in this folder.
2. Put your trained `ML_project.save` and `feature_columns.pkl` in `model/`.
3. Install: `pip install -r requirements.txt`
4. Run: `uvicorn main:app --reload`
5. Open: `http://127.0.0.1:8000`

The saved model is loaded when the server starts; the notebook does not need to be trained for each prediction.
