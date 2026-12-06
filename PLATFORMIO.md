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

## Uploading without the button

`pio run -t upload` uses minichlink and the board's USB bootloader
(`1209:B803`). If the bootloader cannot be reached, the upload prints

    Bootloader 1209:b803 not found. Put the board into its bootloader now:
    unplug it, then plug it back in while holding its bootloader/reset button.
    Waiting up to 60 s (Ctrl+C to cancel)...

and continues as soon as the bootloader appears (the board's upload
settings pass `-W 60` to minichlink). Pressing the button while the board
stays plugged in is not enough: the button resets the chip, but the D-
pull-up is tied to 3V3, so the PC does not notice and the bootloader
starts the sketch again.

| Running sketch | Factory bootloader | Modified bootloader |
|---|---|---|
| `terminal`, `webhid` or `kbdweb` | re-plug with the button held | nothing to do |
| `kbd`, `nousb`, crashed, other | re-plug with the button held | re-plug |

Without the button, minichlink asks the running sketch to reboot into
the bootloader (feature report `fd 12 34 aa bb cc dd`). That needs:

- UIAP's modified bootloader (on uiap.jp: "Bootloader with modified
  behavior", based on V1.41, MD5 `2a028642169a94897eb96066520e1411`),
  written with a WCH-LinkE. The factory bootloader (V1.41) starts the
  sketch again after any software reset. Note: with the modified
  bootloader, the board also stays in the bootloader after being plugged
  into a PC, until something is uploaded or it is told to run.
- USB mode `terminal`, `webhid` or `kbdweb`. In `kbd` there is no
  feature report Windows can send it to, and `nousb` has no USB.
- The minichlink that platform-ch32v installs (tool-minichlink 0.1.261207
  or newer). It also looks for `1209:D004` (the WebHID and keyboard
  modes) and tries every interface. Upstream minichlink only reboots
  `1209:D003` (terminal mode).

Before rebooting, the sketch pulls D+ and D- low for 20 ms: the
UIAPduino's D- pull-up is tied to 3V3, so the host would otherwise not
notice the reset in time.

Updating: merge the new tag of tarosay/arduino_core_ch32 and point
platform-ch32v's `platform.json` at the new commit.
