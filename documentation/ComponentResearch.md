# Required Hardware – **SwuBot**

This document lists and explains all the required hardware components for the **SwuBot** project.  
Each component includes a short description of its function, a link to the feature(s) that depend on it, and references to official datasheets or specifications.

For an overview of all features, see [Project Features](./ProjectFeatures.md).

---

## Microcomputer
### Components:
- **Jetson Nano Developer kit**  
- **Raspberry Pi 5**

### Description:
The **microcomputer** is the core of the SwuBot — it functions as the brain of the system.  
It processes data from sensors, runs AI algorithms, handles camera input, and controls connected components like servos and displays.

- The **Jetson Nano Developer kit** is a powerful AI computer capable of running neural networks for **image recognition**, **posture detection**, and **speech processing**.  
- The **Raspberry Pi 5** manages **basic control tasks**, such as reading sensor data, communicating with the web interface, and controlling actuators.

[Jetson Nano Datasheet (PDF)](https://cdn.sparkfun.com/assets/0/7/f/9/d/jetson-nano-devkit-datasheet-updates-us-v3.pdf)  
[Official Raspberry Pi Documentation](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-product-brief.pdf)

---

## Camera
### Components:
- **Raspberry Pi Camera Module 3 (Wide)**  
- **Raspberry Pi Camera Module V2.1**

### Description:
The **camera** enables the SwuBot to “see” its environment.  
It captures real-time images that are processed using AI to analyze your **posture** or detect movement.  
The wide-angle lens of the Camera Module 3 helps capture more of the user’s workspace, while the V2.1 offers high resolution for detailed image recognition.

[Camera Module 3 Datasheet (PDF)](https://datasheets.raspberrypi.com/camera/camera-module-3-product-brief.pdf)  
[Camera Module V2 Datasheet (PDF)](https://cdn.sparkfun.com/datasheets/Dev/RaspberryPi/RPiCamMod2.pdf)

---

## Audio & Microphone
### Components:
- **Animaticks Bluetooth Speaker Robby Rabbit (16GF1)**  
- **Integrated Bluetooth Microphone**

### Description:
The **audio hardware** allows the SwuBot to **hear and speak** through a modern Bluetooth interface.  
The **Animaticks Robby Rabbit Bluetooth Speaker** provides clear and playful **audio output**, making it ideal for interactive robot responses, alerts, and spoken messages.  
It includes an **integrated microphone** for basic **voice input** and **sound detection**.  

[Animaticks Robby Rabbit – Product Page](https://www.gotron.be/animaticks-bluetooth-speaker-robby-rabbit-16gf1.html)

---

## Environmental Sensors
### Components:
- **CO₂ Sensor (Sensirion SCD41)**  
- **Humidity Sensor (DHT22 / AM2302)**  
- **Temperature Sensor (DS18B20)**  
- **Noise Sensor (Analog Sound Sensor Module)**

### Description:
These sensors help the SwuBot monitor the **environmental conditions** of the user’s workspace.

- The **CO₂ sensor** measures the concentration of carbon dioxide in the air to estimate **air quality**.  
  When CO₂ levels are too high, the SwuBot alerts you to ventilate the room.  
- The **humidity** and **temperature sensors** measure climate conditions, allowing the robot to display current comfort levels and detect when the air is too dry or hot.  
- The **noise sensor** detects **ambient noise levels** using an analog microphone to warn when your environment becomes too loud to focus.

[SCD41 Datasheet (PDF)](https://download.mikroe.com/documents/datasheets/SCD41%20Datasheet.pdf)  
[DHT22 Datasheet (PDF)](https://cdn-shop.adafruit.com/datasheets/DHT22.pdf) 
[AHT10 Datasheet (PDF)](https://images.theengineeringprojects.com/image/webp/2025/01/aht10-high-precision-digital-temperature-and-humidity-measurement-module-7.jpg.webp?ssl=1)
[DS18B20 Datasheet (PDF)](https://www.analog.com/media/en/technical-documentation/data-sheets/ds18b20.pdf)  
[Analog Sound Sensor Datasheet](https://wiki.dfrobot.com/Analog_Sound_Sensor_SKU__DFR0034)

---

## Servo (Optional)
### Component:
- **SG90 Micro Servo**

### Description:
A **servo motor** is a small actuator that can precisely rotate to a specific angle.  
In the SwuBot, it can be used to **move the robot’s head or camera**, making the robot appear more interactive and expressive.

[SG90 Micro Servo Datasheet (PDF)](http://www.ee.ic.ac.uk/pcheung/teaching/DE1_EE/stores/sg90_datasheet.pdf)

---

## Extra I/O Components
### Components:
- **Buttons (Tactile Push Buttons)**  
- **LCD / Display (16×2 Character LCD)**

### Description:
These components allow **user interaction** and **visual feedback**.

- The **buttons** provide physical input to control functions like starting or pausing the pomodoro timer, or adjusting settings.  
- The **LCD display** shows real-time information such as the pomodoro timer, air quality, temperature, and motivational messages.
- The **RPi Display** a resistive touchscreen communicating with the Raspberry Pi via SPI.

[Push Button Datasheet (PDF)](https://www.mouser.com/datasheet/2/140/TL1100-3305406.pdf?srsltid=AfmBOorLY1YNGIh4FYvA_dtt-LDPoGf8PA4lKaYmO-56zeKCFYA-9zBP)  
[16×2 LCD Datasheet (PDF)](https://www.sparkfun.com/datasheets/LCD/HD44780.pdf)
[XPT2046 Touch Controller](https://grobotronics.com/images/datasheets/xpt2046-datasheet.pdf?srsltid=AfmBOopJ9Sn_6RwZ3EssQK5db8mFiJ9wuyN2NwI8BJqWo6-FXD1AcTcy)

---

## Google AIY Voice Kit
### Description:
The **Google AIY Voice Kit** integrates several key components for voice interaction into one package.  
It provides an easy way to add **speech recognition**, **audio output**, and **user control** to the SwuBot.  
The kit includes a microphone, speaker, push button, and a small Raspberry Pi computer (Zero WH).

### Included Components:
- Voice Bonnet  
- Raspberry Pi Zero WH  
- Speaker (integrated)  
- Microphone (integrated)  
- Push Button (integrated)  
- microSD Card, Button Nut & Harness, Standoffs, Micro USB Cable, and Enclosure Parts

[AIY Voice Kit Documentation](https://aiyprojects.withgoogle.com/voice/)  
[Latest System Image (GitHub Releases)](https://github.com/google/aiyprojects-raspbian/releases)

---

## Summary Table

| Component | Function | Related Feature(s) |
|------------|-----------|--------------------|
| Jetson Nano | Runs AI models and vision tasks | AI Processing |
| Raspberry Pi | Controls I/O, manages system logic | Basic Control |
| Camera Modules | Capture posture images | Image Recognition |
| Speaker & Microphone | Enable voice interaction and feedback | Speech Recognition, Audio Feedback |
| CO₂, Temp, Humidity, Noise Sensors | Monitor environment conditions | Air Quality, Climate Monitoring, Noise Detection |
| Servo Motor | Moves head or camera | Servo Control |
| Buttons | User input for actions | User Input |
| LCD Display | Shows data and alerts | Display |
| AIY Voice Kit | Integrates audio and speech control | Speech Recognition, Audio Feedback |

---
