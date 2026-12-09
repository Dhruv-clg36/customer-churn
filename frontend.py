
import streamlit as st
import requests

API_URL = "https://customer-churn-prediction-api-lkmc.onrender.com/predict"

st.set_page_config(
    page_title="Customer Churn Predictor",  
    page_icon="📊",
    layout="centered"
)

st.title("Customer Churn Predictor")
st.markdown("Enter customer details to predict the possibility of churn.")

# ---------------- CUSTOMER DETAILS ----------------

st.header("1. Personal Information")

gender = st.selectbox("Gender", ["Female", "Male"])

senior_citizen = st.selectbox(
    "Senior Citizen",
    [0, 1],
    format_func=lambda x: "Yes" if x == 1 else "No"
)

partner = st.selectbox("Has Partner?", ["Yes", "No"])
dependents = st.selectbox("Has Dependents?", ["Yes", "No"])

# ---------------- SERVICES ----------------

st.header("2. Phone and Internet Services")

phone_service = st.selectbox("Phone Service", ["Yes", "No"])

multiple_lines = st.selectbox(
    "Multiple Lines",
    ["No", "Yes", "No phone service"]
)

internet = st.selectbox(
    "Internet Service",
    ["DSL", "Fiber optic", "No"]
)

online_security = st.selectbox(
    "Online Security",
    ["Yes", "No", "No internet service"]
)

online_backup = st.selectbox(
    "Online Backup",
    ["Yes", "No", "No internet service"]
)

device_protection = st.selectbox(
    "Device Protection",
    ["Yes", "No", "No internet service"]
)

tech_support = st.selectbox(
    "Tech Support",
    ["Yes", "No", "No internet service"]
)

streaming_tv = st.selectbox(
    "Streaming TV",
    ["Yes", "No", "No internet service"]
)

streaming_movie = st.selectbox(
    "Streaming Movies",
    ["Yes", "No", "No internet service"]
)

# ---------------- ACCOUNT DETAILS ----------------

st.header("3. Account Information")

tenure = st.number_input(
    "Tenure (in Months)",
    min_value=0,
    max_value=72,
    value=1,
    step=1
)

contract = st.selectbox(
    "Contract Type",
    ["Month-to-month", "One year", "Two year"]
)

paperless_billing = st.selectbox(
    "Paperless Billing",
    ["Yes", "No"]
)

payment_method = st.selectbox(
    "Payment Method",
    [
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)"
    ]
)

# ---------------- CHARGES ----------------

st.header("4. Charges")

monthly = st.number_input(
    "Monthly Charges",
    min_value=0.0,
    value=0.0,
    step=1.0
)

total = st.number_input(
    "Total Charges",
    min_value=0.0,
    value=0.0,
    step=1.0
)

# ---------------- PREDICTION ----------------

if st.button("Predict Churn", type="primary"):

    input_data = {
        "gender": gender,
        "senior_citizen": senior_citizen,
        "partner": partner,
        "dependents": dependents,
        "tenure": tenure,
        "phone_service": phone_service,
        "multiple_lines": multiple_lines,
        "internet": internet,
        "online_security": online_security,
        "online_backup": online_backup,
        "device_protection": device_protection,
        "tech_support": tech_support,
        "streaming_tv": streaming_tv,
        "streaming_movie": streaming_movie,
        "contract": contract,
        "paperless_billing": paperless_billing,
        "payment_method": payment_method,
        "monthly": monthly,
        "total": total
    }

    try:
        with st.spinner("Predicting customer churn..."):

            response = requests.post(
                API_URL,
                json=input_data,
                timeout=30
            )

        if response.status_code == 200:

            result = response.json()

            st.subheader("Prediction Result")

            if result["status"] == "Churn":
                st.error("Customer is likely to Churn")
            else:
                st.success("Customer is unlikely to Churn")

            st.metric(
                "Churn Probability",
                f'{result["churn_probability"]}%'
            )

            st.write("**Status:**", result["status"])

        else:
            st.error(
                f"API Error: {response.status_code} - {response.text}"
            )

    except requests.exceptions.ConnectionError:
        st.error("Could not connect to FastAPI server. Please start the backend.")

    except requests.exceptions.Timeout:
        st.error("The API request timed out.")

    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")
