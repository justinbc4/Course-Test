# Smart AI Bionic Hand - Setup Guide

## Prerequisites

### Hardware
- **ESP32 Dev Kit V1** (recommended) or Arduino Mega 2560
- **EMG sensors**: 
  - Option A: 4x EMG sensors for advanced gesture recognition
  - Option B: 3x EMG sensors with single signal pin each (recommended balance of simplicity and control)
  - Option C: 1x EMG sensor (simplest setup, intensity-based gestures)
  - Recommended: MyoWare Muscle Sensor or similar
- 5x Servo motors (MG996R or similar high-torque servos)
- Jumper wires and breadboard
- 7.4V LiPo battery with voltage regulator
- Micro USB cable for ESP32 programming

### Software
- Python 3.8+
- Arduino IDE (for firmware upload)
- ESP32 board support package for Arduino IDE
- Required Python packages (see below)

## Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/smart-bionic-hand.git
cd smart-bionic-hand
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

Required packages:
- numpy
- scikit-learn
- joblib
- pyserial

### 3. Arduino IDE Setup for ESP32

#### Install ESP32 Board Support
1. Open Arduino IDE
2. Go to **File > Preferences**
3. Add this URL to "Additional Board Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Go to **Tools > Board > Boards Manager**
5. Search for "ESP32" and install "ESP32 by Espressif Systems"
6. Select **Tools > Board > ESP32 Arduino > DOIT ESP32 DEVKIT V1**
7. Install the Servo library:
   - Go to **Sketch > Include Library > Manage Libraries**
   - Search for "ESP32Servo" and install it
8. Open `firmware/main.ino` in Arduino IDE
9. Upload the firmware

**Note:** If you encounter upload issues, hold the BOOT button on ESP32 while connecting USB, then release after upload starts.

## Hardware Assembly

### Wiring Diagram

#### ESP32 Dev Kit V1 Pin Configuration

**Option A: Multiple EMG Sensors (4 channels)**
```
EMG Channel 0 -> GPIO32 (ADC1_CH4)
EMG Channel 1 -> GPIO33 (ADC1_CH5)
EMG Channel 2 -> GPIO34 (ADC1_CH6)
EMG Channel 3 -> GPIO35 (ADC1_CH7)
VCC -> 3.3V or 5V (check sensor specs)
GND -> GND
```

**Option B: Three EMG Sensors (3 channels - Recommended)**
```
EMG Channel 0 -> GPIO32 (ADC1_CH4)
EMG Channel 1 -> GPIO33 (ADC1_CH5)
EMG Channel 2 -> GPIO34 (ADC1_CH6)
VCC -> 3.3V or 5V (check sensor specs for each sensor)
GND -> GND (common ground for all sensors)
```

**Option C: Single EMG Sensor (1 channel - Simplified)**
```
EMG Signal Pin -> GPIO32 (ADC1_CH4)
EMG VCC -> 3.3V or 5V (check sensor specs)
EMG GND -> GND
```

**Note for Single-Pin Signal Sensors:** Most EMG sensor modules (like MyoWare) have three connection points: VCC (power), GND (ground), and SIG (signal). The SIG pin is the "single pin" that outputs an analog voltage proportional to muscle activity. Each sensor module requires its own VCC and GND connections for power, plus one signal wire to the ESP32 GPIO pin.

**Servo Motors to ESP32:**
```
Servo 1 (Thumb)  -> GPIO13
Servo 2 (Index)  -> GPIO12
Servo 3 (Middle) -> GPIO14
Servo 4 (Ring)   -> GPIO27
Servo 5 (Pinky)  -> GPIO26
VCC -> External 5V supply (do NOT power from ESP32!)
GND -> Common ground with ESP32
```

**Important ESP32 Notes:**
- GPIO34-39 are input-only pins (perfect for EMG sensors)
- Use ADC1 channels (GPIO32-39) for better analog readings
- Servos require external power supply (ESP32 cannot provide enough current)
- Ensure common ground between ESP32 and servo power supply

### EMG Sensor Placement

**For Three EMG Sensors (Recommended Configuration):**
Place the three sensors on different forearm muscle groups for pattern-based gesture recognition:
- **Sensor 0 (GPIO32)**: Flexor carpi radialis (inner forearm, controls wrist flexion)
- **Sensor 1 (GPIO33)**: Extensor carpi radialis (outer forearm, controls wrist extension)
- **Sensor 2 (GPIO34)**: Finger flexor group (mid-forearm, controls finger movement)

This placement allows the system to detect different muscle activation patterns:
- **FIST**: All three muscles contract strongly
- **POINT**: Only sensor 0 (flexor) activates strongly
- **GRASP**: Two sensors activate together (flexor + finger flexor)
- **HOLD_PEN**: Sensors 0 & 1 moderate activation, sensor 2 relaxed (precision grip)
- **OPEN_HAND**: Light activation across all sensors

**For Single EMG Sensor:**
- Place the sensor on the most active forearm muscle (typically flexor carpi radialis)
- Position it about 2-3 cm from the elbow on the inner forearm
- Clean skin with alcohol before attaching electrodes
- Ensure good contact with the skin for better signal quality
- Experiment with different positions to find the strongest signal
- Note: Single sensor uses intensity-based gestures (light/medium/strong contractions)

**For Four EMG Sensors:**
Place EMG sensors on the forearm muscles:
- **Channel 0**: Flexor carpi radialis
- **Channel 1**: Flexor carpi ulnaris
- **Channel 2**: Extensor carpi radialis
- **Channel 3**: Extensor carpi ulnaris

