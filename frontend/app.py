import streamlit as st
import requests
import base64
import io
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from PIL import Image
import json
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="HealthGuard AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .risk-low {
        color: #28a745;
        font-weight: bold;
    }
    .risk-medium {
        color: #ffc107;
        font-weight: bold;
    }
    .risk-high {
        color: #dc3545;
        font-weight: bold;
    }
    .advice-box {
        background-color: #f8f9fa;
        border-left: 4px solid #2E86AB;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Backend API configuration
BACKEND_URL = "http://localhost:8000"

def check_backend_connection():
    """Check if backend is running"""
    try:
        backend_url = st.session_state.get('backend_url', BACKEND_URL)
        response = requests.get(f"{backend_url}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def analyze_health_data(form_data, uploaded_file=None):
    """Send data to backend for analysis"""
    try:
        files = None
        if uploaded_file is not None:
            files = {"file": uploaded_file}
        
        backend_url = st.session_state.get('backend_url', BACKEND_URL)
        response = requests.post(
            f"{backend_url}/analyze",
            data=form_data,
            files=files,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Backend error: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Error connecting to backend: {str(e)}")
        return None

def calculate_bmi(height, weight):
    """Calculate BMI"""
    if height > 0 and weight > 0:
        return weight / ((height/100) ** 2)
    return 0

def get_risk_level(score):
    """Get risk level based on score"""
    if score < 0.3:
        return "Low", "risk-low"
    elif score < 0.7:
        return "Medium", "risk-medium"
    else:
        return "High", "risk-high"

def create_risk_gauge(score):
    """Create a risk gauge chart"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = score * 100,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Health Risk Score (%)"},
        delta = {'reference': 50},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 30], 'color': "lightgreen"},
                {'range': [30, 70], 'color': "yellow"},
                {'range': [70, 100], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))
    fig.update_layout(height=300)
    return fig

def create_bmi_chart(bmi):
    """Create BMI category chart"""
    categories = ['Underweight', 'Normal', 'Overweight', 'Obese']
    values = [0, 0, 0, 0]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    
    if bmi < 18.5:
        values[0] = 1
    elif bmi < 25:
        values[1] = 1
    elif bmi < 30:
        values[2] = 1
    else:
        values[3] = 1
    
    fig = go.Figure(data=[go.Bar(
        x=categories,
        y=values,
        marker_color=colors,
        text=[f"BMI: {bmi:.1f}" if values[i] == 1 else "" for i in range(4)],
        textposition='auto',
    )])
    
    fig.update_layout(
        title="BMI Category",
        xaxis_title="Category",
        yaxis_title="Status",
        height=300,
        showlegend=False
    )
    return fig

def main():
    # Initialize session state
    if 'backend_url' not in st.session_state:
        st.session_state.backend_url = BACKEND_URL
    if 'assessments' not in st.session_state:
        st.session_state.assessments = []
    
    # Header
    st.markdown('<h1 class="main-header">🏥 HealthGuard AI</h1>', unsafe_allow_html=True)
    st.markdown("### Your Personal Health Assessment & Risk Analysis Platform")
    
    # Check backend connection
    if not check_backend_connection():
        st.error("⚠️ Backend server is not running. Please start the backend server first.")
        st.info("Run: `cd backend && python -m uvicorn app.main:app --reload` or use `./start_backend.sh`")
        return
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", [
        "Health Assessment", 
        "Dashboard", 
        "Image Analysis", 
        "Health History",
        "Settings"
    ])
    
    if page == "Health Assessment":
        health_assessment_page()
    elif page == "Dashboard":
        dashboard_page()
    elif page == "Image Analysis":
        image_analysis_page()
    elif page == "Health History":
        health_history_page()
    elif page == "Settings":
        settings_page()

def health_assessment_page():
    """Main health assessment form"""
    st.header("📋 Health Assessment Form")
    
    with st.form("health_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Personal Information")
            name = st.text_input("Full Name", placeholder="Enter your full name")
            age = st.number_input("Age", min_value=1, max_value=120, value=30)
            gender = st.selectbox("Gender", ["Male", "Female", "Other", "Prefer not to say"])
            
            st.subheader("Physical Measurements")
            height = st.number_input("Height (cm)", min_value=50, max_value=250, value=170)
            weight = st.number_input("Weight (kg)", min_value=20, max_value=300, value=70)
            
            # Calculate and display BMI
            bmi = calculate_bmi(height, weight)
            if bmi > 0:
                st.metric("BMI", f"{bmi:.1f}")
        
        with col2:
            st.subheader("Health Metrics")
            systolic_bp = st.number_input("Systolic Blood Pressure (mmHg)", min_value=60, max_value=250, value=120)
            diastolic_bp = st.number_input("Diastolic Blood Pressure (mmHg)", min_value=40, max_value=150, value=80)
            
            st.subheader("Lifestyle Factors")
            smoker = st.selectbox("Smoking Status", ["Non-smoker", "Former smoker", "Current smoker"])
            activity_level = st.selectbox("Activity Level", [
                "Sedentary (little/no exercise)",
                "Lightly active (light exercise 1-3 days/week)",
                "Moderately active (moderate exercise 3-5 days/week)",
                "Very active (hard exercise 6-7 days/week)",
                "Extremely active (very hard exercise, physical job)"
            ])
            
            st.subheader("Additional Information")
            lifestyle_text = st.text_area(
                "Describe your lifestyle, diet, and any health concerns", 
                placeholder="e.g., I eat mostly vegetarian, exercise 3 times a week, have family history of diabetes..."
            )
        
        # Image upload
        st.subheader("📸 Upload Health-Related Image (Optional)")
        uploaded_file = st.file_uploader(
            "Upload an image of food, medical report, or health-related content",
            type=['png', 'jpg', 'jpeg'],
            help="Upload images of food for nutrition analysis or medical documents"
        )
        
        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        # Submit button
        submitted = st.form_submit_button("🔍 Analyze My Health", use_container_width=True)
        
        if submitted:
            if not name:
                st.error("Please enter your name")
                return
            
            # Prepare form data
            form_data = {
                "name": name,
                "age": age,
                "gender": gender,
                "height": height,
                "weight": weight,
                "systolic_bp": systolic_bp,
                "diastolic_bp": diastolic_bp,
                "smoker": "true" if "Current smoker" in smoker else "false",
                "activity": activity_level,
                "lifestyle_text": lifestyle_text
            }
            
            # Store form data in session state for processing outside form
            # Store uploaded file as bytes if present
            uploaded_file_bytes = None
            if uploaded_file:
                uploaded_file_bytes = uploaded_file.read()
                uploaded_file.seek(0)  # Reset file pointer
            
            st.session_state.pending_analysis = {
                "form_data": form_data,
                "uploaded_file_bytes": uploaded_file_bytes,
                "uploaded_file_name": getattr(uploaded_file, 'name', 'image') if uploaded_file else None
            }
            st.rerun()  # Trigger rerun to process outside form
    
    # Process analysis outside the form context
    if 'pending_analysis' in st.session_state and st.session_state.pending_analysis:
        pending = st.session_state.pending_analysis
        form_data = pending["form_data"]
        uploaded_file_bytes = pending["uploaded_file_bytes"]
        
        # Clear the pending analysis
        del st.session_state.pending_analysis
        
        # Convert bytes back to file-like object if needed
        uploaded_file = None
        if uploaded_file_bytes:
            uploaded_file = io.BytesIO(uploaded_file_bytes)
            # Only set name if filename was provided
            filename = pending.get("uploaded_file_name")
            if filename:
                uploaded_file.name = filename
        
        # Show progress
        with st.spinner("Analyzing your health data..."):
            result = analyze_health_data(form_data, uploaded_file)
        
        if result:
            display_results(result, form_data)

def display_results(result, form_data):
    """Display analysis results"""
    # Save assessment to session state
    assessment = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "name": form_data.get("name", "Unknown"),
        "risk_score": result.get("prediction", 0),
        "data": form_data,
        "result": result
    }
    
    if 'assessments' not in st.session_state:
        st.session_state.assessments = []
    
    st.session_state.assessments.append(assessment)
    
    st.header("📊 Analysis Results")
    
    # Risk score
    risk_score = result.get("prediction", 0)
    risk_level, risk_class = get_risk_level(risk_score)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Risk Score", f"{risk_score:.1%}")
    
    with col2:
        st.markdown(f'<div class="metric-card"><h3>Risk Level</h3><p class="{risk_class}">{risk_level}</p></div>', 
                   unsafe_allow_html=True)
    
    with col3:
        bmi = calculate_bmi(form_data["height"], form_data["weight"])
        st.metric("BMI", f"{bmi:.1f}")
    
    # Risk gauge
    st.plotly_chart(create_risk_gauge(risk_score), use_container_width=True)
    
    # BMI chart
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(create_bmi_chart(bmi), use_container_width=True)
    
    with col2:
        # Model Information
        st.subheader("Model Information")
        model_info = result.get("model_meta", {})
        st.write(f"**Model:** {model_info.get('model', 'Unknown')}")
        st.write(f"**Trained:** {'✅ Yes' if model_info.get('trained', False) else '⚠️ No (using heuristic)'}")
    
    # Explanability chart
    if result.get("explainability_b64"):
        st.subheader("🔬 Explainability Analysis")
        explain_img = base64.b64decode(result["explainability_b64"])
        st.image(explain_img, use_column_width=True)
    
    # Vision analysis results
    if result.get("vision"):
        st.subheader("📸 Image Analysis")
        vision_data = result["vision"]
        if "error" not in vision_data:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Label", vision_data.get("label", "N/A"))
            with col2:
                st.metric("Confidence", f"{vision_data.get('confidence', 0):.1%}")
            st.caption(f"Method: {vision_data.get('method', 'Unknown')}")
        else:
            st.error(f"Image analysis error: {vision_data['error']}")
    
    # LLM-generated advice
    if result.get("advice"):
        st.subheader("💡 Personalized Health Advice")
        st.markdown(f'<div class="advice-box">{result["advice"]}</div>', unsafe_allow_html=True)
    
    # Recommendations
    st.subheader("📋 Recommended Actions")
    recommendations = generate_recommendations(risk_score, form_data)
    for i, rec in enumerate(recommendations, 1):
        st.markdown(f"{i}. {rec}")
    
    # Download report
    st.download_button(
        "📄 Download Health Report",
        data=generate_report_json(result, form_data),
        file_name=f"health_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )

def generate_recommendations(risk_score, form_data):
    """Generate action recommendations based on risk score"""
    recommendations = []
    
    bmi = calculate_bmi(form_data["height"], form_data["weight"])
    
    if bmi > 25:
        recommendations.append("Consider consulting a nutritionist for weight management")
    
    if form_data.get("systolic_bp", 0) > 140 or form_data.get("diastolic_bp", 0) > 90:
        recommendations.append("Monitor your blood pressure regularly and consult a healthcare provider")
    
    if "smoker" in form_data.get("smoker", "").lower():
        recommendations.append("Quit smoking - seek support from smoking cessation programs")
    
    if risk_score > 0.7:
        recommendations.append("Schedule a comprehensive health checkup with your doctor")
        recommendations.append("Consider lifestyle modifications including diet and exercise")
    elif risk_score > 0.3:
        recommendations.append("Maintain regular health monitoring")
        recommendations.append("Continue healthy habits and regular exercise")
    else:
        recommendations.append("Maintain your current healthy lifestyle")
        recommendations.append("Stay active and eat a balanced diet")
    
    return recommendations

def generate_report_json(result, form_data):
    """Generate JSON report"""
    report = {
        "timestamp": datetime.now().isoformat(),
        "user_data": form_data,
        "analysis": {
            "risk_score": result.get("prediction", 0),
            "model_info": result.get("model_meta", {}),
            "advice": result.get("advice", ""),
            "vision": result.get("vision", {})
        }
    }
    return json.dumps(report, indent=2)

def dashboard_page():
    """Dashboard with overview metrics"""
    st.header("📊 Health Dashboard")
    
    # Check if there's session data
    if 'assessments' not in st.session_state:
        st.session_state.assessments = []
    
    if not st.session_state.assessments:
        st.info("No health assessments yet. Complete a Health Assessment to see your dashboard.")
        return
    
    # Calculate summary metrics
    latest = st.session_state.assessments[-1]
    avg_risk = np.mean([a['risk_score'] for a in st.session_state.assessments])
    trend = calculate_trend(st.session_state.assessments)
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Latest Risk Score", f"{latest['risk_score']:.1%}")
    
    with col2:
        st.metric("Average Risk", f"{avg_risk:.1%}")
    
    with col3:
        st.metric("Trend", trend)
    
    with col4:
        st.metric("Total Assessments", len(st.session_state.assessments))
    
    # Risk trend chart
    if len(st.session_state.assessments) > 1:
        st.subheader("Risk Score Trend")
        dates = [a['timestamp'] for a in st.session_state.assessments]
        scores = [a['risk_score'] for a in st.session_state.assessments]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=[s*100 for s in scores],
            mode='lines+markers',
            name='Risk Score',
            line=dict(color='#2E86AB', width=3),
            marker=dict(size=10)
        ))
        fig.update_layout(
            title="Health Risk Over Time",
            xaxis_title="Date",
            yaxis_title="Risk Score (%)",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent assessments table
    st.subheader("Recent Assessments")
    df = pd.DataFrame(st.session_state.assessments)
    if not df.empty:
        display_df = df[['timestamp', 'name', 'risk_score']].copy()
        display_df['risk_score'] = display_df['risk_score'].apply(lambda x: f"{x:.1%}")
        display_df.columns = ['Date', 'Name', 'Risk Score']
        st.dataframe(display_df, use_container_width=True)

def image_analysis_page():
    """Dedicated page for image analysis"""
    st.header("📸 Image Analysis")
    st.markdown("Upload images of food, medical reports, or health-related content for analysis.")
    
    uploaded_file = st.file_uploader(
        "Choose an image...",
        type=['png', 'jpg', 'jpeg'],
        help="Upload health-related images for analysis"
    )
    
    if uploaded_file:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        with col2:
            if st.button("🔍 Analyze Image", use_container_width=True):
                with st.spinner("Analyzing image..."):
                    try:
                        backend_url = st.session_state.get('backend_url', BACKEND_URL)
                        form_data = {"dummy": "true"}
                        response = requests.post(
                            f"{backend_url}/analyze",
                            data=form_data,
                            files={"file": uploaded_file},
                            timeout=30
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            vision_data = result.get("vision", {})
                            
                            if "error" not in vision_data:
                                st.success("✅ Analysis Complete!")
                                st.metric("Label", vision_data.get("label", "N/A"))
                                st.metric("Confidence", f"{vision_data.get('confidence', 0):.1%}")
                                st.caption(f"Analysis method: {vision_data.get('method', 'Unknown')}")
                            else:
                                st.error(f"Error: {vision_data['error']}")
                        else:
                            st.error(f"Backend error: {response.status_code}")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

def health_history_page():
    """Show historical health data"""
    st.header("📜 Health History")
    
    if 'assessments' not in st.session_state or not st.session_state.assessments:
        st.info("No health history available. Complete a Health Assessment first.")
        return
    
    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        sort_by = st.selectbox("Sort by", ["Date (Newest)", "Date (Oldest)", "Risk Score (High)", "Risk Score (Low)"])
    
    with col2:
        search_name = st.text_input("Search by name", "")
    
    # Filter and sort
    assessments = st.session_state.assessments.copy()
    
    if search_name:
        assessments = [a for a in assessments if search_name.lower() in a.get('name', '').lower()]
    
    if "Newest" in sort_by:
        assessments.reverse()
    elif "High" in sort_by:
        assessments.sort(key=lambda x: x['risk_score'], reverse=True)
    elif "Low" in sort_by:
        assessments.sort(key=lambda x: x['risk_score'])
    
    # Display history
    for assessment in assessments:
        with st.expander(f"{assessment.get('name', 'Unknown')} - {assessment['timestamp']} - Risk: {assessment['risk_score']:.1%}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Risk Score:**", f"{assessment['risk_score']:.1%}")
                st.write("**Date:**", assessment['timestamp'])
            with col2:
                risk_level, _ = get_risk_level(assessment['risk_score'])
                st.write("**Risk Level:**", risk_level)
    
    # Clear history button
    if st.button("🗑️ Clear All History", type="secondary"):
        st.session_state.assessments = []
        st.success("History cleared!")
        st.rerun()

def settings_page():
    """Settings and configuration"""
    st.header("⚙️ Settings")
    
    # Backend configuration
    st.subheader("Backend Configuration")
    backend_url = st.text_input(
        "Backend URL",
        value=st.session_state.get("backend_url", BACKEND_URL),
        help="URL of the backend API server"
    )
    
    if st.button("Save Backend URL"):
        st.session_state.backend_url = backend_url
        st.success("Backend URL saved!")
    
    # Test connection
    st.subheader("Connection Status")
    if check_backend_connection():
        st.success("✅ Connected to backend")
    else:
        st.error("❌ Cannot connect to backend")
        st.info("Make sure the backend server is running")
    
    # About section
    st.subheader("About HealthGuard AI")
    st.markdown("""
    **HealthGuard AI** is an intelligent health assessment platform that combines:
    - Machine learning for health risk prediction
    - Vision AI for analyzing health-related images
    - LLM-powered personalized health advice
    - Explainable AI for transparency
    """)
    
    st.markdown("### Version")
    st.caption("Version 1.0.0")
    
    # Data management
    st.subheader("Data Management")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Export All Data"):
            if 'assessments' in st.session_state:
                data = json.dumps(st.session_state.assessments, indent=2)
                st.download_button(
                    "Download JSON",
                    data=data,
                    file_name=f"healthguard_data_{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json"
                )
            else:
                st.info("No data to export")
    
    with col2:
        if st.button("Clear All Data", type="secondary"):
            st.session_state.clear()
            st.success("All data cleared!")
            st.rerun()

def calculate_trend(assessments):
    """Calculate trend in risk scores"""
    if len(assessments) < 2:
        return "N/A"
    
    recent = assessments[-3:]  # Last 3 assessments
    if len(recent) < 2:
        return "N/A"
    
    trend_val = recent[-1]['risk_score'] - recent[0]['risk_score']
    
    if abs(trend_val) < 0.01:
        return "➡️ Stable"
    elif trend_val > 0:
        return "📈 Increasing"
    else:
        return "📉 Decreasing"

if __name__ == "__main__":
    main()