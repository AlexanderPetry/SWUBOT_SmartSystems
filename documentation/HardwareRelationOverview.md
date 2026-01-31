# SwuBot Hardware Relation Overview

This document provides an overview of all hardware components used in the **SwuBot Project** and illustrates how they are interconnected.  
The central controller is the **Raspberry Pi 5**, which manages all sensors, actuators, and interface components directly.

---

## Overview

The following flowchart shows the hardware connections and communication interfaces between the Raspberry Pi 5 and the peripheral modules:

```mermaid
flowchart TD
    RP5[Raspberry Pi 5]

    CAM[Raspberry Pi Camera Module V2.1]
    BT[Animaticks Robby Rabbit Bluetooth Speaker 16GF1]
    LCD[LCD Display 16x2 GPIO/I2C]
    CO2[CO₂ Sensor GPIO/I2C]
    TEMP[Temp/Humidity Sensor GPIO]
    BTN[Buttons GPIO]
    NOISE[Noise Sensor GPIO]
    SERVO[SG90 Micro Servo Motor]
    PSERVO[Servo Motor Power Supply 5V]

    %% Connections
    CAM -- "CSI (Camera)" --> RP5
    RP5 -- "Bluetooth" --> BT
    RP5 -- "GPIO/I2C" --> LCD
    CO2 -- "GPIO/I2C" --> RP5
    TEMP -- "GPIO" --> RP5
    BTN -- "GPIO" --> RP5
    NOISE -- "GPIO" --> RP5
    RP5 -- "PWM" --> SERVO
    PSERVO -- "5V Power" --> SERVO
    