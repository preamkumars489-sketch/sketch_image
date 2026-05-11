from flask import Flask, request, render_template
import numpy as np
import cv2
import tensorflow as tf
from tensorflow.keras.models import load_model
import pickle

app = Flask(__name__)

model = load_model("sketch2html.keras")

with open("tokenizer.pkl", "rb") as f:
    tokenizer = pickle.load(f)

index_word = {v: k for k, v in tokenizer.word_index.items()}


def generate_html(image):
    image = cv2.resize(image, (224, 224))
    image = image / 255.0
    image = np.expand_dims(image, 0)

    sequence = [tokenizer.word_index.get("<start>", 1)]

    for _ in range(50):
        padded = tf.keras.preprocessing.sequence.pad_sequences([sequence], maxlen=50)

        preds = model.predict([image, padded], verbose=0)
        next_token = np.argmax(preds[0, len(sequence)-1])

        sequence.append(next_token)

        if next_token == tokenizer.word_index.get("<end>"):
            break

    words = [index_word.get(i, "") for i in sequence]
    return " ".join(words)


@app.route("/testapp", methods=["GET", "POST"])
def testapp():
    code = ""

    if request.method == "POST":
        file = request.files["image"]
        img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)

        code = generate_html(img)

    return render_template("testapp.html", code=code)


if __name__ == "__main__":
    app.run(debug=True)
