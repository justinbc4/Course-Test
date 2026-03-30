# Smart AI Bionic Hand - Complete Step-by-Step Guide

## Project Overview
Build an ESP32-controlled bionic hand with 5 servo motors and 3 EMG muscle sensors (or alternative sensors) that can perform 6 different gestures including a precision pen-holding grip.

---

## 🛒 Components to Buy

### Essential Components
| Component | Quantity | Estimated Price | Notes |
|-----------|----------|-----------------|-------|
| **ESP32 Dev Kit V1** | 1 | $8-12 | WiFi+Bluetooth enabled microcontroller |
| **MG996R Servo Motors** | 5 | $25-35 (5-pack) | High-torque metal gear servos (9kg/cm) |
| **EMG Muscle Sensors (Single Pin)** | 3 | $30-45 | MYOware or compatible single-output EMG sensors |
| **LiPo Battery 7.4V 2000mAh** | 1 | $15-20 | For powering servos (DO NOT power servos from ESP32) |
| **BEC/Voltage Regulator (5V 3A)** | 1 | $5-8 | To step down battery voltage for servos |
| **Jumper Wires (Male-Male, Male-Female)** | 40+ | $5-10 | For all connections |
| **Breadboard or Perfboard** | 1-2 | $5-8 | For prototyping circuits |
| **Micro USB Cable** | 1 | $3-5 | For programming ESP32 |

### Alternative Sensors (Choose ONE option)
#### Option A: Flex Sensors (Finger-mounted)
| Component | Quantity | Price | Notes |
|-----------|----------|-------|-------|
| **Flex Sensors 2.2"** | 5 | $25-35 | One per finger |
| **22kΩ Resistors** | 5 | $2 | For voltage divider circuit |

#### Option B: IMU Gesture Control (Wrist-mounted)
| Component | Quantity | Price | Notes |
|-----------|----------|-------|-------|
| **MPU6050 Accelerometer/Gyro** | 1 | $5-8 | For wrist tilt gesture control |
| **Jumper Wires** | 8 | - | Already listed above |

#### Option C: Button/Foot Pedal Control
| Component | Quantity | Price | Notes |
|-----------|----------|-------|-------|
| **Push Buttons** | 6 | $3-5 | One for each gesture |
| **10kΩ Resistors** | 6 | $1 | Pull-down resistors |

### Structural Components
| Component | Quantity | Price | Notes |
|-----------|----------|-------|-------|
| **3D Printed Hand Parts** | 1 set | $15-30 | Print yourself or order online (InMoov, OpenHand) |
| **Fishing Line (0.3mm)** | 1 spool | $5-8 | For tendon cables |
| **Small Screws (M2, M3)** | 20+ | $5 | For assembly |
| **Heat Shrink Tubing** | 1 pack | $5 | For wire insulation |
| **Velcro Straps** | 4-6 | $5 | For mounting sensors and battery |

### Tools Needed
- Soldering iron and solder
- Wire strippers/cutters
- Screwdriver set
- 3D printer (or access to one)
- Hot glue gun
- Multimeter (optional but recommended)
- Computer with Arduino IDE installed

**Total Estimated Cost:** $120-180 (with EMG sensors) or $100-150 (with alternatives)

---

## 📋 Step 1: Hardware Assembly

