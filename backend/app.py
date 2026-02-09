from flask import Flask, request, jsonify, render_template
from tensorflow.keras.models import load_model, Model
from tensorflow.keras.preprocessing import image
import tensorflow as tf
import numpy as np
import os
import json

app = Flask(__name__)

# --- LOAD RESOURCES ---
# We assume the model is one level up from "backend"
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'best_model_final.h5')
CLASS_INDICES_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'class_indices.json')
PLANT_DATA_PATH = os.path.join(os.path.dirname(__file__), 'plant_data.json')

IMG_SIZE = (224, 224)

# Load Model
if os.path.exists(MODEL_PATH):
    print(f"Loading model from {MODEL_PATH}...")
    model = load_model(MODEL_PATH)
    print("✅ Model loaded.")
else:
    print(f"❌ Model NOT found at {MODEL_PATH}")
    model = None

# Load Class Indices
class_names = {}
if os.path.exists(CLASS_INDICES_PATH):
    with open(CLASS_INDICES_PATH, 'r') as f:
        indices = json.load(f)
    # Ensure keys are integers for looking up by index
    class_names = {int(v): k for k, v in indices.items()}
    print(f"✅ Loaded {len(class_names)} classes.")
else:
    print(f"❌ Indices NOT found at {CLASS_INDICES_PATH}")

# Load Plant Data
plant_info = {}
if os.path.exists(PLANT_DATA_PATH):
    with open(PLANT_DATA_PATH, 'r') as f:
        plant_info = json.load(f)
    print("✅ Loaded plant descriptions.")
else:
    print(f"❌ Plant data NOT found at {PLANT_DATA_PATH}")


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'})

    if file and model:
        # Save temp file
        temp_path = os.path.join('backend', 'temp_upload.jpg')
        file.save(temp_path)

        try:
            # Preprocess
            img = image.load_img(temp_path, target_size=IMG_SIZE)
            img_array = image.img_to_array(img)
            img_array = img_array / 255.0
            img_array = np.expand_dims(img_array, axis=0)

            # Predict
            preds = model.predict(img_array)[0] # Get first item in batch
            
            # Get Top 3
            top_k_indices = preds.argsort()[-3:][::-1]
            top_1_idx = top_k_indices[0]
            top_1_conf = float(preds[top_1_idx])
            
            top_1_name = class_names.get(top_1_idx, "Unknown")

            # Determine Result Type
            if top_1_conf >= 0.45:
                # Accept Primary Prediction
                info = plant_info.get(top_1_name, {})
                return jsonify({
                    'status': 'success',
                    'class': top_1_name,
                    'confidence': top_1_conf,
                    'scientific_name': info.get('scientific_name', 'N/A'),
                    'description': info.get('description', 'No description available.'),
                    'uses': info.get('uses', []),
                    'how_to_use': info.get('how_to_use', [])
                })
            else:
                # Return Top 3 Alternatives
                alternatives = []
                for idx in top_k_indices:
                    name = class_names.get(idx, "Unknown")
                    conf = float(preds[idx])
                    alternatives.append({'class': name, 'confidence': conf})
                
                return jsonify({
                    'status': 'uncertain',
                    'alternatives': alternatives
                })

        except Exception as e:
            return jsonify({'error': str(e)})
        finally:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass

    return jsonify({'error': 'Model not loaded'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
