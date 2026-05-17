import numpy as np


def run_prediction(model, img_tensor):
    """
    Run inference and return (class_id, confidence_percent, raw_predictions).
    """
    pred = model.predict(img_tensor, verbose=0)
    class_id = int(np.argmax(pred))
    confidence = float(pred[0][class_id] * 100)
    return class_id, confidence, pred
