"""
Smart AI Bionic Hand - Gesture Classification Model Training

This script trains a machine learning model to classify hand gestures
from EMG sensor data.
"""

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import os

# Create sample EMG dataset for demonstration
# In production, collect real EMG data from users
def generate_sample_data(n_samples=1000):
    """Generate synthetic EMG data for training"""
    
    # Gestures: 0=REST, 1=FIST, 2=POINT, 3=GRASP, 4=OPEN_HAND
    n_gestures = 5
    n_channels = 4  # Number of EMG sensors
    
    X = []
    y = []
    
    np.random.seed(42)
    
    for gesture in range(n_gestures):
        for _ in range(n_samples // n_gestures):
            # Generate different activation patterns for each gesture
            if gesture == 0:  # REST
                emg_pattern = np.random.normal(100, 50, n_channels)
            elif gesture == 1:  # FIST
                emg_pattern = np.random.normal(800, 100, n_channels)
            elif gesture == 2:  # POINT
                emg_pattern = np.array([
                    np.random.normal(700, 80),   # Channel 0 active
                    np.random.normal(200, 50),   # Channel 1 low
                    np.random.normal(600, 80),   # Channel 2 active
                    np.random.normal(200, 50)    # Channel 3 low
                ])
            elif gesture == 3:  # GRASP
                emg_pattern = np.random.normal(900, 80, n_channels)
            else:  # OPEN_HAND
                emg_pattern = np.random.normal(400, 70, n_channels)
            
            # Ensure non-negative values
            emg_pattern = np.maximum(emg_pattern, 0)
            
            X.append(emg_pattern)
            y.append(gesture)
    
    return np.array(X), np.array(y)


def extract_features(emg_data):
    """Extract features from raw EMG signals"""
    features = []
    
    for sample in emg_data:
        # Time domain features
        mean_val = np.mean(sample)
        std_val = np.std(sample)
        min_val = np.min(sample)
        max_val = np.max(sample)
        
        # Ratio features
        ratio_01 = sample[0] / (sample[1] + 1e-6)
        ratio_23 = sample[2] / (sample[3] + 1e-6)
        
        # Total activation
        total_activation = np.sum(sample)
        
        feature_vector = [
            mean_val, std_val, min_val, max_val,
            ratio_01, ratio_23, total_activation
        ]
        features.append(feature_vector)
    
    return np.array(features)


def train_model():
    """Train the gesture classification model"""
    print("=" * 60)
    print("Smart AI Bionic Hand - Model Training")
    print("=" * 60)
    
    # Generate or load dataset
    print("\n[1/5] Loading dataset...")
    X_raw, y = generate_sample_data(n_samples=2000)
    print(f"Dataset shape: {X_raw.shape}")
    print(f"Classes: {np.unique(y)}")
    
    # Extract features
    print("\n[2/5] Extracting features...")
    X = extract_features(X_raw)
    print(f"Feature shape: {X.shape}")
    
    # Split data
    print("\n[3/5] Splitting data (80% train, 20% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    
    # Normalize features
    print("\n[4/5] Normalizing features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train classifier
    print("\n[5/5] Training Random Forest classifier...")
    clf = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        class_weight='balanced'
    )
    clf.fit(X_train_scaled, y_train)
    
    # Evaluate model
    print("\n" + "=" * 60)
    print("Model Evaluation")
    print("=" * 60)
    
    y_pred_train = clf.predict(X_train_scaled)
    y_pred_test = clf.predict(X_test_scaled)
    
    print(f"\nTraining Accuracy: {accuracy_score(y_train, y_pred_train):.4f}")
    print(f"Test Accuracy: {accuracy_score(y_test, y_pred_test):.4f}")
    
    print("\nClassification Report (Test Set):")
    target_names = ['REST', 'FIST', 'POINT', 'GRASP', 'OPEN_HAND']
    print(classification_report(y_test, y_pred_test, target_names=target_names))
    
    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred_test)
    print(cm)
    
    # Save model and scaler
    print("\n" + "=" * 60)
    print("Saving Model")
    print("=" * 60)
    
    os.makedirs('models', exist_ok=True)
    
    model_path = 'models/gesture_classifier.pkl'
    scaler_path = 'models/scaler.pkl'
    
    joblib.dump(clf, model_path)
    joblib.dump(scaler, scaler_path)
    
    print(f"\n✓ Model saved to: {model_path}")
    print(f"✓ Scaler saved to: {scaler_path}")
    
    # Feature importance
    print("\n" + "=" * 60)
    print("Feature Importance")
    print("=" * 60)
    
    feature_names = [
        'Mean', 'Std', 'Min', 'Max',
        'Ratio_01', 'Ratio_23', 'Total_Activation'
    ]
    
    importances = clf.feature_importances_
    for name, imp in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True):
        print(f"{name:20s}: {imp:.4f}")
    
    print("\n" + "=" * 60)
    print("Training Complete!")
    print("=" * 60)
    
    return clf, scaler


if __name__ == "__main__":
    model, scaler = train_model()
