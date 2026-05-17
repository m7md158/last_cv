import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
import urllib.parse
from datetime import datetime

from backend.constants import CLASS_NAMES, RECOMMENDATIONS_DB
from backend.analytics import create_gauge_chart, create_probability_chart, create_history_chart
from backend.image_processing import (
    create_infection_heatmap,
    create_health_indicators,
    create_leaf_comparison,
    create_disease_progression_analysis,
)
from backend.reports import export_to_csv, image_to_png_bytes, create_detailed_report

# ---------------------------------------------------------------------------
# Shared HTML helpers
# ---------------------------------------------------------------------------

def _info_card(bg_color: str, border_color: str, title_color: str, title: str, body: str) -> str:
    return f"""
    <div style='background: {bg_color}; padding: 1.5rem; border-radius: 12px;
                border: 1px solid {border_color};'>
        <h4 style='color: {title_color}; margin: 0;'>{title}</h4>
        <p style='margin: 1rem 0 0 0;'>{body}</p>
    </div>
    """


def _metric_card(bg: str, border: str, title_color: str, title: str, value: str) -> str:
    return f"""
    <div style='background: {bg}; padding: 1.5rem; border-radius: 12px; border: 1px solid {border};'>
        <h4 style='color: {title_color}; margin: 0;'>{title}</h4>
        <h2 style='margin: 0.5rem 0;'>{value}</h2>
    </div>
    """


# ---------------------------------------------------------------------------
# Landing page (shown when no file is uploaded)
# ---------------------------------------------------------------------------

