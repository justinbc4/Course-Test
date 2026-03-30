"""
Smart AI Bionic Hand - Main Application

This is the main control application that interfaces between
the trained ML model and the hardware firmware.
"""

import serial
import time
import numpy as np
import joblib
import os
from typing import Optional, List


class BionicHandController:
    """Main controller for the smart bionic hand system"""
    
    GESTURES = {
        0: 'REST',
        1: 'FIST',
        2: 'POINT',
        3: 'GRASP',
        4: 'OPEN_HAND'
    }
    
    def __init__(self, serial_port: str = '/dev/ttyUSB0', baud_rate: int = 9600):
        self.serial_port = serial_port
        self.baud_rate = baud_rate
        self.ser: Optional[serial.Serial] = None
        self.model = None
        self.scaler = None
        self.is_connected = False
        
    def connect(self) -> bool:
        """Connect to the microcontroller via serial"""
        try:
            self.ser = serial.Serial(self.serial_port, self.baud_rate, timeout=1)
            time.sleep(2)  # Wait for connection to establish
            self.is_connected = True
            print(f"✓ Connected to {self.serial_port}")
            return True
        except Exception as e:
            print(f"✗ Connection failed: {e}")
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Disconnect from the microcontroller"""
        if self.ser and self.ser.is_open:
            self.ser.close()
            self.is_connected = False
            print("Disconnected from microcontroller")
    
    def load_model(self, model_path: str = '../ai_model/models/gesture_classifier.pkl',
                   scaler_path: str = '../ai_model/models/scaler.pkl') -> bool:
        """Load the trained gesture classification model"""
        try:
            # Try relative path first
            if not os.path.exists(model_path):
                # Try absolute path from workspace
                model_path = os.path.join(os.path.dirname(__file__), 
                                         '../ai_model/models/gesture_classifier.pkl')
                scaler_path = os.path.join(os.path.dirname(__file__),
                                          '../ai_model/models/scaler.pkl')
            
            self.model = joblib.load(model_path)
            self.scaler = joblib.load(scaler_path)
            print(f"✓ Model loaded successfully")
            return True
        except Exception as e:
            print(f"✗ Failed to load model: {e}")
            print("  Run training script first: python ai_model/train_model.py")
            return False
    
    def extract_features(self, emg_data: np.ndarray) -> np.ndarray:
        """Extract features from raw EMG data"""
        # Time domain features
        mean_val = np.mean(emg_data)
        std_val = np.std(emg_data)
        min_val = np.min(emg_data)
        max_val = np.max(emg_data)
        
        # Ratio features
        ratio_01 = emg_data[0] / (emg_data[1] + 1e-6)
        ratio_23 = emg_data[2] / (emg_data[3] + 1e-6)
        
        # Total activation
        total_activation = np.sum(emg_data)
        
        feature_vector = np.array([
            mean_val, std_val, min_val, max_val,
            ratio_01, ratio_23, total_activation
        ]).reshape(1, -1)
        
        return feature_vector
    
    def predict_gesture(self, emg_data: np.ndarray) -> tuple:
        """Predict gesture from EMG data"""
        if self.model is None or self.scaler is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        # Extract features
        features = self.extract_features(emg_data)
        
        # Normalize
        features_scaled = self.scaler.transform(features)
        
        # Predict
        prediction = self.model.predict(features_scaled)[0]
        probability = np.max(self.model.predict_proba(features_scaled))
        
        gesture_name = self.GESTURES.get(prediction, 'UNKNOWN')
        
        return prediction, gesture_name, probability
    
    def send_command(self, command: str):
        """Send command to microcontroller"""
        if not self.is_connected or not self.ser:
            print("Not connected to microcontroller")
            return
        
        try:
            self.ser.write(f"{command}\n".encode())
            time.sleep(0.1)
        except Exception as e:
            print(f"Error sending command: {e}")
    
    def read_serial(self) -> str:
        """Read data from serial port"""
        if not self.is_connected or not self.ser:
            return ""
        
        try:
            if self.ser.in_waiting > 0:
                return self.ser.readline().decode().strip()
        except Exception as e:
            print(f"Error reading serial: {e}")
        
        return ""
    
    def calibrate(self, duration: int = 5) -> dict:
        """Calibrate EMG sensors"""
        print("\nStarting calibration...")
        print(f"Please relax your arm for {duration} seconds")
        
        readings = []
        start_time = time.time()
        
        while time.time() - start_time < duration:
            if self.is_connected and self.ser and self.ser.in_waiting > 0:
                line = self.ser.readline().decode().strip()
                if line and ',' in line:
                    try:
                        values = [float(x) for x in line.split(',')]
                        readings.append(values)
                    except:
                        pass
            
            time.sleep(0.05)
        
        if readings:
            readings = np.array(readings)
            baseline = np.mean(readings, axis=0)
            std_dev = np.std(readings, axis=0)
            
            print(f"\n✓ Calibration complete")
            print(f"  Baseline: {baseline}")
            print(f"  Std Dev:  {std_dev}")
            
            return {'baseline': baseline, 'std_dev': std_dev}
        else:
            print("✗ No readings during calibration")
            return {'baseline': None, 'std_dev': None}
    
    def run_demo(self):
        """Run a demonstration of the bionic hand system"""
        print("\n" + "=" * 60)
        print("Smart AI Bionic Hand - Demo Mode")
        print("=" * 60)
        
        # Simulate EMG readings for different gestures
        test_cases = [
            (np.array([100, 90, 110, 95]), "REST position"),
            (np.array([800, 780, 820, 790]), "FIST clench"),
            (np.array([700, 200, 600, 180]), "POINT gesture"),
            (np.array([900, 880, 920, 890]), "GRASP motion"),
            (np.array([400, 380, 420, 390]), "OPEN HAND"),
        ]
        
        print("\nRunning predictions on test cases:\n")
        
        for emg_data, description in test_cases:
            try:
                gesture_id, gesture_name, confidence = self.predict_gesture(emg_data)
                print(f"Input: {description}")
                print(f"  EMG: {emg_data}")
                print(f"  Predicted: {gesture_name} (confidence: {confidence:.2%})")
                print()
            except Exception as e:
                print(f"Error processing {description}: {e}")
                print()


def main():
    """Main entry point"""
    print("\n" + "=" * 60)
    print("Smart AI Bionic Hand Control System")
    print("=" * 60)
    
    # Initialize controller
    controller = BionicHandController()
    
    # Load the model
    if not controller.load_model():
        print("\nNote: Running in demo mode without hardware connection")
        print("To use with hardware:")
        print("  1. Connect microcontroller via USB")
        print("  2. Run: python ai_model/train_model.py")
        print("  3. Update serial port if needed")
    
    # Run demo
    controller.run_demo()
    
    print("\nDemo complete!")
    print("\nTo use with real hardware:")
    print("  controller.connect()")
    print("  controller.calibrate()")
    print("  # Then start reading EMG sensors and predicting gestures")


if __name__ == "__main__":
    main()
