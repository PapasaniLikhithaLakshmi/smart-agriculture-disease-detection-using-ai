"""
AgriDoctor AI - Prediction Engine
Loads the trained CNN model, preprocesses leaf images, runs forward inference,
and computes class probabilities with low-confidence thresholding.
"""

import os
import json
import sys
import torch
import torch.nn.functional as F
from PIL import Image

from model import CropDiseaseCNN, get_inference_transforms
from utils.image_utils import validate_image_quality

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, 'model')
WEIGHTS_PATH = os.path.join(MODEL_DIR, 'crop_disease_model.pt')
CLASSES_PATH = os.path.join(MODEL_DIR, 'classes.json')

DEFAULT_CONFIDENCE_THRESHOLD = float(os.environ.get('CONFIDENCE_THRESHOLD', 60.0))

# Global model cache to avoid reloading on every request
_CACHED_MODEL = None
_CACHED_CLASSES = None


def is_model_available():
    """Checks if the trained model weights and class labels exist."""
    return os.path.exists(WEIGHTS_PATH) and os.path.exists(CLASSES_PATH)


def load_classes():
    """Loads class names list from classes.json."""
    global _CACHED_CLASSES
    if _CACHED_CLASSES is not None:
        return _CACHED_CLASSES

    if not os.path.exists(CLASSES_PATH):
        return ["Healthy", "Diseased"]

    try:
        with open(CLASSES_PATH, 'r') as f:
            _CACHED_CLASSES = json.load(f)
            return _CACHED_CLASSES
    except Exception:
        return ["Healthy", "Diseased"]


def load_model():
    """Loads and caches the trained PyTorch CNN model."""
    global _CACHED_MODEL
    if _CACHED_MODEL is not None:
        return _CACHED_MODEL

    if not is_model_available():
        return None

    classes = load_classes()
    model = CropDiseaseCNN(num_classes=len(classes))
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    try:
        state_dict = torch.load(WEIGHTS_PATH, map_location=device, weights_only=True)
        model.load_state_dict(state_dict)
        model.to(device)
        model.eval()
        _CACHED_MODEL = model
        return _CACHED_MODEL
    except Exception as e:
        print(f"Error loading model weights: {e}")
        return None


def get_supported_classes():
    """Returns the list of classes supported by the currently loaded model."""
    return load_classes()


def predict_image(image_path, confidence_threshold=DEFAULT_CONFIDENCE_THRESHOLD):
    """
    Runs full inference on a given image file.
    Returns a dictionary with:
      - success: bool
      - prediction: str (e.g. 'Healthy' or 'Diseased' or 'Uncertain')
      - confidence: float (0.0 to 100.0)
      - status: str ('healthy' or 'possible_disease' or 'uncertain')
      - raw_prediction: str
      - all_probabilities: dict
      - error: str (if any)
    """
    # 1. Check if model exists
    if not is_model_available():
        return {
            "success": False,
            "error": "AI model is not installed yet. Please train the model using train_model.py and place the generated model in the model folder.",
            "prediction": "Model Missing",
            "confidence": 0.0,
            "status": "uncertain"
        }

    # 2. Validate image quality and format
    is_valid, err_msg = validate_image_quality(image_path)
    if not is_valid:
        return {
            "success": False,
            "error": err_msg,
            "prediction": "Invalid Image",
            "confidence": 0.0,
            "status": "uncertain"
        }

    # 3. Load Model and Preprocess Image
    model = load_model()
    classes = load_classes()
    if model is None:
        return {
            "success": False,
            "error": "Failed to initialize the trained AI model.",
            "prediction": "Model Error",
            "confidence": 0.0,
            "status": "uncertain"
        }

    try:
        image = Image.open(image_path).convert('RGB')
        transform = get_inference_transforms()
        input_tensor = transform(image).unsqueeze(0)  # Add batch dimension (1, 3, 224, 224)

        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        input_tensor = input_tensor.to(device)

        # 4. Model Inference
        with torch.no_grad():
            logits = model(input_tensor)
            probabilities = F.softmax(logits, dim=1).squeeze(0).cpu().numpy()

        # 5. Extract top predicted class and confidence
        top_idx = int(probabilities.argmax())
        raw_prediction = classes[top_idx]
        top_confidence = float(probabilities[top_idx] * 100.0)

        all_probs = {classes[i]: round(float(probabilities[i] * 100.0), 2) for i in range(len(classes))}

        # 6. Apply confidence thresholding for safe farmer decision support
        if top_confidence < confidence_threshold:
            return {
                "success": True,
                "prediction": "Uncertain",
                "confidence": round(top_confidence, 2),
                "status": "uncertain",
                "message": "AI confidence is low. Please upload a clearer image or consult an agricultural expert.",
                "raw_prediction": raw_prediction,
                "all_probabilities": all_probs,
                "error": None
            }

        # Status categorization
        if "healthy" in raw_prediction.lower():
            status = "healthy"
            message = "Leaf appears healthy based on AI pattern analysis."
        else:
            status = "possible_disease"
            message = "Possible disease detected."

        return {
            "success": True,
            "prediction": raw_prediction,
            "confidence": round(top_confidence, 2),
            "status": status,
            "message": message,
            "raw_prediction": raw_prediction,
            "all_probabilities": all_probs,
            "error": None
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Inference error: {str(e)}",
            "prediction": "Error",
            "confidence": 0.0,
            "status": "uncertain"
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python predict.py <path_to_image>")
        sys.exit(1)

    img_file = sys.argv[1]
    print(f"Analyzing image: {img_file}")
    result = predict_image(img_file)
    print("\n--- AI Prediction Result ---")
    print(json.dumps(result, indent=4))
