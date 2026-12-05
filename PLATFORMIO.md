# PlatformIO

This repository is tarosay's UIAPduino HID core
([tarosay/arduino_core_ch32](https://github.com/tarosay/arduino_core_ch32))
plus `package.json` and `tools/platformio-build.py`, so that
[platform-ch32v](https://github.com/Community-PIO-CH32V/platform-ch32v) can
install it as `framework-arduino-uiap-hid`.

```ini
[env:uiapduino]
platform = https://github.com/Community-PIO-CH32V/platform-ch32v.git
board = UIAPduino_Pro_Micro_CH32V003_v1dot4
framework = arduino
board_build.core = uiap_hid
; Tools menus of the Arduino IDE (defaults first):
board_build.uiap.usb = webhid      ; webhid | kbd | kbdweb | terminal | nousb
board_build.uiap.serial = none     ; none (UIAPSerial) | uart1 (HardwareSerial)
board_build.uiap.pwm = default     ; default (TIM2 pin 2) | remap3 (pins 9/15/16)
board_build.uiap.rtlib = none      ; none (ch32fun) | nano (newlib nano)
; board_build.f_cpu = 24000000L    ; 48 MHz (default) or 24 MHz
```

The CH32V003 only. Sketches saved with a UTF-8 byte order mark need it
removed for PlatformIO's `.ino` conversion.

Updating: merge the new tag of tarosay/arduino_core_ch32 and point
platform-ch32v's `platform.json` at the new commit.
