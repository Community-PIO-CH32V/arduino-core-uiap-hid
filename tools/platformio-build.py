# PlatformIO build script for the UIAPduino HID core (CH32V003 with
# rv003usb software USB and ch32fun runtime). It follows platform.txt and the
# HID ProMicro CH32V003 entry of boards.txt; the Arduino IDE menus are
# platformio.ini options:
#
#   board_build.uiap.usb    = webhid (default) | kbd | kbdweb | terminal | nousb
#   board_build.uiap.serial = none (default, UIAPSerial) | uart1 (HardwareSerial)
#   board_build.uiap.pwm    = default (TIM2 on pin 2) | remap3 (pins 9/15/16)
#   board_build.uiap.rtlib  = none (default, ch32fun) | nano (newlib nano)
#   board_build.f_cpu       = 48000000L (default) | 24000000L
#
# Optimization is -Os with LTO, like the IDE's default.

import sys
from os.path import isdir, join

from SCons.Script import DefaultEnvironment

env = DefaultEnvironment()
platform = env.PioPlatform()
board = env.BoardConfig()

if not str(board.get("build.mcu", "")).lower().startswith("ch32v003"):
    sys.stderr.write("Error: the UIAPduino HID core (board_build.core = uiap_hid) "
                     "only supports the CH32V003, not %s\n" % board.get("build.mcu", ""))
    env.Exit(1)

FRAMEWORK_DIR = platform.get_package_dir("framework-arduino-uiap-hid")
assert isdir(FRAMEWORK_DIR)
CORE_DIR = join(FRAMEWORK_DIR, "cores", "arduino")
SYSTEM_DIR = join(FRAMEWORK_DIR, "system", "CH32V00x")
VARIANT_DIR = join(FRAMEWORK_DIR, "variants", "CH32V00x", "CH32V003F4")


def menu(option, choices, default):
    value = board.get("build.uiap.%s" % option, default)
    if value not in choices:
        sys.stderr.write("Error: board_build.uiap.%s = %s is not one of %s\n"
                         % (option, value, ", ".join(choices)))
        env.Exit(1)
    return choices[value]


usb_defines = menu("usb", {
    "webhid": ["UIAP_WEBHID_ONLY"],
    "kbd": ["UIAP_COMPOSITE_HID"],
    "kbdweb": ["UIAP_COMPOSITE_HID", "UIAP_WEBHID"],
    "terminal": ["UIAP_USB_TERMINAL"],
    "nousb": ["UIAP_NO_USB"],
}, "webhid")
serial_defines = menu("serial", {
    "none": [],
    "uart1": [("SERIAL_UART_INSTANCE", 1)],
}, "none")
pwm_defines = menu("pwm", {
    "default": [],
    "remap3": ["PWMMIN_TIM2_REMAP3"],
}, "default")
rtlib_ldflags = menu("rtlib", {
    "none": [],
    "nano": ["--specs=nano.specs", "--specs=nosys.specs"],
}, "none")

f_cpu = int(str(board.get("build.f_cpu", "48000000L")).rstrip("L"))
if f_cpu not in (48000000, 24000000):
    sys.stderr.write("Error: the UIAPduino HID core runs at 48 or 24 MHz, not %d Hz\n" % f_cpu)
    env.Exit(1)
clock_define = "SYSCLK_FREQ_%dMHz_HSI" % (f_cpu // 1000000)

machine_flags = [
    "-march=%s" % board.get("build.march"),
    "-mabi=%s" % board.get("build.mabi"),
    "-msmall-data-limit=8",
]
common_flags = machine_flags + [
    "-fmessage-length=0",
    "-fsigned-char",
    "-ffunction-sections",
    "-fdata-sections",
    "-fno-common",
    "-Os",
    "-flto",
    "-Wunused",
    "-Wuninitialized",
]

env.Append(
    ASFLAGS=machine_flags,
    ASPPFLAGS=["-x", "assembler-with-cpp"],
    CCFLAGS=common_flags,
    CFLAGS=["-std=gnu99"],
    CXXFLAGS=[
        "-std=gnu++14",
        "-fno-threadsafe-statics",
        "-fno-rtti",
        "-fno-exceptions",
        "-fno-use-cxa-atexit",
        "-fpermissive",
    ],
    CPPDEFINES=[
        ("ARDUINO", 10808),
        "ARDUINO_ARCH_CH32",
        "CH32V00x",
        "CH32V003F4",
        "CH32V003",
        "CPLUSPLUS",
        ("VARIANT_H", env.StringifyMacro("variant_CH32V003F4.h")),
        (clock_define, f_cpu),
        ("F_CPU", f_cpu),
        "NDEBUG",
    ] + usb_defines + serial_defines + pwm_defines,
    CPPPATH=[
        CORE_DIR,
        join(CORE_DIR, "avr"),
        join(CORE_DIR, "ch32"),
        join(CORE_DIR, "ch32", "lib"),
        join(SYSTEM_DIR, "USER"),
        join(SYSTEM_DIR, "SRC", "Core"),
        join(SYSTEM_DIR, "SRC", "Debug"),
        join(SYSTEM_DIR, "SRC", "Startup"),
        join(SYSTEM_DIR, "SRC", "Peripheral", "inc"),
        join(SYSTEM_DIR, "SRC", "Peripheral", "src"),
        VARIANT_DIR,
    ],
    LINKFLAGS=common_flags + [
        "-nostdlib",
        "-Wl,--gc-sections",
        "-Wl,--no-warn-rwx-segments",
        "-Wl,--defsym=__FLASH_SIZE=%d" % board.get("upload.maximum_size"),
        "-Wl,--defsym=__RAM_SIZE=%d" % board.get("upload.maximum_ram_size"),
        '-Wl,-Map="%s"' % join("${BUILD_DIR}", "${PROGNAME}.map"),
    ] + rtlib_ldflags,
    LIBS=["gcc"],
    LIBSOURCE_DIRS=[join(FRAMEWORK_DIR, "libraries")],
)

# The ch32fun linker script of the core, not the platform's
env.Replace(LDSCRIPT_PATH=join(SYSTEM_DIR, "SRC", "Ld", "generated_ch32fun.ld"))

# The IDE links the core with --whole-archive (the startup code and interrupt
# handlers are otherwise dropped); building it as sources does the same.
env.BuildSources(join("$BUILD_DIR", "FrameworkArduinoVariant"), VARIANT_DIR)
env.BuildSources(join("$BUILD_DIR", "FrameworkArduino"), CORE_DIR)
