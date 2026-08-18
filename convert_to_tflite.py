import tensorflow as tf
import os

model_path = os.path.join("waste detection app", "efficientnet_b0_best.keras")
tflite_path = os.path.join("waste detection app", "model.tflite")

print(f"Loading Keras model from {model_path}...")
model = tf.keras.models.load_model(model_path)

print("Converting model to TFLite...")
converter = tf.lite.TFLiteConverter.from_keras_model(model)
# Optional: Add quantization to further reduce size
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

print(f"Saving TFLite model to {tflite_path}...")
with open(tflite_path, 'wb') as f:
    f.write(tflite_model)

print("Conversion complete!")
