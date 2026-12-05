"""
backend/explainability.py
Grad-CAM (Gradient-weighted Class Activation Mapping) for the PlantVision leaf
disease classifier.

Why this module exists
----------------------
A plain "rust / healthy" label asks the farmer to trust the model blindly.
Grad-CAM answers the obvious viva question - "how do you know?" - by highlighting
the exact leaf region that drove the prediction. It uses the gradients of the
target class flowing into the last convolutional feature map of MobileNetV2, so
the overlay is produced by the model itself rather than by hand-drawn rules.

The forward pass is deliberately executed layer-by-layer inside a GradientTape
instead of reusing model.output. Keras 3 loads legacy H5 Sequential models with
partially built symbolic graphs, and rebuilding a Functional graph around them is
unreliable; eager execution of the saved layers always works.
"""

import base64
import io
import threading

import numpy as np
import tensorflow as tf
from PIL import Image

IMG_SIZE = (224, 224)

_GRAD_CONV_LAYER = None
_STATE = threading.local()
_HOOK_LOCK = threading.Lock()


def find_grad_layer(model):
    """Return the last spatial feature layer inside the MobileNetV2 backbone.

    ``out_relu`` (the final 7x7x1280 activation) is preferred: it is the last
    layer whose output still has spatial structure, and using the post-ReLU map
    avoids the mostly-negative activations of the raw final Conv2D.
    """
    def _candidates(layers):
        return [
            layer for layer in layers
            if getattr(layer, "output", None) is not None
            and len(layer.output.shape) == 4
            and type(layer).__name__ in ("ReLU", "Activation", "Conv2D", "BatchNormalization")
        ]

    for layer in reversed(model.layers):
        nested = getattr(layer, "layers", None)
        if nested:
            candidates = _candidates(nested)
            if candidates:
                return candidates[-1]
    candidates = _candidates(model.layers)
    if candidates:
        return candidates[-1]
    raise ValueError("No convolutional layer found for Grad-CAM.")


def _forward_with_features(model, arr, class_idx):
    """Run the model normally while capturing one intermediate feature map.

    A tiny temporary hook on the target Conv2D layer is more reliable than
    rebuilding a Functional graph from a legacy H5 Sequential model: residual
    Add layers in MobileNetV2 have multiple inputs and cannot be replayed as a
    flat list. The hook is restored in ``finally`` so concurrent scans are safe.
    """
    global _GRAD_CONV_LAYER
    if _GRAD_CONV_LAYER is None:
        _GRAD_CONV_LAYER = find_grad_layer(model)

    layer = _GRAD_CONV_LAYER
    original_call = layer.call
    dense_layers = [layer for layer in model.layers if type(layer).__name__ == "Dense"]
    if not dense_layers:
        raise ValueError("No classifier Dense layer found for logit gradients.")
    classifier = dense_layers[-1]
    original_dense_call = classifier.call

    def capturing_call(*args, **kwargs):
        output = original_call(*args, **kwargs)
        _STATE.features = output
        return output

    def logit_call(inputs, *args, **kwargs):
        # Differentiating the pre-softmax logits avoids the vanishing gradients
        # that a saturated 99.9% softmax produces on easy leaf images.
        _STATE.logits = tf.matmul(inputs, classifier.kernel) + classifier.bias
        return original_dense_call(inputs, *args, **kwargs)

    with _HOOK_LOCK:
        layer.call = capturing_call
        classifier.call = logit_call
        try:
            with tf.GradientTape() as tape:
                model(arr, training=False)
                features = getattr(_STATE, "features", None)
                logits = getattr(_STATE, "logits", None)
                if features is None or logits is None:
                    raise ValueError("Could not capture the feature maps or logits.")
                score = logits[:, class_idx]
            return score, features, tape
        finally:
            layer.call = original_call
            classifier.call = original_dense_call
            for name in ("features", "logits"):
                if hasattr(_STATE, name):
                    delattr(_STATE, name)


def compute_heatmap(model, arr, class_idx):
    """Compute a normalised 0..1 Grad-CAM heatmap for one input image.

    arr has shape (1, 224, 224, 3) and is already rescaled to [0, 1].
    """
    score, features, tape = _forward_with_features(model, arr, class_idx)
    gradients = tape.gradient(score, features)
    if gradients is None:
        raise ValueError("No gradient reached the target convolutional layer.")

    # One weight per convolution channel = global average of that channel's gradient.
    channel_weights = tf.reduce_mean(gradients, axis=(1, 2))
    maps = features[0]
    weights = channel_weights[0]

    cam = tf.reduce_sum(maps * weights[tf.newaxis, tf.newaxis, :], axis=-1)
    cam = tf.nn.relu(cam)
    cam = cam - tf.reduce_min(cam)
    cam = cam / (tf.reduce_max(cam) + 1e-8)

    cam = tf.image.resize(cam[..., tf.newaxis], IMG_SIZE, method="bilinear")[..., 0]
    return np.clip(cam.numpy(), 0.0, 1.0)


def jet_colormap(values):
    """Compact NumPy implementation of the classic blue->green->red jet palette."""
    x = np.clip(values, 0.0, 1.0)
    r = np.clip(1.5 - np.abs(4.0 * x - 3.0), 0.0, 1.0)
    g = np.clip(1.5 - np.abs(4.0 * x - 2.0), 0.0, 1.0)
    b = np.clip(1.5 - np.abs(4.0 * x - 1.0), 0.0, 1.0)
    return np.stack([r, g, b], axis=-1)


def build_overlay(original_image, heatmap, alpha=0.5):
    """Blend the jet heatmap over the original leaf photo and return a PIL image."""
    base = original_image.convert("RGB").resize(IMG_SIZE)
    base_arr = np.asarray(base, dtype=np.float32) / 255.0
    heat_arr = jet_colormap(heatmap)
    blended = (1.0 - alpha) * base_arr + alpha * heat_arr
    return Image.fromarray(np.uint8(np.clip(blended * 255.0, 0, 255)))


def _to_data_uri(image, quality=82, max_side=512):
    if max(image.size) > max_side:
        scale = max_side / max(image.size)
        image = image.resize(
            (max(1, int(image.width * scale)), max(1, int(image.height * scale)))
        )
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=quality)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def explain_prediction(model, arr, class_idx, original_image, threshold=0.55):
    """Return a JSON-serialisable explanation for a disease prediction.

    Never raises: if the explainability pass fails, the caller still returns the
    diagnosis with ``available=False`` so the core feature is unaffected.
    """
    try:
        heatmap = compute_heatmap(model, arr, class_idx)
        overlay = build_overlay(original_image, heatmap)
        coverage = float(np.mean(heatmap >= threshold) * 100.0)
        layer_name = _GRAD_CONV_LAYER.name if _GRAD_CONV_LAYER is not None else "conv"
        return {
            "available": True,
            "heatmap": _to_data_uri(overlay),
            "method": "Grad-CAM",
            "focused_layer": layer_name,
            "affected_area_pct": round(coverage, 1),
            "threshold": threshold,
        }
    except Exception as exc:  # pragma: no cover - depends on TF/Keras runtime
        return {
            "available": False,
            "error": str(exc),
            "method": "Grad-CAM",
            "heatmap": None,
            "affected_area_pct": None,
        }
