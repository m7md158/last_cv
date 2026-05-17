import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

_DARK_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font={"color": "#ffffff"},
)


def create_gauge_chart(confidence: float) -> go.Figure:
    """Confidence gauge indicator chart."""
    bar_color = "#06ffa5" if confidence > 85 else "#ffd60a" if confidence > 70 else "#ff006e"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=confidence,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "AI Confidence %", "font": {"size": 20, "color": "#00d4ff"}},
        number={"suffix": "%", "font": {"size": 40, "color": "#ffffff"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#00d4ff"},
            "bar": {"color": bar_color},
            "steps": [
                {"range": [0, 50], "color": "rgba(255, 0, 110, 0.2)"},
                {"range": [50, 85], "color": "rgba(255, 214, 10, 0.2)"},
                {"range": [85, 100], "color": "rgba(6, 255, 165, 0.2)"},
            ],
            "threshold": {
                "line": {"color": "white", "width": 4},
                "thickness": 0.75,
                "value": confidence,
            },
        },
    ))
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=40, b=20),
        **_DARK_LAYOUT,
    )
    return fig


def create_probability_chart(predictions, class_names: list) -> go.Figure:
    """Horizontal bar chart of class probabilities."""
    df = pd.DataFrame({"Disease": class_names, "Probability": predictions[0] * 100})

    fig = go.Figure(data=[
        go.Bar(
            y=df["Disease"],
            x=df["Probability"],
            orientation="h",
            marker=dict(
                color=df["Probability"],
                colorscale=[[0, "#ff006e"], [0.5, "#ffd60a"], [1, "#06ffa5"]],
                line=dict(color="#00d4ff", width=2),
            ),
            text=df["Probability"].apply(lambda x: f"{x:.1f}%"),
            textposition="outside",
            textfont=dict(size=14, color="#ffffff"),
        )
    ])
    fig.update_layout(
        title="Probability Distribution Across All Classes",
        xaxis_title="Probability (%)",
        height=300,
        plot_bgcolor="rgba(37, 41, 69, 0.4)",
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#ffffff", "size": 12},
        xaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
    )
    return fig


def create_history_chart(history: list):
    """Donut chart of diagnosis distribution for the current session."""
    if not history:
        return None

    df = pd.DataFrame(history)
    disease_counts = df["Result"].value_counts()

    fig = go.Figure(data=[
        go.Pie(
            labels=disease_counts.index,
            values=disease_counts.values,
            hole=0.4,
            marker=dict(
                colors=["#06ffa5", "#00d4ff", "#ff006e"],
                line=dict(color="#ffffff", width=2),
            ),
            textfont=dict(size=14, color="#ffffff"),
        )
    ])
    fig.update_layout(
        title="Session Analysis Distribution",
        height=400,
        **_DARK_LAYOUT,
        showlegend=True,
        legend=dict(bgcolor="rgba(37, 41, 69, 0.6)"),
    )
    return fig
