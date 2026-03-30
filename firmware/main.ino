/*
 * Smart AI Bionic Hand - Firmware
 * Microcontroller: ESP32 Dev Kit V1
 * 
 * This firmware reads EMG sensor data and controls servo motors
 * for prosthetic hand movement.
 * 
 * ESP32 Dev Kit V1 Pin Mapping:
 * - ADC1: GPIO32-39 (recommended for analog readings)
 * - PWM: Most GPIO pins support LEDC PWM for servos
 * - Avoid: GPIO6-11 (flash), GPIO34-39 (input only)
 */

#include <Servo.h>

// Define number of fingers/servos
#define NUM_FINGERS 5
#define NUM_EMG_CHANNELS 3  // Using 3 single-pin EMG sensors

// ESP32 Dev Kit V1 Pin Configuration
// Servo pins (GPIO pins with PWM capability)
const int servoPins[NUM_FINGERS] = {13, 12, 14, 27, 26};

// EMG analog input pins (ADC1 channels - GPIO32-39)
// Using 3 sensors: GPIO32, GPIO33, GPIO34
const int emgPins[NUM_EMG_CHANNELS] = {32, 33, 34};

// Servo objects
Servo fingers[NUM_FINGERS];

// EMG sensor readings
int emgValues[NUM_EMG_CHANNELS];
int emgThreshold = 2000;  // Adjusted for ESP32 12-bit ADC (0-4095 range)
                          // Equivalent to ~500 in 10-bit ADC

// Gesture states
enum Gesture {
  OPEN_HAND,
  FIST,
  POINT,
  GRASP,
  HOLD_PEN,
  REST
};

Gesture currentGesture = REST;
Gesture previousGesture = REST;

void setup() {
  Serial.begin(9600);
  
  // ESP32 ADC configuration for better readings
  analogReadResolution(12);  // Set ADC resolution to 12-bit (0-4095)
  analogSetAttenuation(ADC_11db);  // Set attenuation for wider voltage range
  
  // Initialize servos
  for (int i = 0; i < NUM_FINGERS; i++) {
    fingers[i].attach(servoPins[i]);
    fingers[i].write(0);  // Start with open hand
  }
  
  // Initialize EMG pins
  for (int i = 0; i < NUM_EMG_CHANNELS; i++) {
    pinMode(emgPins[i], INPUT);
  }
  
  Serial.println("Smart Bionic Hand Initialized (ESP32 Dev Kit V1)");
  Serial.println("ADC Resolution: 12-bit (0-4095)");
  delay(1000);
}

void loop() {
  // Read EMG sensors
  readEMGSensors();
  
  // Classify gesture based on EMG patterns
  currentGesture = classifyGesture();
  
  // Execute gesture if changed
  if (currentGesture != previousGesture) {
    executeGesture(currentGesture);
    previousGesture = currentGesture;
    
    // Send status to serial
    Serial.print("Gesture: ");
    Serial.println(gestureToString(currentGesture));
  }
  
  delay(50);  // Small delay for stability
}

void readEMGSensors() {
  for (int i = 0; i < NUM_EMG_CHANNELS; i++) {
    emgValues[i] = analogRead(emgPins[i]);
  }
}

Gesture classifyGesture() {
  // Classification using 3 EMG sensors for better gesture recognition
  // Each sensor controls different muscle groups for more precise control
  
  // Read individual sensor values
  int emg0 = emgValues[0];  // First muscle group (e.g., wrist flexor)
  int emg1 = emgValues[1];  // Second muscle group (e.g., wrist extensor)
  int emg2 = emgValues[2];  // Third muscle group (e.g., finger flexor)
  
  // Calculate average and differences for pattern recognition
  int avgEMG = (emg0 + emg1 + emg2) / 3;
  int maxEMG = max(emg0, max(emg1, emg2));
  int minEMG = min(emg0, min(emg1, emg2));
  int diff = maxEMG - minEMG;
  
  // Check if any muscle is active
  if (avgEMG < emgThreshold) {
    return REST;
  }
  
  // Pattern-based gesture classification with 3 sensors
  // Different muscle activation patterns trigger different gestures
  
  // HOLD_PEN: Specific pattern - Sensor 0 & 1 moderate, Sensor 2 low (precision grip)
  if (emg0 > emgThreshold + 250 && emg1 > emgThreshold + 250 && emg2 < emgThreshold + 100) {
    return HOLD_PEN;
  }
  
  // FIST: All three muscles strongly activated
  if (emg0 > emgThreshold + 300 && emg1 > emgThreshold + 300 && emg2 > emgThreshold + 300) {
    return FIST;
  }
  
  // POINT: Only first sensor highly active (index finger control)
  if (emg0 > emgThreshold + 400 && emg1 < emgThreshold + 150 && emg2 < emgThreshold + 150) {
    return POINT;
  }
  
  // GRASP: Two sensors moderately active (thumb + fingers)
  if ((emg0 > emgThreshold + 200 && emg2 > emgThreshold + 200 && emg1 < emgThreshold + 150) ||
      (emg1 > emgThreshold + 200 && emg2 > emgThreshold + 200 && emg0 < emgThreshold + 150)) {
    return GRASP;
  }
  
  // OPEN_HAND: Light activation or specific pattern
  if (avgEMG > emgThreshold && avgEMG < emgThreshold + 200) {
    return OPEN_HAND;
  }
  
  // Default to GRASP for other strong activations
  if (avgEMG > emgThreshold + 200) {
    return GRASP;
  }
  
  return OPEN_HAND;
}

void executeGesture(Gesture gesture) {
  switch (gesture) {
    case OPEN_HAND:
      // Open all fingers
      for (int i = 0; i < NUM_FINGERS; i++) {
        fingers[i].write(0);
      }
      break;
      
    case FIST:
      // Close all fingers
      for (int i = 0; i < NUM_FINGERS; i++) {
        fingers[i].write(90);
      }
      break;
      
    case POINT:
      // Index finger extended, others closed
      fingers[0].write(0);   // Thumb
      fingers[1].write(0);   // Index
      fingers[2].write(90);  // Middle
      fingers[3].write(90);  // Ring
      fingers[4].write(90);  // Pinky
      break;
      
    case GRASP:
      // Partial close for grasping
      for (int i = 0; i < NUM_FINGERS; i++) {
        fingers[i].write(45);
      }
      break;
      
    case HOLD_PEN:
      // Precision grip for holding pen (thumb + index close, others open)
      fingers[0].write(60);  // Thumb - angled for pen grip
      fingers[1].write(30);  // Index - slightly bent to support pen
      fingers[2].write(10);  // Middle - relaxed
      fingers[3].write(10);  // Ring - relaxed
      fingers[4].write(10);  // Pinky - relaxed
      break;
      
    case REST:
      // Relaxed position
      for (int i = 0; i < NUM_FINGERS; i++) {
        fingers[i].write(10);
      }
      break;
  }
}

String gestureToString(Gesture gesture) {
  switch (gesture) {
    case OPEN_HAND: return "OPEN_HAND";
    case FIST: return "FIST";
    case POINT: return "POINT";
    case GRASP: return "GRASP";
    case HOLD_PEN: return "HOLD_PEN";
    case REST: return "REST";
    default: return "UNKNOWN";
  }
}
