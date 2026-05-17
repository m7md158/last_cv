import streamlit as st
from PIL import Image
from datetime import datetime

from backend.model import load_model_cached
from backend.predictor import run_prediction
from backend.image_processing import preprocess_image, calculate_severity
from backend.constants import CLASS_NAMES
from frontend.layout import load_css, render_header, render_footer
from frontend.components import (
    render_landing_page,
    render_diagnosis_tab,
    render_analytics_tab,
    render_treatment_tab,
    render_history_tab,
    render_export_tab,
)

# ---------------------------------------------------------------------------
# Page configuration (must be first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Plant Disease AI | Professional Analysis",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------
_SESSION_DEFAULTS = {
    "history": [],
    "comparison_images": [],
    "total_scans": 0,
    "healthy_count": 0,
    "disease_count": 0,
}
for _key, _val in _SESSION_DEFAULTS.items():
    if _key not in st.session_state:
        st.session_state[_key] = _val

# ---------------------------------------------------------------------------
# Layout: CSS → header → sidebar
# ---------------------------------------------------------------------------
load_css()
render_header()

model = load_model_cached()
if model is None:
    st.stop()


# ---------------------------------------------------------------------------
# Main content
# ---------------------------------------------------------------------------
uploaded_file = st.file_uploader(
    "📸 Upload Leaf Image for Analysis",
    type=["jpg", "png", "jpeg"],
    help="Supported formats: JPG, PNG, JPEG",
)

if uploaded_file:
    try:
        image_pil = Image.open(uploaded_file)
    except Exception:
        st.error("❌ Could not open the uploaded file. Please upload a valid JPG or PNG image.")
        st.stop()

    img_tensor, img_resized = preprocess_image(image_pil)

    with st.spinner("🔬 Analysing image with AI model…"):
        class_id, confidence, pred = run_prediction(model, img_tensor)

    predicted_class = CLASS_NAMES[class_id]
    severity_level, severity_score = "None", 0.0
    if class_id != 0:
        severity_level, severity_score = calculate_severity(img_resized)

    # Update session history (skip duplicates from page reruns)
    history = st.session_state["history"]
    if not history or history[-1]["Filename"] != uploaded_file.name:
        st.session_state["total_scans"] += 1
        if class_id == 0:
            st.session_state["healthy_count"] += 1
        else:
            st.session_state["disease_count"] += 1
        history.append({
            "Filename": uploaded_file.name,
            "Result": predicted_class,
            "Confidence": f"{confidence:.1f}%",
            "Severity": severity_level,
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔍 Diagnosis",
        "📊 Analytics Dashboard",
        "💊 Treatment Plan",
        "📜 History & Trends",
        "📤 Export & Share",
    ])

    with tab1:
        render_diagnosis_tab(
            image_pil, uploaded_file, class_id, predicted_class,
            confidence, pred, severity_level, severity_score,
        )
    with tab2:
        render_analytics_tab(pred, class_id, predicted_class, confidence, severity_level, severity_score)
    with tab3:
        render_treatment_tab(predicted_class, class_id, severity_level, severity_score)
    with tab4:
        render_history_tab()
    with tab5:
        render_export_tab(uploaded_file.name, image_pil, predicted_class, confidence, severity_level, severity_score)

else:
    render_landing_page()

render_footer()
