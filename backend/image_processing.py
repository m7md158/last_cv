import numpy as np
import cv2
import pandas as pd
from PIL import Image


def preprocess_image(image: Image.Image):
    """Resize and normalise a PIL image for model inference."""
    img_resized = image.resize((224, 224))
    img_arr = np.array(img_resized) / 255.0
    return np.expand_dims(img_arr, 0), img_resized


def calculate_severity(image_pil: Image.Image):
    """
    Estimate disease severity from the fraction of non-green pixels.
    Returns (severity_label, infection_ratio).
    """
    try:
        image_np = np.array(image_pil)
        image_hsv = cv2.cvtColor(image_np, cv2.COLOR_RGB2HSV)

        lower_green = np.array([25, 40, 40])
        upper_green = np.array([90, 255, 255])
        mask = cv2.inRange(image_hsv, lower_green, upper_green)

        total_pixels = image_np.shape[0] * image_np.shape[1]
        healthy_pixels = cv2.countNonZero(mask)
        infection_ratio = 1 - (healthy_pixels / total_pixels)

        if infection_ratio < 0.15:
            return "Low", infection_ratio
        elif infection_ratio < 0.4:
            return "Medium", infection_ratio
        else:
            return "High", infection_ratio
    except Exception:
        return "Unknown", 0.0


def create_infection_heatmap(image_pil: Image.Image, predicted_class: str) -> Image.Image:
    """Overlay infected regions with a red highlight and cyan contours."""
    try:
        img_np = np.array(image_pil)
        heatmap = img_np.copy()

        if predicted_class != "✅ Healthy":
            hsv = cv2.cvtColor(img_np, cv2.COLOR_RGB2HSV)

            if "Powdery" in predicted_class:
                mask1 = cv2.inRange(hsv, np.array([0, 0, 200]), np.array([180, 50, 255]))
                mask2 = cv2.inRange(hsv, np.array([20, 0, 200]), np.array([40, 100, 255]))
                mask = cv2.bitwise_or(mask1, mask2)
            elif "Rust" in predicted_class:
                mask = cv2.inRange(hsv, np.array([5, 100, 100]), np.array([25, 255, 255]))
            else:
                mask = np.zeros(img_np.shape[:2], dtype=np.uint8)

            kernel = np.ones((3, 3), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

            overlay = img_np.copy()
            overlay[mask > 0] = [255, 50, 50]
            heatmap = cv2.addWeighted(img_np, 0.7, overlay, 0.3, 0)

            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(heatmap, contours, -1, (0, 255, 255), 2)

        return Image.fromarray(heatmap)
    except Exception:
        return image_pil


def create_health_indicators(image_pil: Image.Image) -> dict:
    """Return a dict of quantitative leaf-health metrics (percentages / raw values)."""
    try:
        img_np = np.array(image_pil)
        hsv = cv2.cvtColor(img_np, cv2.COLOR_RGB2HSV)
        total = img_np.shape[0] * img_np.shape[1]

        def pixel_pct(lower, upper):
            m = cv2.inRange(hsv, np.array(lower), np.array(upper))
            return (np.sum(m > 0) / total) * 100

        return {
            "Green Vitality": pixel_pct([35, 40, 40], [85, 255, 255]),
            "Stress Indicators": pixel_pct([20, 100, 100], [30, 255, 255]),
            "Damaged Tissue": pixel_pct([10, 100, 20], [20, 255, 200]),
            "Leaf Brightness": float(np.mean(hsv[:, :, 2])),
            "Color Saturation": float(np.mean(hsv[:, :, 1])),
        }
    except Exception:
        return {"Error": 0}


def create_leaf_comparison(image_pil: Image.Image, predicted_class: str) -> Image.Image:
    """Side-by-side comparison of the uploaded leaf and a synthetic healthy reference."""
    healthy_template = np.zeros((224, 224, 3), dtype=np.uint8)
    x, y = np.meshgrid(np.linspace(0, 1, 224), np.linspace(0, 1, 224))

    green_base = 80 + 100 * np.sin(10 * x) * np.cos(10 * y)
    green_variation = 50 * np.sin(20 * x) * np.cos(20 * y)
    veins = 30 * (np.sin(50 * x) * np.cos(50 * y) > 0.7)

    for i in range(224):
        for j in range(224):
            val = int(np.clip(green_base[i, j] + green_variation[i, j] + veins[i, j], 0, 255))
            healthy_template[i, j] = [0, val, 0]

    current_leaf = np.array(image_pil.resize((224, 224)))
    comparison = np.hstack([current_leaf, healthy_template])

    comparison = cv2.putText(
        comparison.copy(), "Your Leaf", (50, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2,
    )
    comparison = cv2.putText(
        comparison, "Healthy Reference", (274, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2,
    )
    return Image.fromarray(comparison)


def create_disease_progression_analysis(
    predicted_class: str, severity_score: float
) -> pd.DataFrame:
    """Simulate disease severity over 21 days without treatment."""
    if predicted_class == "✅ Healthy":
        return pd.DataFrame()

    rows = []
    for day in [0, 3, 7, 14, 21]:
        if severity_score < 0.2:
            progression = severity_score * (1 + day / 7)
        elif severity_score < 0.5:
            progression = severity_score * (1 + day / 5)
        else:
            progression = min(1.0, severity_score * (1 + day / 3))

        if progression > 0.7:
            status = "Critical"
        elif progression > 0.5:
            status = "Severe"
        elif progression > 0.3:
            status = "Moderate"
        else:
            status = "Early"

        rows.append({"Day": day, "Severity": progression * 100, "Status": status})

    return pd.DataFrame(rows)