### 1.1 3D Print the Hand Structure
1. Download bionic hand STL files from:
   - [InMoov Hand](http://inmoov.fr/hand/)
   - [OpenHand Project](https://openhandproject.org/)
   - Thingiverse search: "bionic hand ESP32"
2. Print all parts using PLA or PETG filament
3. Remove support material and sand rough edges
4. Test fit all joints before final assembly

### 1.2 Install Servo Motors
1. Attach servo horns to each MG996R servo
2. Mount servos in the forearm section of the 3D printed hand
3. Secure with screws provided with servos
4. Ensure servos can rotate freely without obstruction

### 1.3 String the Tendons
1. Cut fishing line to appropriate lengths (measure from servo to fingertip)
2. Thread line through finger guides and attach to servo horns
3. Tie secure knots and seal with super glue
4. Adjust tension so fingers rest in natural open position
5. Test each finger moves smoothly when servo rotates

### 1.4 Mount Sensors (Choose Your Method)

#### Method A: EMG Sensors (Forearm muscles)
1. Identify muscle groups on your forearm:
   - **Sensor 1:** Wrist flexors (palm side, upper forearm)
   - **Sensor 2:** Wrist extensors (back of forearm)
   - **Sensor 3:** Finger flexors (middle forearm)
2. Clean skin with alcohol wipes
3. Attach electrode pads to sensor modules
4. Secure sensors with Velcro straps
5. Route wires to ESP32 connection point

#### Method B: Flex Sensors (On real fingers)
1. Attach flex sensors to the back of each finger using Velcro
2. Create voltage divider circuit for each sensor:
   - Connect one end to 3.3V
   - Connect other end to GPIO pin through 22kΩ resistor to GND
   - Middle junction goes to ESP32 analog pin
3. Route wires to ESP32

#### Method C: MPU6050 (Wrist mount)
1. Mount MPU6050 on wrist strap or glove
2. Connect to ESP32:
   - VCC → 3.3V
   - GND → GND
   - SCL → GPIO21
   - SDA → GPIO22
3. Secure with Velcro

---

## 🔌 Step 2: Wiring Diagram

### ESP32 Pin Connections

#### For EMG Sensors (3 channels)
```
EMG Sensor 1 (Signal) → GPIO32
EMG Sensor 2 (Signal) → GPIO33
EMG Sensor 3 (Signal) → GPIO34
All EMG VCC → 3.3V
All EMG GND → GND
```

#### For Servo Motors (5 fingers)
```
Thumb Servo   → GPIO13
Index Servo   → GPIO12
Middle Servo  → GPIO14
Ring Servo    → GPIO27
Pinky Servo   → GPIO26
All Servo VCC → External 5V (from BEC)
All Servo GND → Common GND (connect to ESP32 GND)
```

#### For MPU6050 (Alternative)
```
MPU6050 VCC → 3.3V
MPU6050 GND → GND
MPU6050 SCL → GPIO21
MPU6050 SDA → GPIO22
```

#### For Flex Sensors (Alternative)
```
Flex Thumb   → GPIO32 (with 22kΩ resistor to GND)
Flex Index   → GPIO33 (with 22kΩ resistor to GND)
Flex Middle  → GPIO34 (with 22kΩ resistor to GND)
Flex Ring    → GPIO35 (with 22kΩ resistor to GND)
Flex Pinky   → GPIO36 (with 22kΩ resistor to GND)
All Flex VCC → 3.3V
```

### Power Distribution
⚠️ **CRITICAL:** Never power servos directly from ESP32!
```
LiPo Battery (7.4V) → BEC Input
BEC Output (5V 3A) → All Servo VCC rails
BEC GND → ESP32 GND (common ground required)
ESP32 VIN → 5V from BEC (or separate USB power)
```

---

## 💻 Step 3: Software Setup

### 3.1 Install Arduino IDE
1. Download from https://www.arduino.cc/en/software
2. Install Arduino IDE 2.x or 1.8.x

### 3.2 Add ESP32 Board Support
1. Open Arduino IDE
2. Go to File → Preferences
3. Add to "Additional Boards Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Go to Tools → Board → Boards Manager
5. Search "ESP32" and install "esp32 by Espressif Systems"
6. Select Board: "DOIT ESP32 DEVKIT V1"

### 3.3 Install Required Libraries
1. Go to Sketch → Include Library → Manage Libraries
2. Install these libraries:
   - **ESP32Servo** by Kevin Harrington (better than default Servo library)
   - **Wire** (built-in, for I2C)
   - **Adafruit MPU6050** (if using IMU)

### 3.4 Upload Firmware
1. Open `firmware/main.ino` in Arduino IDE
2. Select your sensor type by uncommenting the appropriate line:
   ```cpp
   #define SENSOR_TYPE_EMG      // Uncomment for EMG sensors
   // #define SENSOR_TYPE_FLEX  // Uncomment for flex sensors
   // #define SENSOR_TYPE_IMU   // Uncomment for MPU6050
   // #define SENSOR_TYPE_BUTTON // Uncomment for buttons
   ```
3. Connect ESP32 via USB cable
4. Hold BOOT button on ESP32 while connecting USB (if upload fails)
5. Click Upload button
6. Open Serial Monitor (115200 baud) to verify operation

---

## 🎯 Step 4: Calibration & Testing

### 4.1 Servo Testing
1. Upload the firmware with test mode enabled
2. Verify each servo moves to correct positions:
   - REST: All fingers straight (90°)
   - FIST: All fingers curled (0-20°)
   - POINT: Index extended, others curled
   - GRASP: All fingers mid-position (45°)
   - OPEN_HAND: All fingers fully open (120°)
   - HOLD_PEN: Thumb+Index precision grip (60°, 30°)

### 4.2 Sensor Calibration

#### For EMG Sensors:
1. Open Serial Monitor (115200 baud)
2. Relax arm completely, note baseline values
3. Contract each muscle group individually
4. Adjust thresholds in code if needed:
   ```cpp
   const int THRESHOLD_REST = 500;
   const int THRESHOLD_LIGHT = 1500;
   const int THRESHOLD_MEDIUM = 2500;
   const int THRESHOLD_HIGH = 3500;
   ```
5. Test each gesture:
   - **REST:** Completely relax all muscles
   - **OPEN_HAND:** Light contraction of extensors
   - **POINT:** Contract only sensor 1 (wrist flexors)
   - **GRASP:** Medium contraction of sensors 1+2
   - **FIST:** Maximum contraction of all three sensors
   - **HOLD_PEN:** Contract sensors 1+3 while keeping 2 relaxed

#### For Flex Sensors:
1. Bend each finger individually
2. Note ADC values for straight vs bent positions
3. Adjust mapping in code:
   ```cpp
   int flexValue = map(analogRead(pin), 2000, 3500, 0, 180);
   ```

#### For MPU6050:
1. Mount sensor on wrist
2. Test wrist movements:
   - Wrist up (extension) → OPEN_HAND
   - Wrist down (flexion) → FIST
   - Wrist left → POINT
   - Wrist right → GRASP
   - Quick double tap → HOLD_PEN
3. Adjust sensitivity thresholds as needed

### 4.3 Fine-Tuning
1. Adjust servo speeds for natural movement:
   ```cpp
   servo.writeMicroseconds(pulseWidth); // Slower than direct write
   ```
2. Add smoothing filters to sensor readings:
   ```cpp
   int smoothedValue = (prevValue * 0.7) + (newValue * 0.3);
   ```
3. Implement debounce logic to prevent gesture flickering

---

## 🤖 Step 5: AI Model Training (Optional Advanced Feature)

### 5.1 Collect Training Data
1. Connect ESP32 to computer via USB
2. Run data collection script:
   ```bash
   python ai_model/collect_data.py --sensor-type emg --gestures 6
   ```
3. Perform each gesture 50 times, holding for 2 seconds
4. Save dataset as `emg_training_data.csv`

### 5.2 Train Machine Learning Model
1. Install Python dependencies:
   ```bash
   pip install numpy scikit-learn joblib pyserial
   ```
2. Run training script:
   ```bash
   python ai_model/train_model.py --input emg_training_data.csv --output gesture_model.pkl
   ```
3. Model accuracy should be >85%

### 5.3 Deploy Model
1. Convert model to C++ arrays (optional, for embedded inference)
2. Or run Python server for real-time classification:
   ```bash
   python src/main.py --model gesture_model.pkl --port COM3
   ```

---

## 🔧 Step 6: Troubleshooting

### Common Issues & Solutions

**Problem:** Servos jitter or don't move smoothly
- **Solution:** Use external 5V power supply, add 100μF capacitor across servo power rails, use ESP32Servo library

**Problem:** EMG readings are noisy
- **Solution:** Ensure good skin contact, clean skin with alcohol, add software filtering, check grounding

**Problem:** ESP32 won't upload code
- **Solution:** Hold BOOT button while connecting USB, try different USB cable, install CP210x drivers

**Problem:** Gestures trigger incorrectly
- **Solution:** Recalibrate thresholds, add hysteresis to prevent rapid switching, improve sensor placement

**Problem:** Hand lacks grip strength
- **Solution:** Check tendon tension, ensure servos are MG996R (not SG90), reduce friction in finger joints

**Problem:** Battery drains quickly
- **Solution:** Use higher capacity LiPo (3000mAh+), add sleep mode between gestures, reduce servo holding torque

---

## 🚀 Step 7: Advanced Enhancements

### Possible Upgrades
1. **Bluetooth Control:** Connect to smartphone app for remote gesture selection
2. **Voice Commands:** Integrate with Alexa/Google Assistant via ESP32 WiFi
3. **Force Feedback:** Add FSR sensors to fingertips for grip strength adjustment
4. **WiFi IoT:** Control hand over internet, log usage data
5. **Auto-Grasp:** Use ultrasonic sensor to detect objects and auto-close hand
6. **Multiple Profiles:** Save different grip patterns for various tasks
7. **LED Indicators:** Add RGB LEDs to show current gesture mode
8. **Solar Charging:** Add small solar panel for extended battery life

### Code Modifications for Upgrades
```cpp
// Example: Add Bluetooth control
#include <BluetoothSerial.h>
BluetoothSerial BT;

void setup() {
  BT.begin("BionicHand");
}

void loop() {
  if (BT.available()) {
    char command = BT.read();
    executeGesture(command);
  }
}
```

---

## 📊 Performance Specifications

| Metric | Value |
|--------|-------|
| Response Time | <200ms |
| Grip Strength | 2-3 kg (with MG996R) |
| Battery Life | 4-6 hours continuous use |
| Gesture Accuracy | 85-95% (with calibration) |
| Operating Range | 10m (Bluetooth), unlimited (wired) |
| Weight | 400-600g (depending on design) |
| Finger Speed | 0.17 sec/60° rotation |

---

## 📞 Support & Resources

### Helpful Links
- [ESP32 Official Documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/)
- [InMoov Project Community](http://inmoov.fr/forum/)
- [OpenHand Project Files](https://openhandproject.org/)
- [Arduino ESP32 Forum](https://forum.arduino.cc/c/esp32/)

### GitHub Repository
All code and documentation available at:
```
github.com/yourusername/smart-ai-bionic-hand
```

### Safety Warnings
⚠️ **Never** connect servo power directly to ESP32 pins
⚠️ **Always** use common ground between all components
⚠️ **Do not** over-tighten tendons (can damage servos)
⚠️ **Monitor** LiPo battery voltage (don't discharge below 6.0V)
⚠️ **Test** gestures slowly before full-speed operation

---

## 🎉 Conclusion

Congratulations! You now have a fully functional AI-powered bionic hand controlled by muscle signals, flex sensors, or wrist gestures. The system supports 6 distinct grips including a precision pen-holding gesture, making it suitable for daily tasks, robotics projects, or assistive technology applications.

Start with basic gesture testing, then gradually add advanced features like AI classification, Bluetooth control, or force feedback. The modular design allows easy upgrades as your skills and requirements grow.

Happy building! 🦾
