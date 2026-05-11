import numpy as np
import cv2
import pickle
import tensorflow as tf
from tensorflow.keras.models import load_model

IMG_SIZE = 224
MAX_LEN = 50

model = load_model("sketch2html.keras")

with open("tokenizer.pkl", "rb") as f:
    tokenizer = pickle.load(f)

index_word = {v: k for k, v in tokenizer.word_index.items()}


def generate_html(image):
    image = cv2.resize(image, (IMG_SIZE, IMG_SIZE))
    image = image / 255.0
    image = np.expand_dims(image, 0)

    start_token = tokenizer.word_index.get("<start>", 1)
    end_token = tokenizer.word_index.get("<end>", 2)

    sequence = [start_token]

    for _ in range(MAX_LEN):
        padded = tf.keras.preprocessing.sequence.pad_sequences(
            [sequence], maxlen=MAX_LEN, padding='post'
        )

        preds = model.predict([image, padded], verbose=0)

        next_token = np.argmax(preds[0, len(sequence)-1])

        if next_token == end_token:
            break

        sequence.append(next_token)

    words = [index_word.get(i, "") for i in sequence]
    return " ".join(words)
