# Hardware Folder Overview

This folder contains all hardware-related resources for the **SwuBot Project**.  
It serves as a central workspace for everything involving the robot’s physical design, wiring, and component integration.

---

> [!Tip]
>
> Current folder structure:  
> ```
> hardware/
> ├── Case/           # 3D models, housing design, mechanical details
> └── Components/     # Sensors, wiring, servo, display, and power connections
> ```
>
> Future subfolders can include:
> - `pcb/` → PCB design files (KiCad, Eagle, etc.)  
> - `schematics/` → Circuit and wiring diagrams  
> - `bom/` → Bills of Materials (BoM)  
> - `3d/` → Additional CAD / STL files for mechanical parts  
>
> Mention used tools (e.g., KiCad, Fritzing, Fusion 360) in a README inside each subfolder.

---

## Hardware Overview

Below is a summary of all hardware components used in the **SwuBot Project**.

| Component | Function | Manufacturer | More Info |
|-----------|---------|--------------|-----------|
| Raspberry Pi 5 | Main controller (processing, I/O, communication) | Raspberry Pi Foundation | [raspberrypi.com](https://www.raspberrypi.com/products/raspberry-pi-5/) |
| Raspberry Pi Camera V2.1 | Image capture for vision | Raspberry Pi Foundation | [raspberrypi.com](https://www.raspberrypi.com/products/camera-module-v2/) |
| Animaticks Robby Rabbit Speaker | Bluetooth audio & mic | Animaticks | [animaticks.com](https://animaticks.com) |
| LCD Display 16x2 | Text/status display | Generic | [learn.adafruit.com](https://learn.adafruit.com) |
| CO₂ Sensor (SCD41) | Air quality monitoring | Sensirion | [sensirion.com](https://sensirion.com) |
| Temp/Humidity Sensor (DHT22) | Environment monitoring | Aosong Electronics | [learn.adafruit.com](https://learn.adafruit.com/dht) |
| Noise Sensor | Ambient sound detection | Keyestudio | [keyestudio.com](https://keyestudio.com) |
| Push Buttons | User input | Generic | -- |
| SG90 Micro Servo | Small actuator | TowerPro | [towerpro.com.tw](https://www.towerpro.com.tw/product/sg90-9g-micro-servo) |
| Servo Power Supply (5V) | Dedicated servo power | Generic | -- |

---

## Connection Overview

> The complete system wiring is shown in the  
> **[Hardware Relation Overview](../../documentation/HardwareRelationOverview.md)**.  
> It visualizes all GPIO, I²C, Bluetooth, CSI, and power connections between the Raspberry Pi 5 and the peripherals.

- Camera connected via **CSI interface**  
- Bluetooth Speaker connected via **Bluetooth**  
- LCD and CO₂ Sensor connected via **GPIO/I²C**  
- DHT22, Buttons, and Noise Sensor connected via **GPIO**  
- SG90 Servo controlled via **PWM (GPIO)**  
- Servo powered by a **dedicated 5V power supply**

---

## Electrical and System Specifications

- Power Supply: 5V / 3A via USB-C  
- Servo Power: separate 5V / up to 1A  
- Logic Level: 3.3V GPIO  
- Communication Interfaces: I²C, PWM, Bluetooth, CSI  
- CO₂ Sensor Range: 0–5000 ppm  
- Temperature Range: -40°C to +80°C  

---
