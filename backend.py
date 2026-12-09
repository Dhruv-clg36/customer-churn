from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Literal
import pickle
import pandas as pd

# Load pickle file
with open("churn_model.pkl", "rb") as f:
    saved_data = pickle.load(f)

model = saved_data["model"]
columns = saved_data["columns"]
scaler = saved_data["scaler"]
nums_cols = saved_data["nums_cols"]

app = FastAPI(title="Customer Churn Prediction API")


# Input Schema
class UserInput(BaseModel):

    gender: Literal["Male", "Female"]
    senior_citizen: Literal[0, 1]
    partner: Literal["Yes", "No"]
    dependents: Literal["Yes", "No"]

    tenure: int = Field(ge=0, le=72)
    phone_service: Literal["Yes", "No"]
    multiple_lines: Literal["Yes", "No", "No phone service"]

    internet: Literal["DSL", "Fiber optic", "No"]

    online_security: Literal["Yes", "No", "No internet service"]
    online_backup: Literal["Yes", "No", "No internet service"]
    device_protection: Literal["Yes", "No", "No internet service"]
    tech_support: Literal["Yes", "No", "No internet service"]

    streaming_tv: Literal["Yes", "No", "No internet service"]
    streaming_movie: Literal["Yes", "No", "No internet service"]

    contract: Literal["Month-to-month", "One year", "Two year"]

    paperless_billing: Literal["Yes", "No"]

    payment_method: Literal[
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)"
    ]

    monthly: float = Field(ge=0)
    total: float = Field(ge=0)


@app.post("/predict")
def predict_churn(data: UserInput):

    # Convert input into dummy encoded features
    input_data = {

        # Numerical features
        "SeniorCitizen": data.senior_citizen,
        "tenure": data.tenure,
        "MonthlyCharges": data.monthly,
        "TotalCharges": data.total,

        # Gender
        "gender_Male": 1 if data.gender == "Male" else 0,

        # Partner and Dependents
        "Partner": 1 if data.partner == "Yes" else 0,
        "Dependents": 1 if data.dependents == "Yes" else 0,

        # Phone Service
        "PhoneService": 1 if data.phone_service == "Yes" else 0,

        # Multiple Lines
        "MultipleLines_No phone service":
            1 if data.multiple_lines == "No phone service" else 0,

        "MultipleLines_Yes":
            1 if data.multiple_lines == "Yes" else 0,

        # Internet Service
        "InternetService_Fiber optic":
            1 if data.internet == "Fiber optic" else 0,

        "InternetService_No":
            1 if data.internet == "No" else 0,

        # Online Security
        "OnlineSecurity_No internet service":
            1 if data.online_security == "No internet service" else 0,

        "OnlineSecurity_Yes":
            1 if data.online_security == "Yes" else 0,

        # Online Backup
        "OnlineBackup_No internet service":
            1 if data.online_backup == "No internet service" else 0,

        "OnlineBackup_Yes":
            1 if data.online_backup == "Yes" else 0,

        # Device Protection
        "DeviceProtection_No internet service":
            1 if data.device_protection == "No internet service" else 0,

        "DeviceProtection_Yes":
            1 if data.device_protection == "Yes" else 0,

        # Tech Support
        "TechSupport_No internet service":
            1 if data.tech_support == "No internet service" else 0,

        "TechSupport_Yes":
            1 if data.tech_support == "Yes" else 0,

        # Streaming TV
        "StreamingTV_No internet service":
            1 if data.streaming_tv == "No internet service" else 0,

        "StreamingTV_Yes":
            1 if data.streaming_tv == "Yes" else 0,

        # Streaming Movies
        "StreamingMovies_No internet service":
            1 if data.streaming_movie == "No internet service" else 0,

        "StreamingMovies_Yes":
            1 if data.streaming_movie == "Yes" else 0,

        # Contract
        "Contract_One year":
            1 if data.contract == "One year" else 0,

        "Contract_Two year":
            1 if data.contract == "Two year" else 0,

        # Paperless Billing
        "PaperlessBilling_Yes":
            1 if data.paperless_billing == "Yes" else 0,

        # Payment Method
        "PaymentMethod_Credit card (automatic)":
            1 if data.payment_method == "Credit card (automatic)" else 0,

        "PaymentMethod_Electronic check":
            1 if data.payment_method == "Electronic check" else 0,

        "PaymentMethod_Mailed check":
            1 if data.payment_method == "Mailed check" else 0
    }

    # Convert to DataFrame
    input_df = pd.DataFrame([input_data])

    # Match exact training columns
    input_df = input_df.reindex(
        columns=columns,
        fill_value=0
    )

    # Apply the same scaler used during training
    input_df[nums_cols] = scaler.transform(
        input_df[nums_cols]
    )

    # Prediction
    pred = model.predict(input_df)[0]

    # Get probability of churn (class 1)
    prob = model.predict_proba(input_df)[0][
        list(model.classes_).index(1)
    ]

    # Prepare response
    if pred == 1:
        result = f"High Risk of Churn ({prob * 100:.2f}%)"
    else:
        result = f"Low Risk of Churn ({(1 - prob) * 100:.2f}%)"

    return {
        "prediction": result,
        "churn_probability": round(float(prob) * 100, 2),
        "status": "Churn" if pred == 1 else "Not Churn"
    }