**General Tips:**
- Clean skin with alcohol before attaching electrodes for better signal quality
- Shave excess hair if necessary for better electrode contact
- Use fresh electrodes for best results
- Allow 5-10 minutes for skin to adapt to electrodes

## Configuration

### Calibrate EMG Thresholds

**For Three EMG Sensors (Recommended):**
1. Upload the firmware to ESP32 (ensure `NUM_EMG_CHANNELS` is set to 3 in `firmware/main.ino`)
2. Open Serial Monitor (9600 baud, select ESP32 port)
3. Relax your arm and note the baseline readings for all three sensors
4. Test different gestures:
   - **FIST**: Contract all forearm muscles strongly
   - **POINT**: Activate only the inner forearm muscle (flexor)
   - **GRASP**: Activate flexor and finger muscles together
   - **HOLD_PEN**: Activate wrist flexor and extensor moderately while keeping finger flexor relaxed (precision grip position)
   - **OPEN_HAND**: Light muscle activation
5. Observe the sensor values and adjust thresholds if needed:
   - If gestures aren't detected, lower the threshold offsets (e.g., change +300 to +200)
   - If false positives occur, increase the threshold offsets
6. Fine-tune by modifying the classification logic in `classifyGesture()` function

**For Single EMG Sensor:**
1. Upload the firmware to ESP32 (ensure `NUM_EMG_CHANNELS` is set to 1 in `firmware/main.ino`)
2. Open Serial Monitor (9600 baud, select ESP32 port)
3. Relax your arm and note the baseline reading
4. Contract your muscle at different intensities:
   - Light contraction: note the value
   - Medium contraction: note the value
   - Strong contraction: note the value
5. Adjust `emgThreshold` in `firmware/main.ino` based on your readings:
   - Set threshold slightly above resting value
   - Gestures are detected by intensity levels above threshold

**For Four EMG Sensors:**
1. Upload the firmware to ESP32
2. Open Serial Monitor (9600 baud, select ESP32 port)
3. Relax your arm and note the baseline readings
4. Adjust `emgThreshold` in `firmware/main.ino` accordingly

**ESP32 ADC Notes:**
- ESP32 ADC reads 0-4095 (12-bit) vs Arduino's 0-1023 (10-bit)
- You may need to adjust threshold values accordingly
- For better accuracy, consider using `analogReadResolution(12)` in setup()

### Train Custom Model
For better accuracy, train with your own EMG data:

```bash
cd ai_model
python train_model.py
```

The trained model will be saved to `ai_model/models/`

## Usage

### Basic Operation
```bash
cd src
python main.py
```

### Interactive Mode
```python
from src.main import BionicHandController

controller = BionicHandController(serial_port='/dev/ttyUSB0')
controller.connect()
controller.load_model()

# Start gesture recognition
# EMG data should come from serial connection
```

## Troubleshooting

### General Hardware Issues

**No Signal from EMG Sensors:**
- Check electrode contact with skin
- Verify wiring connections to GPIO32-35
- Ensure proper grounding
- Increase gain on EMG sensor modules
- Clean skin with alcohol before attaching electrodes

**Servos Not Moving:**
- Check external 5V power supply (ESP32 cannot power servos)
- Verify common ground between ESP32 and servo power
- Test servo angles individually
- Check current draw (may need higher capacity battery)
- Try ESP32Servo library if standard Servo causes jitter

### Troubleshooting ESP32-Specific Issues

**Upload Failed:**
- Hold the BOOT button while connecting USB, then release after upload starts
- Try a different USB cable (some are charge-only)
- Install CP210x or CH340 USB drivers if needed
- Select correct COM port in Arduino IDE

**Servos Jittering:**
- ESP32 PWM may cause servo jitter; try using ESP32Servo library
- Ensure stable power supply (servos draw high current)
- Add 100uF capacitor across servo power lines

**Inconsistent ADC Readings:**
- ESP32 ADC is non-linear; consider calibration
- Use internal attenuation: `analogSetAttenuation(ADC_11db)`
- Average multiple readings for stability

**WiFi/Bluetooth Interference:**
- ADC readings can be affected by WiFi/Bluetooth
- Disable wireless if not needed: `WiFi.disconnect(true)`

### Poor Gesture Recognition

**Three Sensor Setup Issues:**
- Verify sensor placement on correct muscle groups (flexor, extensor, finger flexor)
- Ensure good skin contact and clean the area before attaching electrodes
- Check that all three sensors are providing readings in Serial Monitor
- Adjust threshold offsets in `classifyGesture()` function based on your signal patterns
- Test each gesture individually and observe which sensors activate
- For HOLD_PEN gesture: practice isolating wrist muscles while keeping finger muscles relaxed
- Consider retraining with custom data if using ML model

**Single Sensor Issues:**
- Adjust threshold levels based on your muscle signal strength
- Try different sensor positions on the forearm
- Ensure good skin contact and clean the area
- Calibrate with different contraction intensities
- Consider that single-sensor setup uses intensity-based gestures (light/medium/strong contractions)

**Four Sensor Issues:**
- Retrain model with more samples
- Improve EMG sensor placement
- Adjust feature extraction parameters
- Consider using more EMG channels for better pattern recognition

## Safety Notes

⚠️ **Important Safety Guidelines:**
- Never connect servos directly to Arduino power pins
- Use appropriate current-limiting circuits
- Ensure all grounds are connected
- Test at low speeds first
- Don't use on actual amputees without medical supervision
- This is a prototype/research project, not a medical device

## Next Steps

1. Customize gesture set for your needs
2. Implement wireless control (Bluetooth/WiFi)
3. Add haptic feedback sensors
4. Design and 3D print custom hand structure
5. Optimize for low-power operation

## Support

For issues and questions, please open an issue on GitHub.
