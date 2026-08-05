# Project status

This document is a status snapshot for the current libretouch work. It is
intentionally separate from the build instructions in [docs/build.md](docs/build.md)
and the installation, boot and recovery procedures in the
[user documentation](docs/README.md).

Currently this project only provides the pure board-support layer. That means the
hardware has working drivers, but there is no application that makes it an actual
audio player.

Read the feature table below in that light: ✅ means the driver works and the
hardware can be used from a shell, not that anything uses it on its own. The
buttons produce input events but nothing acts on them; Wi-Fi and Bluetooth work
but come up unconfigured; audio plays what you tell it to play and nothing
else.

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