def render_landing_page():
    st.markdown(
        """
        <div style='text-align: center; padding: 3rem 1rem;'>
            <div style='font-size: 120px; margin-bottom: 2rem; animation: pulse 2s infinite;'>🌿</div>
            <h2 style='color: #00d4ff; margin-bottom: 1rem;'>Welcome to Eco-Guard AI</h2>
            <p style='font-size: 1.2rem; color: #b8c1ec; max-width: 600px; margin: 0 auto;'>
                Upload a plant leaf image to start professional AI-powered disease analysis.
                Our advanced deep learning model provides instant diagnosis with expert treatment recommendations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    features = [
        ("#00d4ff", "rgba(0,212,255,0.1)", "🔬", "AI Analysis", "Advanced deep learning detection"),
        ("#06ffa5", "rgba(6,255,165,0.1)", "⚡", "Instant Results", "Real-time diagnosis in seconds"),
        ("#ffd60a", "rgba(255,214,10,0.1)", "💊", "Expert Care", "Professional treatment plans"),
        ("#7b2cbf", "rgba(123,44,191,0.1)", "📊", "Analytics", "Track trends & insights"),
    ]
    cols = st.columns(4)
    for col, (color, bg, icon, title, desc) in zip(cols, features):
        with col:
            st.markdown(
                f"""
                <div style='text-align: center; padding: 1.5rem; background: {bg}; border-radius: 12px;'>
                    <div style='font-size: 3rem;'>{icon}</div>
                    <h4 style='color: {color};'>{title}</h4>
                    <p style='font-size: 0.9rem;'>{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.markdown("### 🚀 Getting Started Guide")
    guide_cols = st.columns(3)
    steps = [
        ("**1. Upload Image**", "- Click 'Browse files'\n- Select clear leaf photo\n- Ensure good lighting"),
        ("**2. Review Analysis**", "- Check diagnosis tab\n- View heatmap visualization\n- Review health indicators"),
        ("**3. Take Action**", "- Follow treatment plan\n- Monitor progress\n- Export reports"),
    ]
    for col, (heading, body) in zip(guide_cols, steps):
        with col:
            st.markdown(f"{heading}\n{body}")


# ---------------------------------------------------------------------------
# Tab 1 – Diagnosis
# ---------------------------------------------------------------------------

def render_diagnosis_tab(image_pil, uploaded_file, class_id, predicted_class, confidence, pred, severity_level, severity_score):
    col1, col2 = st.columns([1, 1.2])

    with col1:
        st.image(image_pil, caption="📸 Original Leaf Image", use_container_width=True)
        with st.expander("📋 Image Details", expanded=False):
            m1, m2 = st.columns(2)
            with m1:
                st.caption(f"**Filename:** {uploaded_file.name}")
                st.caption(f"**Format:** {image_pil.format}")
                st.caption(f"**Mode:** {image_pil.mode}")
            with m2:
                st.caption(f"**Size:** {uploaded_file.size / 1024:.2f} KB")
                st.caption(f"**Dimensions:** {image_pil.size[0]} × {image_pil.size[1]} px")
                st.caption(f"**Aspect Ratio:** {image_pil.size[0] / image_pil.size[1]:.2f}")

    with col2:
        st.markdown("### 🎯 Diagnostic Result")

        if class_id == 0:
            st.success(f"# {predicted_class}")
            st.balloons()
            st.markdown(
                _info_card(
                    "rgba(6,255,165,0.1)", "rgba(6,255,165,0.3)",
                    "#06ffa5", "✅ Plant Status: Healthy",
                    "No disease detected. Continue regular care and monitoring.",
                ),
                unsafe_allow_html=True,
            )
        else:
            st.error(f"# {predicted_class}")
            st.markdown(
                _info_card(
                    "rgba(255,0,110,0.1)", "rgba(255,0,110,0.3)",
                    "#ff006e", "⚠️ Disease Detected",
                    "Immediate action required. Review treatment plan.",
                ),
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.plotly_chart(create_gauge_chart(confidence), use_container_width=True)

        conf_col, m1, m2 = st.columns([2, 1, 1])
        with conf_col:
            if confidence > 90:
                st.success("🎯 **Very High Confidence** – Diagnosis is highly reliable")
            elif confidence > 80:
                st.info("✅ **High Confidence** – Diagnosis is reliable")
            elif confidence > 70:
                st.warning("⚠️ **Moderate Confidence** – Consider expert consultation")
            else:
                st.error("❌ **Low Confidence** – Manual inspection recommended")
        with m1:
            st.metric("Top Probability", f"{confidence:.1f}%")
        with m2:
            second_best = float(np.sort(pred[0])[-2] * 100)
            st.metric("2nd Best", f"{second_best:.1f}%",
                      delta=f"{confidence - second_best:.1f}%", delta_color="normal")

    # Advanced visual analysis
    st.markdown("---")
    st.markdown("### 🔍 Advanced Visual Analysis")

    infection_heatmap = create_infection_heatmap(image_pil, predicted_class)
    health_indicators = create_health_indicators(image_pil)
    leaf_comparison = create_leaf_comparison(image_pil, predicted_class)

    viz1, viz2 = st.columns(2)

    with viz1:
        st.markdown("#### 🩺 Infection Heatmap")
        st.image(infection_heatmap, caption="Red areas indicate potential infection", use_container_width=True)

        if class_id != 0:
            st.markdown(f"**Severity Analysis:** {severity_level}")
            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                st.metric("Infection Rate", f"{severity_score * 100:.1f}%")
            with sc2:
                if severity_score > 0.4:
                    st.error("🛑 Critical")
                elif severity_score > 0.15:
                    st.warning("⚠️ Moderate")
                else:
                    st.info("🟢 Low")
            with sc3:
                affected_area = image_pil.size[0] * image_pil.size[1] * severity_score
                st.metric("Affected Area", f"{affected_area / 1000:.0f} px²")

    with viz2:
        st.markdown("#### 📈 Health Indicators")
        if health_indicators:
            indicator_df = pd.DataFrame({
                "Indicator": list(health_indicators.keys()),
                "Value": list(health_indicators.values()),
            })
            fig_health = px.bar(
                indicator_df, x="Indicator", y="Value",
                color="Value",
                color_continuous_scale=["#ff006e", "#ffd60a", "#06ffa5"],
                title="Leaf Health Metrics",
            )
            fig_health.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#ffffff"),
                height=350,
            )
            st.plotly_chart(fig_health, use_container_width=True)

    # Leaf comparison
    st.markdown("---")
    st.markdown("#### 📊 Leaf Comparison Analysis")
    comp1, comp2 = st.columns(2)

    with comp1:
        st.image(leaf_comparison, caption="Left: Your Leaf | Right: Healthy Reference", use_container_width=True)

    with comp2:
        if health_indicators:
            green_score = health_indicators.get("Green Vitality", 0)
            stress_score = health_indicators.get("Stress Indicators", 0)
            health_score = max(0.0, min(100.0, green_score - stress_score))

            st.markdown("##### 🏆 Overall Health Score")
            s1, s2 = st.columns([3, 1])
            with s1:
                st.progress(health_score / 100)
            with s2:
                st.metric("Score", f"{health_score:.0f}/100")

            if health_score > 80:
                st.success("**Excellent Health** – Plant is thriving")
            elif health_score > 60:
                st.info("**Good Health** – Minor issues, monitor regularly")
            elif health_score > 40:
                st.warning("**Fair Health** – Requires attention")
            else:
                st.error("**Poor Health** – Immediate action needed")

    # Disease progression forecast
    if class_id != 0 and severity_score > 0:
        st.markdown("---")
        st.markdown("#### 📈 Disease Progression Forecast")
        progression_df = create_disease_progression_analysis(predicted_class, severity_score)

        if not progression_df.empty:
            fig_prog = px.line(
                progression_df, x="Day", y="Severity", color="Status",
                markers=True,
                title="Projected Disease Progression (Without Treatment)",
                color_discrete_map={
                    "Early": "#06ffa5", "Moderate": "#ffd60a",
                    "Severe": "#ff7700", "Critical": "#ff006e",
                },
            )
            fig_prog.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#ffffff"),
                height=350,
            )
            st.plotly_chart(fig_prog, use_container_width=True)
            st.info(
                "**💡 Based on this projection:**\n"
                "- Start treatment immediately to slow progression\n"
                "- Monitor daily for changes\n"
                "- Consider professional consultation if progression accelerates"
            )


# ---------------------------------------------------------------------------
# Tab 2 – Analytics Dashboard
# ---------------------------------------------------------------------------

def render_analytics_tab(pred, class_id, predicted_class, confidence, severity_level, severity_score):
    st.markdown("### 📊 Comprehensive Analysis Dashboard")
    st.markdown("#### Class Probability Distribution")
    st.plotly_chart(create_probability_chart(pred, CLASS_NAMES), use_container_width=True)
    st.markdown("---")

    risk_level = "🔴 High" if class_id != 0 else "🟢 None"
    risk_color = "#ff006e" if class_id != 0 else "#06ffa5"
    urgency_map = {"High": ("URGENT", "#ff006e"), "Medium": ("SOON", "#ffd60a")}
    urgency, urgency_color = urgency_map.get(severity_level, ("ROUTINE", "#06ffa5"))

    g1, g2, g3, g4 = st.columns(4)
    cards = [
        (g1, "rgba(0,212,255,0.1)", "rgba(0,212,255,0.3)", "#00d4ff", "🎯 Diagnosis", predicted_class),
        (g2, "rgba(6,255,165,0.1)", "rgba(6,255,165,0.3)", "#06ffa5", "📈 Confidence", f"{confidence:.1f}%"),
        (g3, "rgba(255,0,110,0.1)", "rgba(255,0,110,0.3)", risk_color, "⚠️ Risk Level", risk_level),
        (g4, "rgba(255,214,10,0.1)", "rgba(255,214,10,0.3)", urgency_color, "⏱️ Action Urgency", urgency),
    ]
    for col, bg, border, tc, title, value in cards:
        with col:
            st.markdown(_metric_card(bg, border, tc, title, value), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Tab 3 – Treatment Plan
# ---------------------------------------------------------------------------

def render_treatment_tab(predicted_class, class_id, severity_level, severity_score):
    rec = RECOMMENDATIONS_DB.get(predicted_class, {})

    st.markdown(f"## 📋 Action Plan: {predicted_class}")

    if class_id != 0:
        st.markdown("### 📉 Infection Severity Analysis")
        sc1, sc2, sc3 = st.columns([2, 1, 1])
        with sc1:
            st.progress(min(float(severity_score) + 0.1, 1.0))
            st.caption(f"**Detected Surface Damage:** {severity_score * 100:.1f}%")
        with sc2:
            if severity_level == "High":
                st.error("🛑 CRITICAL")
            elif severity_level == "Medium":
                st.warning("⚠️ MODERATE")
            else:
                st.success("🟢 LOW")
        with sc3:
            days_map = {"High": 1, "Medium": 3}
            days_to_action = days_map.get(severity_level, 7)
            st.metric("Action Within", f"{days_to_action} days")

    st.markdown("---")
    st.markdown("### 💊 Treatment Recommendations")

    rc1, rc2, rc3 = st.columns(3)
    with rc1:
        st.markdown(
            _info_card("rgba(6,255,165,0.1)", "rgba(6,255,165,0.2)", "#06ffa5",
                       "🌿 Organic Treatment", rec.get("organic", "N/A")),
            unsafe_allow_html=True,
        )
    with rc2:
        st.markdown(
            _info_card("rgba(255,214,10,0.1)", "rgba(255,214,10,0.2)", "#ffd60a",
                       "🧪 Chemical Treatment", rec.get("chemical", "N/A")),
            unsafe_allow_html=True,
        )
    with rc3:
        st.markdown(
            _info_card("rgba(0,212,255,0.1)", "rgba(0,212,255,0.2)", "#00d4ff",
                       "🚜 Cultural Practices", rec.get("cultural", "N/A")),
            unsafe_allow_html=True,
        )

    st.markdown("---")
    add1, add2 = st.columns(2)
    with add1:
        st.markdown(
            _info_card("rgba(123,44,191,0.1)", "transparent", "#7b2cbf",
                       "🛡️ Prevention Measures", rec.get("prevention", "N/A")),
            unsafe_allow_html=True,
        )
    with add2:
        st.markdown(
            _info_card("rgba(255,107,53,0.1)", "transparent", "#ff6b35",
                       "⏱️ Treatment Timeline", rec.get("timeline", "N/A")),
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown(
        f"""
        <div style='background: rgba(255,0,110,0.1); padding: 1.5rem; border-radius: 12px;
                    border-left: 6px solid #ff006e;'>
            <h4 style='color: #ff006e; margin: 0;'>⚠️ Important Warning</h4>
            <p style='margin: 1rem 0 0 0;'>{rec.get('warning', 'N/A')}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Tab 4 – History & Trends
# ---------------------------------------------------------------------------

def render_history_tab():
    st.markdown("### 📝 Diagnosis History & Trends")
    history = st.session_state["history"]

    if not history:
        st.info("📊 No analysis history yet. Upload an image to get started!")
        return

    fig_history = create_history_chart(history)
    if fig_history:
        h1, h2 = st.columns(2)
        with h1:
            st.plotly_chart(fig_history, use_container_width=True)
        with h2:
            st.markdown("#### 📊 Summary Statistics")
            total = len(history)
            st.metric("Total Analyses", total)
            df_hist = pd.DataFrame(history)
            for disease in CLASS_NAMES:
                count = len(df_hist[df_hist["Result"] == disease])
                pct = (count / total * 100) if total > 0 else 0.0
                st.metric(disease, count, delta=f"{pct:.1f}%")

    st.markdown("---")
    st.markdown("#### 📋 Detailed History Table")
    st.dataframe(pd.DataFrame(history), use_container_width=True, height=400)


# ---------------------------------------------------------------------------
# Tab 5 – Export & Share
# ---------------------------------------------------------------------------

def render_export_tab(filename, image_pil, predicted_class, confidence, severity_level, severity_score):
    rec = RECOMMENDATIONS_DB.get(predicted_class, {})
    history = st.session_state["history"]

    st.markdown("### 📤 Export & Share Options")

    report_text = create_detailed_report(
        filename, predicted_class, confidence, severity_level, severity_score, rec
    )

    exp1, exp2 = st.columns(2)

    with exp1:
        st.markdown("#### 📄 Download Report")
        st.download_button(
            label="📥 Download Detailed Report (.txt)",
            data=report_text,
            file_name=f"plant_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True,
            type="primary",
        )

        if history:
            csv_data = export_to_csv(history)
            if csv_data:
                st.download_button(
                    label="📊 Download Full History (CSV)",
                    data=csv_data,
                    file_name=f"analysis_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        heatmap_img = create_infection_heatmap(image_pil, predicted_class)
        st.download_button(
            label="🖼️ Download Heatmap Image",
            data=image_to_png_bytes(heatmap_img),
            file_name=f"heatmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
            mime="image/png",
            use_container_width=True,
        )

    with exp2:
        st.markdown("#### 📲 Share Report")
        share_text = (
            f"🌿 Eco-Guard AI Analysis Report\n\n"
            f"Diagnosis: {predicted_class}\n"
            f"Confidence: {confidence:.1f}%\n"
            f"Severity: {severity_level}\n"
            f"Infection Rate: {severity_score * 100:.1f}%\n\n"
            f"Treatment: {rec.get('chemical', 'N/A')}\n\n"
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        encoded = urllib.parse.quote(share_text)

        st.link_button(
            "📲 Share via WhatsApp",
            f"https://wa.me/?text={encoded}",
            use_container_width=True,
            type="secondary",
        )
        st.link_button(
            "📧 Share via Email",
            f"mailto:?subject=Plant Disease Analysis Report&body={encoded}",
            use_container_width=True,
            type="secondary",
        )

    st.markdown("---")
    with st.expander("👁️ Preview Detailed Report", expanded=False):
        st.code(report_text, language=None)
