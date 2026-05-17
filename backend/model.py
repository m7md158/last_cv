import json

import h5py
import streamlit as st
from tensorflow.keras.models import load_model, model_from_json


# Config-patching helpers (Keras 3 → Keras 2 compatibility)

def _is_k3_obj(obj: dict) -> bool:
    """True for the {'class_name', 'config', 'module', 'registered_name'} dicts
    that Keras 3 uses wherever Keras 2 used plain {'class_name', 'config'} dicts."""
    return "class_name" in obj and "registered_name" in obj


def _fix(obj):
    """Recursively normalise a Keras-3 config tree to Keras-2 format."""
    if isinstance(obj, dict):
        # DTypePolicy  →  plain dtype string  (e.g. 'float32')
        if obj.get("class_name") == "DTypePolicy":
            return obj.get("config", {}).get("name", "float32")

        # Strip Keras-3-only metadata keys from serialised-object dicts
        if _is_k3_obj(obj):
            obj = {k: v for k, v in obj.items()
                   if k not in ("module", "registered_name")}

        result = {k: _fix(v) for k, v in obj.items()}

        # InputLayer: 'batch_shape' → 'batch_input_shape'
        if result.get("class_name") == "InputLayer":
            cfg = result.get("config", {})
            if "batch_shape" in cfg:
                cfg["batch_input_shape"] = cfg.pop("batch_shape")

        return result

    if isinstance(obj, list):
        return [_fix(item) for item in obj]

    return obj


# Model loader

def _load_compat(path: str):
    """Load an .h5 model that may have been saved with Keras 3."""
    with h5py.File(path, "r") as f:
        raw = f.attrs.get("model_config")
        if raw is None:
            raise ValueError("No model_config found in the H5 file.")
        config = _fix(json.loads(raw))

    model = model_from_json(json.dumps(config))
    model.load_weights(path)
    return model


@st.cache_resource
def load_model_cached():
    path = "plant_disease_model.h5"
    try:
        # Fast path: model was saved with Keras 2 — loads directly.
        return load_model(path, compile=False)
    except FileNotFoundError:
        st.error(
            "⚠️ **Model file not found!**\n\n"
            "Please ensure `plant_disease_model.h5` is in the same directory as `app.py`."
        )
        return None
    except Exception:
        pass  # Fall through to compatibility loader

    try:
        # Compat path: patch the Keras-3 config before loading.
        return _load_compat(path)
    except Exception as e:
        st.error(f"❌ Error loading model: {e}")
        return None
