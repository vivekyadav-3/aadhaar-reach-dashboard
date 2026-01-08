import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# 1. Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AadhaarReach Dashboard",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 2. Design System & Styling (CSS Injection)
# -----------------------------------------------------------------------------
st.markdown("""
    <style>
    /* Main Background */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #ffffff;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif;
        color: #f8fafc;
        font-weight: 700;
    }
    
    h1 {
        font-size: 3rem !important;
        background: linear-gradient(to right, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }

    /* Metric Cards */
    div[data-testid="metric-container"] {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s;
    }
    
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        background-color: rgba(255, 255, 255, 0.08);
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid rgba(255,255,255,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2.1 Authentication (Simulated SEO/Login)
# -----------------------------------------------------------------------------
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

def login_screen():
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center; color: #3b82f6;'>AadhaarReach Secure Portal</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #94a3b8;'>Authorized Data Officers Only</p>", unsafe_allow_html=True)
    st.markdown("<hr style='width: 50%; margin: auto; opacity: 0.2;'>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 0.8, 1])
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        username = st.text_input("Officer ID", placeholder="Enter ID")
        password = st.text_input("Password", type="password", placeholder="Enter secure password")
        
        if st.checkbox("I agree to the Data Privacy Act Policy"):
            if st.button("Authenticate Access", use_container_width=True):
                if username == "admin" and password == "uidai@2025":
                    st.session_state['authenticated'] = True
                    st.toast("Access Granted", icon="🔓")
                    st.rerun()
                else:
                    st.error("ACCESS DENIED: Invalid credentials logged.")
        else:
            st.caption("Please accept the policy to proceed.")

if not st.session_state['authenticated']:
    login_screen()
    st.stop()

# -----------------------------------------------------------------------------
# 3. Load Data & Preprocessing
# -----------------------------------------------------------------------------
@st.cache_data
def load_data():
    try:
        # Use utf-8-sig to handle potential BOM (Byte Order Mark) at the start of the file
        df = pd.read_csv('aadhaar_data.csv', encoding='utf-8-sig')
        
        # Standardize column names (remove whitespace, lower case)
        df.columns = [c.lower().strip() for c in df.columns]
        
        # Debug: Check if 'date' exists
        if 'date' not in df.columns:
            st.error(f"Column 'date' not found. Available columns: {list(df.columns)}")
            return pd.DataFrame()
            
        # Parse Dates
        df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
        
        # Create Total Column
        # Ensure age columns are numeric
        for col in ['age_0_5', 'age_5_17', 'age_18_greater']:
            if col in df.columns:
                 df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        if {'age_0_5', 'age_5_17', 'age_18_greater'}.issubset(df.columns):
            df['total_enrolments'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
        else:
            df['total_enrolments'] = 0
        
        return df
    except FileNotFoundError:
        st.error("Data file 'aadhaar_data.csv' not found.")
        return pd.DataFrame()

df = load_data()

# -----------------------------------------------------------------------------
# 4. Sidebar Controls
# -----------------------------------------------------------------------------
st.sidebar.title("Filters")

if not df.empty:
    # 1. Filter by State (New)
    if 'state' in df.columns:
        selected_state = st.sidebar.multiselect(
            "Select State",
            options=df["state"].unique(),
            default=df["state"].unique()[0:1] # Default to first state to avoid clutter
        )
        filtered_df = df[df["state"].isin(selected_state)]
    else:
        filtered_df = df

    # 2. Filter by District (Dependent on State)
    if 'district' in filtered_df.columns:
        available_districts = filtered_df["district"].unique()
        selected_district = st.sidebar.multiselect(
            "Select District",
            options=available_districts,
            default=available_districts
        )
        filtered_df = filtered_df[filtered_df["district"].isin(selected_district)]

    # 3. Date Range Filter
    if not filtered_df['date'].isnull().all():
        min_date = filtered_df['date'].min()
        max_date = filtered_df['date'].max()
        
        start_date, end_date = st.sidebar.date_input(
            "Select Date Range",
            [min_date, max_date],
            min_value=min_date,
            max_value=max_date
        )
        filtered_df = filtered_df[
            (filtered_df['date'] >= pd.to_datetime(start_date)) & 
            (filtered_df['date'] <= pd.to_datetime(end_date))
        ]

    else:
        filtered_df = df

st.sidebar.markdown("---")
st.sidebar.info("AadhaarReach v3.0 \n National Demographic Analytics")

# -----------------------------------------------------------------------------
# 5. Dashboard Header & Key Metrics
# -----------------------------------------------------------------------------
st.title("AadhaarReach Analytics")
st.markdown("### Demographic enrolment trends and operations analytics.")

if not filtered_df.empty:
    # Key Metrics Calculation
    total_enrol = filtered_df['total_enrolments'].sum()
    age_0_5_sum = filtered_df['age_0_5'].sum()
    age_5_17_sum = filtered_df['age_5_17'].sum()
    age_18_plus_sum = filtered_df['age_18_greater'].sum()
    unique_pincodes = filtered_df['pincode'].nunique()

    # Display Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Enrolments", f"{total_enrol:,.0f}")
    with col2:
        st.metric("Infants (0-5)", f"{age_0_5_sum:,.0f}")
    with col3:
        st.metric("Youth (5-17)", f"{age_5_17_sum:,.0f}")
    with col4:
        st.metric("Active Regions (Pincodes)", f"{unique_pincodes}")

    st.markdown("---")

    # -----------------------------------------------------------------------------
    # 6. Visualizations
    # -----------------------------------------------------------------------------
    
    # Row 1: Time Series & Gender
    row1_c1, row1_c2 = st.columns([2, 1])
    
    with row1_c1:
        st.subheader("📅 Monthly Enrolment Trends")
        # Aggregate by Month
        trend_df = filtered_df.set_index('date')
        monthly_trend = trend_df.resample('ME')[['age_0_5', 'age_5_17', 'age_18_greater']].sum().reset_index()
        
        fig_trend = px.line(
            monthly_trend, 
            x='date', 
            y=['age_0_5', 'age_5_17', 'age_18_greater'],
            markers=True,
            labels={'value': 'Enrolments', 'date': 'Month', 'variable': 'Age Group'},
            color_discrete_sequence=['#3b82f6', '#10b981', '#f59e0b']
        )
        fig_trend.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
            hovermode="x unified",
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.1)"),
            legend=dict(orientation="h", y=1.1)
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with row1_c2:
        st.subheader("⚧ Gender Distribution")
        # Gender Chart
        if 'gender' in filtered_df.columns:
            gender_counts = filtered_df.groupby('gender')['total_enrolments'].sum().reset_index()
            fig_gender = px.pie(
                gender_counts, 
                names='gender', 
                values='total_enrolments', 
                hole=0.6,
                color='gender',
                color_discrete_map={'M': '#3b82f6', 'F': '#ec4899', 'T': '#a855f7'}
            )
            fig_gender.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e2e8f0"),
                showlegend=True,
                legend=dict(orientation="h", x=0, y=-0.1)
            )
            st.plotly_chart(fig_gender, use_container_width=True)
        else:
             st.info("Gender data not available.")

    # Row 2: Age Group & Pincode
    row2_c1, row2_c2 = st.columns([1, 2])

    with row2_c1:
        st.subheader("👥 Age Group Distribution")
        # Donut Chart
        age_data = pd.DataFrame({
            'Age Group': ['0-5 Years', '5-17 Years', '18+ Years'],
            'Count': [age_0_5_sum, age_5_17_sum, age_18_plus_sum]
        })
        
        fig_pie = px.pie(
            age_data, 
            names='Age Group', 
            values='Count', 
            hole=0.6,
            color_discrete_sequence=['#3b82f6', '#10b981', '#f59e0b']
        )
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
            showlegend=True,
            legend=dict(orientation="h", x=0, y=-0.1)
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with row2_c2:
        st.subheader("📍 Top Performing Pincodes")
        
        pincode_perf = filtered_df.groupby('pincode')['total_enrolments'].sum().reset_index()
        pincode_perf = pincode_perf.sort_values(by='total_enrolments', ascending=True).tail(10) # Get top 10
        
        # Prepend string to force Categorical axis (fix 751.2k issue)
        pincode_perf['pincode'] = "Pin " + pincode_perf['pincode'].astype(str)
        
        # Horizontal Bar Chart for better readability
        fig_bar = px.bar(
            pincode_perf,
            x='total_enrolments',
            y='pincode',
            orientation='h',
            text='total_enrolments',
            color='total_enrolments',
            color_continuous_scale='Bluyl',
            labels={'total_enrolments': 'Total Enrolments', 'pincode': 'Pincode'}
        )
        fig_bar.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
            xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.1)"),
            yaxis=dict(showgrid=False),
            coloraxis_showscale=False
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # -----------------------------------------------------------------------------
    # 7. Data Export Section
    # -----------------------------------------------------------------------------
    st.markdown("---")
    with st.expander("📂 View Detailed Enrolment Data", expanded=False):
        st.dataframe(filtered_df, use_container_width=True)
        
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="⬇️ Download Filtered Data (CSV)",
            data=csv_data,
            file_name="aadhaar_enrolment_export.csv",
            mime="text/csv",
            help="Click to download the currently filtered dataset."
        )

    st.markdown("<br><p style='text-align: center; font-size: 12px; color: #64748b;'>© 2026 UIDAI Analytics Division | Internal Use Only</p>", unsafe_allow_html=True)

else:
    st.warning("No data found! Check if 'aadhaar_data.csv' is in the folder.")
