# Project status

This document is a status snapshot for the current libretouch work. It is
intentionally separate from the build instructions in [docs/build.md](docs/build.md)
and the installation, boot and recovery procedures in the
[user documentation](docs/README.md).

The image is a working audio player on the supported device: Bluetooth, internet
radio and Aux in play through the speaker processing, and the buttons, the IR
remote and the display control it. It is still a development image; see the
[security note](docs/README.md#security-of-the-shipped-images).

The hardware table below means drivers: ✅ says that the hardware works, not that
every feature built on it is finished. That is what the feature table is for.

## Supported devices

There are two generations of devices. The first generation builds on a common
hardware module called Shelby Common Module (scm). The second generation updates
that to Shelby Common Module 2 (sm2). The common modules contain the SoC, RAM,
Flash, and — on sm2 — the Wi-Fi/Bluetooth radio; on scm the network is a separate
streaming co-processor. Probably the basic audio hardware (DSP, ADC, DAC) is also
part of the module, but this has yet to be confirmed.

Since the hardware is quite similar, adding support should be easy for most
devices.

| Board | Status |
| --- | --- |
| `spotty_sm2` (SoundTouch 20 Series III) | ✅ supported |
| `mojo_sm2` (SoundTouch 30 Series III) | 🚧 in progress — same board as `spotty_sm2`, untested |
| `rhino_sm2` (SoundTouch 10) | 🚧 in progress — untested |
| `lisa_scm` (the SoundTouch adapter, under any of its seven product names) | 🚧 in progress |
| everything else | ❌ no board description yet |

**The full model list, with each product's board and support status, is in
[docs/hardware.md](docs/hardware.md).** It is kept there rather than here because
it is what a device owner needs first, and because product names do not map one
to one onto boards — `lisa_scm` alone answers to seven of them, depending on
which host system it is cabled to.

## Feature status: `spotty_sm2`

Playback is the task of [Batahola](https://github.com/libretouch/batahola),
everything else of
[libretouch-ctrl](https://github.com/libretouch/libretouch-ctrl).

| Feature | Status |
| --- | --- |
| Bluetooth playback, pairing at the device | ✅ |
| Covers from phones over Bluetooth | ✅ |
| [Bluetooth LE Audio](docs/bluetooth-le-audio.md) | 🚧 Experimental and not recommended, needs a USB Bluetooth stick |
| Internet radio, with what is playing | ✅ |
| DLNA: music from media servers, and as a renderer | ✅ |
| Aux in | ✅ Not thoroughly tested |
| Buttons and IR remote | ✅ |
| Display: track, volume, pairing codes | ✅ |
| Standby | ✅ |
| Browser app and REST API | ✅ |
| Night mode: dimmed display, lower volume | ✅ |
| Presets | ✅ Assigned and arranged in the browser app |
| Wi-Fi setup at the device or in the browser app | ✅ Tested with one Android phone; *Android sharing* is not tested |
| Home Assistant | ✅ [Integration](https://github.com/libretouch/libretouch-homeassistant) |
| Firmware updates from the device | ❌ Planned |

## Hardware / Board Support Status: `spotty_sm2`

| Feature | Status |
| --- | --- |
| Audio playback | ✅ Needs cleanup |
| Audio capture (Aux in) | ✅ Not thoroughly tested |
| Wi-Fi | ✅ |
| Bluetooth | ✅ |
| Ethernet | ✅ |
| NAND flash | ✅ |
| USB | ✅ Mode switching could be improved |
| Serial port | ✅ |
| Buttons | ✅ |
| Wi-Fi LEDs | ✅ |
| OLED display | ✅ |
| IR remote | ✅ |
| Booting via USB | ✅ |
| Unbricking | ✅ |
| Flashing to NAND | ✅ |


## Hardware overview: SM2

- TI Sitara AM3356, single-core Cortex-A8, 600 MHz
- 128 MiB DDR3 RAM, 266 MHz
- 256 MiB NAND flash
- TI WiLink WL1835 single-band Wi-Fi (2.4 GHz) and Bluetooth
- TI TLV320AIC3256 audio DSP
- PCM1804 ADC
- AK4384 DAC