import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
import numpy as np
import matplotlib.pyplot as plt
import os

# Set the single directory path (adjust this to your folder location)
data_dir = 'colors_data'  # Change this to your dataset path

# Define image parameters
IMG_HEIGHT = 80
IMG_WIDTH = 80
BATCH_SIZE = 16
NUM_CLASSES = len(os.listdir(data_dir))  # Number of classes based on subfolders

# Create a single ImageDataGenerator for preprocessing
datagen = ImageDataGenerator(rescale=1./255)

# Load all data from the directory
all_generator = datagen.flow_from_directory(
    data_dir,
    target_size=(IMG_HEIGHT, IMG_WIDTH),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)

# Function to split dataset using TensorFlow
def split_dataset(generator, train_split=0.64, val_split=0.16):
    # Get all file paths and labels
    file_paths = generator.filepaths
    labels = generator.labels
    num_samples = len(file_paths)

    # Create indices and shuffle them
    indices = tf.range(num_samples)
    indices = tf.random.shuffle(indices)

    # Calculate split sizes
    train_size = int(num_samples * train_split)
    val_size = int(num_samples * val_split)
    test_size = num_samples - train_size - val_size

    # Split indices
    train_indices = indices[:train_size]
    val_indices = indices[train_size:train_size + val_size]
    test_indices = indices[train_size + val_size:]

    # Create datasets using tf.data.Dataset
    def create_dataset(indices):
        paths = tf.gather(file_paths, indices)
        lbls = tf.gather(labels, indices)
        return tf.data.Dataset.from_tensor_slices((paths, lbls))

    train_ds = create_dataset(train_indices)
    val_ds = create_dataset(val_indices)
    test_ds = create_dataset(test_indices)

    return train_ds, val_ds, test_ds

# Split the dataset
train_ds, val_ds, test_ds = split_dataset(all_generator)

# Function to load and preprocess images
def process_path(file_path, label):
    img = tf.io.read_file(file_path)
    img = tf.image.decode_jpeg(img, channels=3)
    img = tf.image.resize(img, [IMG_HEIGHT, IMG_WIDTH])
    img = img / 255.0
    label = tf.one_hot(label, NUM_CLASSES)
    return img, label

# Prepare datasets for training
train_dataset = train_ds.map(process_path, num_parallel_calls=tf.data.AUTOTUNE)
val_dataset = val_ds.map(process_path, num_parallel_calls=tf.data.AUTOTUNE)
test_dataset = test_ds.map(process_path, num_parallel_calls=tf.data.AUTOTUNE)

# Batch and prefetch datasets
train_dataset = train_dataset.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)
val_dataset = val_dataset.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)
test_dataset = test_dataset.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)

# Build the CNN model
model = Sequential([
    Conv2D(32, 3, padding='same', activation='relu', input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)),  # Increased filters
    MaxPooling2D(),
    Conv2D(64, 3, padding='same', activation='relu'),  # Increased filters
    MaxPooling2D(),
    Conv2D(64, 3, padding='same', activation='relu'),  # Added another layer
    MaxPooling2D(),
    Flatten(),
    Dense(64, activation='relu'),  # Increased dense layer size
    Dropout(0.5),
    Dense(NUM_CLASSES, activation='softmax')
])
# Compile the model
model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Model summary
model.summary()

# Train tNN model
model = Sequential([
    Conv2D(32, 3, padding='same', activation='relu', input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)),  # Increased filters
    MaxPooling2D(),
    Conv2D(64, 3, padding='same', activation='relu'),  # Increased filters
    MaxPooling2D(),
    Conv2D(64, 3, padding='same', activation='relu'),  # Added another layer
    MaxPooling2D(),
    Flatten(),
    Dense(64, activation='relu'),  # Increased dense layer size
    Dropout(0.5),
    Dense(NUM_CLASSES, activation='softmax')
])
# Compile the model
model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Model summary
model.summary()

# Train t
history = model.fit(
    train_dataset,
    epochs=20,
    validation_data=val_dataset
)
test_loss, test_accuracy = model.evaluate(test_dataset)
print(f"Test accuracy: {test_accuracy:.4f}")
print(f"Test loss: {test_loss:.4f}")
import keras
loaded_model = keras.saving.save_model(model , os.path.join(data_dir, 'color_model.keras'))
model = tf.keras.models.load_model(os.path.join(data_dir, 'color_model.keras'))

# Define a representative dataset for quantization
def representative_dataset():
    for _ in range(100):  # Use 100 samples from your dataset
        data, _ = next(all_generator)  # Get a batch from your generator
        yield [data.astype(np.float32)]

# Convert to TFLite with quantization
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
converter.representative_dataset = representative_dataset
converter.target_spec.supported_types = [tf.int8]  # Force INT8 quantization
converter.inference_input_type = tf.int8  # Input type
converter.inference_output_type = tf.int8  # Output type
tflite_model = converter.convert()

# Save the quantized TFLite model
with open('color_model.tflite', 'wb') as f:
    f.write(tflite_model)