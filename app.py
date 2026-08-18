import os
import base64
import numpy as np
from flask import Flask, render_template, request, redirect
from PIL import Image
import io

try:
    from ai_edge_litert.interpreter import Interpreter
except ImportError:
    try:
        import tflite_runtime.interpreter as _tflite
        Interpreter = _tflite.Interpreter
    except ImportError:
        import tensorflow.lite as _tflite
        Interpreter = _tflite.Interpreter

# -----------------------------
# Flask Config
# -----------------------------
app = Flask(__name__)

# -----------------------------
# Load TFLite classification model
model_path = os.path.join(os.path.dirname(__file__), "model.tflite")
interpreter = Interpreter(model_path=model_path)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

IMG_SIZE = 128

CLASS_LABELS = ['biological', 'brown-glass', 'cardboard', 'green-glass',
                'metal', 'paper', 'plastic', 'shoes', 'trash', 'white-glass']

ALLOWED_CLASSES = {
    'paper': 'Paper 📄',
    'cardboard': 'Cardboard 📦',
    'metal': 'Metal 🥫',
    'plastic': 'Plastic 🧴',
    'biological': 'Food Waste 🍎',
    'brown-glass': 'Glass 🫙',
    'green-glass': 'Glass 🫙',
    'white-glass': 'Glass 🫙'
}

RECYCLABLE = ["paper", "cardboard", "metal", "plastic", "brown-glass", "green-glass", "white-glass"]

def preprocess_image(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    img = img.resize((IMG_SIZE, IMG_SIZE))
    img_array = np.array(img).astype('float32')
    img_array = (img_array / 127.5) - 1.0
    img_input = np.expand_dims(img_array, axis=0)
    return img_input

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("file")
        if not file or file.filename == "":
            return redirect(request.url)

        image_bytes = file.read()
        if not image_bytes:
             return redirect(request.url)

        # Base64 encode for rendering on result page without saving to disk
        encoded_image = base64.b64encode(image_bytes).decode('utf-8')
        image_data_url = f"data:{file.content_type};base64,{encoded_image}"

        # Infer
        img_input = preprocess_image(image_bytes)
        interpreter.set_tensor(input_details[0]['index'], img_input)
        interpreter.invoke()
        preds = interpreter.get_tensor(output_details[0]['index'])
        
        class_idx = np.argmax(preds, axis=1)[0]
        original_class = CLASS_LABELS[class_idx]
        confidence = preds[0][class_idx]

        if original_class in ALLOWED_CLASSES:
            display_label = ALLOWED_CLASSES[original_class]
            if original_class in RECYCLABLE:
                bin_type = "Recyclable ♻️"
            else:
                bin_type = "Compostable 🍂"
        else:
            display_label = "Unknown / Other ⚠️"
            bin_type = "Non-Recyclable 🗑️"

        return render_template(
            "result.html",
            image_url=image_data_url,
            label=display_label,
            confidence=f"{confidence*100:.2f}%",
            bin_type=bin_type
        )

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
