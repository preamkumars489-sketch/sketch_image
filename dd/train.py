import tensorflow as tf
from tensorflow.keras import layers
import numpy as np
import os
import cv2
import pickle

IMG_SIZE = 224
MAX_LEN = 50
VOCAB_SIZE = 1000

# ----------------------------
# Load Data
# ----------------------------
def load_data(img_dir, label_dir):
    images, texts = [], []

    for file in os.listdir(img_dir):
        if file.endswith(".png"):
            img_path = os.path.join(img_dir, file)
            label_path = os.path.join(label_dir, file.replace(".png", ".txt"))

            img = cv2.imread(img_path)
            img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
            img = img / 255.0
            images.append(img)

            with open(label_path, "r", encoding="utf-8") as f:
                texts.append(f.read())

    return np.array(images), texts


# ----------------------------
# Tokenizer
# ----------------------------
tokenizer = tf.keras.preprocessing.text.Tokenizer(
    num_words=VOCAB_SIZE,
    filters='',
    oov_token="<unk>"
)

def prepare_texts(texts):
    tokenizer.fit_on_texts(texts)
    seqs = tokenizer.texts_to_sequences(texts)
    seqs = tf.keras.preprocessing.sequence.pad_sequences(
        seqs, maxlen=MAX_LEN, padding='post'
    )
    return seqs


# ----------------------------
# Encoder (CNN)
# ----------------------------
def build_encoder():
    base = tf.keras.applications.MobileNetV2(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights='imagenet'
    )
    base.trainable = False

    x = layers.GlobalAveragePooling2D()(base.output)
    x = layers.Dense(256, activation="relu")(x)

    return tf.keras.Model(base.input, x)


# ----------------------------
# Decoder (LSTM)
# ----------------------------
def build_model():
    img_input = layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    text_input = layers.Input(shape=(MAX_LEN,))

    # Encoder
    encoder = build_encoder()
    img_features = encoder(img_input)
    img_features = layers.RepeatVector(MAX_LEN)(img_features)

    # Text embedding
    x_text = layers.Embedding(VOCAB_SIZE, 256)(text_input)

    # Merge
    x = layers.Concatenate()([img_features, x_text])

    x = layers.LSTM(256, return_sequences=True)(x)
    x = layers.LSTM(256, return_sequences=True)(x)

    outputs = layers.Dense(VOCAB_SIZE, activation='softmax')(x)

    model = tf.keras.Model([img_input, text_input], outputs)
    return model


# ----------------------------
# Train
# ----------------------------
images, texts = load_data("static/dataset1/images", "static/dataset1/labels")
seqs = prepare_texts(texts)

model = build_model()
model.compile(
    loss='sparse_categorical_crossentropy',
    optimizer='adam',
    metrics=['accuracy']
)

model.fit(
    [images, seqs],
    np.expand_dims(seqs, -1),
    epochs=10,
    batch_size=8
)

# ----------------------------
# Save (UPDATED)
# ----------------------------
model.save("sketch2html.keras")

with open("tokenizer.pkl", "wb") as f:
    pickle.dump(tokenizer, f)
