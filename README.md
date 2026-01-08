# AadhaarReach Analytics

This interactive dashboard visualizes Aadhaar enrolment data, providing insights into demographic trends (Age Groups) and regional performance (Pincodes) over time.

## Features

- **Time Series Analysis**: Track enrolment trends daily.
- **Demographic Insights**: Breakdown by age groups (0-5, 5-17, 18+).
- **Regional Performance**: Top performing pincodes.
- **Filtering**: Filter by District and Date Range.

## Setup & Running

1.  **Navigate to the folder**:

    ```bash
    cd UIDAI
    ```

2.  **Install Dependencies**:

    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the App**:
    ```bash
    streamlit run app.py
    ```

## Deployment to Streamlit Cloud

1.  Push this code to GitHub.
2.  Go to [Streamlit Cloud](https://streamlit.io/cloud).
3.  Connect your GitHub account and select this repository.
4.  Set the "Main file path" to `UIDAI/app.py`.
5.  Click **Deploy**!
