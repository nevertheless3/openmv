import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
import tensorflow_model_optimization as tfmot
import numpy as np
import matplotlib.pyplot as plt
import os

# Set directory and parameters
data_dir = '/content/drive/MyDrive/victims'
IMG_HEIGHT = 80
IMG_WIDTH = 80
BATCH_SIZE = 16
NUM_CLASSES = len(os.listdir(data_dir))

# Data augmentation (keep for training robustness)
datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=45,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest'
)

all_generator = datagen.flow_from_directory(
    data_dir,
    target_size=(IMG_HEIGHT, IMG_WIDTH),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)

# Dataset splitting
def split_dataset(generator, train_split=0.64, val_split=0.16):
    file_paths = generator.filepaths
    labels = generator.labels
    num_samples = len(file_paths)
    indices = tf.random.shuffle(tf.range(num_samples))
    train_size = int(num_samples * train_split)
    val_size = int(num_samples * val_split)
    test_size = num_samples - train_size - val_size
    train_indices = indices[:train_size]
    val_indices = indices[train_size:train_size + val_size]
    test_indices = indices[train_size + val_size:]
    def create_dataset(indices):
        paths = tf.gather(file_paths, indices)
        lbls = tf.gather(labels, indices)
        return tf.data.Dataset.from_tensor_slices((paths, lbls))
    return create_dataset(train_indices), create_dataset(val_indices), create_dataset(test_indices)

train_ds, val_ds, test_ds = split_dataset(all_generator)

# Preprocessing function
def process_path(file_path, label):
    img = tf.io.read_file(file_path)
    img = tf.image.decode_jpeg(img, channels=3)
    img = tf.image.resize(img, [IMG_HEIGHT, IMG_WIDTH])
    img = img / 255.0
    label = tf.one_hot(label, NUM_CLASSES)
    return img, label

train_dataset = train_ds.map(process_path, num_parallel_calls=tf.data.AUTOTUNE).batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)
val_dataset = val_ds.map(process_path, num_parallel_calls=tf.data.AUTOTUNE).batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)
test_dataset = test_ds.map(process_path, num_parallel_calls=tf.data.AUTOTUNE).batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)

# Define a simplified CNN model (fewer parameters)
model = Sequential([
    Conv2D(8, 3, padding='same', activation='relu', input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)),  # Reduced filters
    MaxPooling2D(),
    Conv2D(16, 3, padding='same', activation='relu'),  # Reduced filters
    MaxPooling2D(),
    Flatten(),
    Dense(16, activation='relu'),  # Reduced dense layer
    Dropout(0.3),
    Dense(NUM_CLASSES, activation='softmax')
])

# Compile and train
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
history = model.fit(train_dataset, epochs=20, validation_data=val_dataset)

# Save the model
model.save(os.path.join(data_dir, 'color_model.keras'))
model = tf.keras.models.load_model(os.path.join(data_dir, 'color_model.keras'))

# Apply aggressive pruning (80% sparsity)
pruning_params = {
    'pruning_schedule': tfmot.sparsity.keras.PolynomialDecay(
        initial_sparsity=0.0,
        final_sparsity=0.8,  # 80% sparsity
        begin_step=0,
        end_step=1000
    )
}
pruned_model = tfmot.sparsity.keras.prune_low_magnitude(model, **pruning_params)
pruned_model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
pruned_model.fit(train_dataset, epochs=10, validation_data=val_dataset,
                 callbacks=[tfmot.sparsity.keras.UpdatePruningStep()])

# Strip pruning wrappers
pruned_model = tfmot.sparsity.keras.strip_pruning(pruned_model)

# Apply aggressive clustering (4 clusters)
cluster_weights = tfmot.clustering.keras.cluster_weights
CentroidInitialization = tfmot.clustering.keras.CentroidInitialization
clustering_params = {
    'number_of_clusters': 4,  # Extremely low clusters
    'cluster_centroids_init': CentroidInitialization.KMEANS_PLUS_PLUS
}
clustered_model = cluster_weights(pruned_model, **clustering_params)
clustered_model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
clustered_model.fit(train_dataset, epochs=5, validation_data=val_dataset)

# Strip clustering
optimized_model = tfmot.clustering.keras.strip_clustering(clustered_model)

# Representative dataset for quantization
def representative_dataset():
    for _ in range(200):  # More samples for better calibration
        data, _ = next(all_generator)
        yield [data.astype(np.float32)]

# Convert to TFLite with full integer quantization
converter = tf.lite.TFLiteConverter.from_keras_model(optimized_model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
converter.representative_dataset = representative_dataset
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.int8
converter.inference_output_type = tf.int8
tflite_model = converter.convert()

# Save the optimized TFLite model
tflite_path = 'hsu_model_optimized.tflite'
with open(tflite_path, 'wb') as f:
    f.write(tflite_model)

# Evaluate the TFLite model
interpreter = tf.lite.Interpreter(model_path=tflite_path)
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

correct = 0
total = 0
for images, labels in test_dataset:
    input_scale, input_zero_point = input_details[0]['quantization']
    images_int8 = (images / input_scale + input_zero_point).numpy().astype(np.int8)
    interpreter.set_tensor(input_details[0]['index'], images_int8)
    interpreter.invoke()
    predictions = interpreter.get_tensor(output_details[0]['index'])
    predicted_labels = np.argmax(predictions, axis=1)
    true_labels = np.argmax(labels, axis=1)
    correct += np.sum(predicted_labels == true_labels)
    total += len(true_labels)

accuracy = correct / total
print(f"Optimized TFLite Model Accuracy: {accuracy}")
print(f"Model Size: {os.path.getsize(tflite_path) / 1024} KB")