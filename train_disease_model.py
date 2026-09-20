"""
train_disease_model.py
Trains a jasmine leaf disease classifier using MobileNetV2 transfer learning.

Prerequisite: run split_dataset.py first so data/split/{train,val,test} exist.

Run:
    python train_disease_model.py
"""

import os
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt

# ---- CONFIG ----
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS_HEAD = 10       # training just the new classifier head
EPOCHS_FINE_TUNE = 5   # fine-tuning the top layers of MobileNetV2
TRAIN_DIR = os.path.join("data", "split", "train")
VAL_DIR = os.path.join("data", "split", "val")
TEST_DIR = os.path.join("data", "split", "test")
MODEL_SAVE_PATH = os.path.join("models", "jasmine_disease_model.h5")
# -----------------

os.makedirs("models", exist_ok=True)

# ---- 1. Data loading + augmentation ----
train_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    rotation_range=25,
    width_shift_range=0.15,
    height_shift_range=0.15,
    shear_range=0.1,
    zoom_range=0.2,
    horizontal_flip=True,
    brightness_range=[0.8, 1.2],
    fill_mode="nearest",
)
val_test_datagen = ImageDataGenerator(rescale=1.0 / 255)

train_gen = train_datagen.flow_from_directory(
    TRAIN_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode="categorical"
)
val_gen = val_test_datagen.flow_from_directory(
    VAL_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode="categorical"
)
test_gen = val_test_datagen.flow_from_directory(
    TEST_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE, class_mode="categorical", shuffle=False
)

num_classes = train_gen.num_classes
class_indices = train_gen.class_indices
print("Class mapping:", class_indices)

# ---- 2. Build model (transfer learning) ----
base_model = MobileNetV2(input_shape=IMG_SIZE + (3,), include_top=False, weights="imagenet")
base_model.trainable = False  # freeze the pretrained backbone initially

model = models.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.3),
    layers.Dense(num_classes, activation="softmax"),
])

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    loss="categorical_crossentropy",
    metrics=["accuracy"],
)
model.summary()

# ---- 3. Train the classifier head ----
callbacks = [
    tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
    tf.keras.callbacks.ModelCheckpoint(MODEL_SAVE_PATH, monitor="val_accuracy", save_best_only=True),
]

history_head = model.fit(
    train_gen,
    validation_data=val_gen,
    epochs=EPOCHS_HEAD,
    callbacks=callbacks,
)

# ---- 4. Fine-tune: unfreeze top layers of MobileNetV2 ----
base_model.trainable = True
fine_tune_at = len(base_model.layers) - 30  # unfreeze only the last 30 layers
for layer in base_model.layers[:fine_tune_at]:
    layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),  # much lower LR for fine-tuning
    loss="categorical_crossentropy",
    metrics=["accuracy"],
)

history_fine = model.fit(
    train_gen,
    validation_data=val_gen,
    epochs=EPOCHS_FINE_TUNE,
    callbacks=callbacks,
)

# ---- 5. Evaluate on the held-out test set ----
test_loss, test_acc = model.evaluate(test_gen)
print(f"\nFinal Test Accuracy: {test_acc:.4f}")
print(f"Final Test Loss: {test_loss:.4f}")

# ---- 6. Save final model ----
model.save(MODEL_SAVE_PATH)
print(f"\nModel saved to: {MODEL_SAVE_PATH}")

# ---- 7. Plot training curves ----
def plot_history(h1, h2, key, ylabel):
    plt.figure()
    plt.plot(h1.history[key] + h2.history[key], label=f"train_{key}")
    plt.plot(h1.history[f"val_{key}"] + h2.history[f"val_{key}"], label=f"val_{key}")
    plt.axvline(x=len(h1.history[key]) - 1, color="gray", linestyle="--", label="fine-tune start")
    plt.xlabel("Epoch")
    plt.ylabel(ylabel)
    plt.title(f"{ylabel} over Training")
    plt.legend()
    plt.savefig(os.path.join("models", f"{key}_curve.png"))
    print(f"Saved plot: models/{key}_curve.png")

plot_history(history_head, history_fine, "accuracy", "Accuracy")
plot_history(history_head, history_fine, "loss", "Loss")
