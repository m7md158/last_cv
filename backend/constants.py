CLASS_NAMES = ["✅ Healthy", "🌫 Powdery Mildew", "🍂 Rust"]

RECOMMENDATIONS_DB = {
    "🌫 Powdery Mildew": {
        "organic": "Mix 1 tbsp baking soda + 1 tsp liquid soap in 1 gallon water.",
        "chemical": "Apply fungicides containing sulfur or potassium bicarbonate.",
        "cultural": "Avoid overhead watering; reduce humidity.",
        "warning": "⚠️ Isolate plant immediately. Spreads fast in humid air.",
        "prevention": "Ensure proper air circulation, avoid overcrowding plants.",
        "timeline": "Treatment should begin immediately. Repeat every 7-10 days.",
    },
    "🍂 Rust": {
        "organic": "Dust plants with sulfur powder early morning.",
        "chemical": "Use copper-based fungicides or myclobutanil.",
        "cultural": "Remove and burn infected leaves. Do NOT compost.",
        "warning": "🚨 Highly contagious spores. Sterilize tools after touching.",
        "prevention": "Water at soil level only. Remove debris around plants.",
        "timeline": "Immediate action required. Reapply treatment every 5-7 days.",
    },
    "✅ Healthy": {
        "organic": "Use compost tea to boost soil health.",
        "chemical": "No chemical treatment needed.",
        "cultural": "Ensure good spacing for airflow.",
        "warning": "✅ Keep monitoring weekly.",
        "prevention": "Maintain regular inspection schedule.",
        "timeline": "Continue preventive care weekly.",
    },
}
