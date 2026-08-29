// Sic Bo Mini — ESP32-C3 firmware
// Role: I/O controller only. No game logic, no prize decisions.
//
// Protocol (RS232 via MAX3232, 115200 8N1):
//   PC  → ESP32: SHAKE\n | STATUS\n | LED:<pattern>\n | PING\n
//   ESP32 → PC:  ACK\n | BUSY\n | DONE\n | LID_OPEN\n | FAULT:<code>\n | PONG\n
//
// Safety: auto-cut solenoids if PING not received within 3 seconds.

// Implementation: milestone 11

#include <Arduino.h>

void setup() {
    Serial.begin(115200);
}

void loop() {
    // TODO: implement heartbeat watchdog, solenoid control, lid sensor, WS2812
}
