import tensorflow as tf
import numpy as np
import json
import os
import sys
from tensorflow.keras.preprocessing import image

# Constants
MODEL_PATH = r"best_model_final.h5"
CLASS_INDEX_PATH = r"class_indices.json"
IMG_SIZE = (224, 224)

# Check if model/indices exist
if not os.path.exists(MODEL_PATH) or not os.path.exists(CLASS_INDEX_PATH):
    print("Error: Missing model or class indices file.")
    print("Please ensure 'best_model_final.h5' and 'class_indices.json' are in this directory.")
    sys.exit(1)

# Load model once (global)
print(f"Loading model from {MODEL_PATH}...")
try:
    model = tf.keras.models.load_model(MODEL_PATH)
    print("✅ Model loaded.")
except Exception as e:
    print(f"❌ Failed to load model: {e}")
    sys.exit(1)

# Load class names
try:
    with open(CLASS_INDEX_PATH, "r") as f:
        class_indices = json.load(f)
    # Invert mapping: ID -> Name
    class_names = {v: k for k, v in class_indices.items()}
    print(f"✅ Loaded {len(class_names)} classes.")
except Exception as e:
    print(f"❌ Failed to load class indices: {e}")
    sys.exit(1)

def predict_plant(img_path):
    """
    Predicts the plant class for a given image path.
    Returns: (class_name, confidence_score)
    """
    if not os.path.exists(img_path):
        return None, 0.0

    try:
        # Load and preprocess image
        img = image.load_img(img_path, target_size=IMG_SIZE)
        img_array = image.img_to_array(img)
        img_array = img_array / 255.0  # Normalize to [0, 1]
        img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension

        # Predict
        preds = model.predict(img_array, verbose=0)
        class_id = np.argmax(preds)
        confidence = preds[0][class_id]

        return class_names[class_id], confidence
    except Exception as e:
        print(f"Error processing image: {e}")
        return None, 0.0

if __name__ == "__main__":
    # CLI Usage
    if len(sys.argv) > 1:
        img_path = sys.argv[1]
        print(f"\n🔍 Analyzing: {img_path}")
        
        plant, conf = predict_plant(img_path)
        
        if plant:
            print("-" * 30)
            print(f"🌿 PREDICTED PLANT:  {plant}")
            print(f"📊 CONFIDENCE:       {conf:.2%}")
            print("-" * 30)
        else:
            print("❌ Could not process image.")
    else:
        print("\nUsage: python predict_image.py <path_to_image>")
        print("Example: python predict_image.py test_image.jpg")
