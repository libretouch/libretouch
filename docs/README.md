# libretouch User Documentation

libretouch is an alternative firmware for Bose SoundTouch hardware. On the
supported device it is a working audio player: Bluetooth, internet radio, music
from media servers and the Aux input, controlled by the keys, the IR remote, a
browser app or Home Assistant. Underneath is a Linux system that is reachable
over the network and over a serial console.

**Do you want to use a speaker with libretouch? Read the [user manual](https://libretouch.net/manual/).** It
starts with the stock firmware and ends with music.

The pages here are the technical documentation. They cover building an image, getting it onto a device, using it, getting
back off it again, and recovering a device that no longer boots.

## Does this work on my device?

**Yes.** Every SoundTouch device is built around the same TI AM3356 SoC on one
of two processor modules, and libretouch supports both. What differs from
product to product is how completely the board around that module is described.

| Device | Support |
|---|---|
| **SoundTouch 20 Series III** (`spotty_sm2`) | **Full.** It plays music; audio, Wi-Fi, Bluetooth, display, keypad, IR, USB and NAND all work, and it can be installed to internal flash. |
| **Every other SoundTouch device** | **Limited.** Boots to a shell on the generic module device tree, which describes the SoC, memory, NAND, USB and the serial console. The front panel and audio routing need a board description of their own. |

This table will grow. The SoundTouch adapter (`lisa_scm`) is the board currently
being worked on, and "limited" is where every product starts — [Add support for
a new device](new-device.md) is the path from one row to the other.

**[Hardware overview](hardware.md#models-and-support-status) lists every known
model with its board and status.** Look up the board rather than the product
name: one board is often sold under several names, and `lisa_scm` alone answers
to seven of them depending on which host system it is cabled to. If you are not
sure what you have, [Identify the board](new-device.md#step-1-identify-the-board)
shows how to read the name off the device itself.

Not every device has a USB-A socket. All of them have the micro-USB service
port, so [USB RNDIS network boot](usb-rndis-boot.md) works everywhere; booting
from a USB drive needs a socket to plug the drive into. [USB
ports](hardware.md#usb-ports-not-every-device-has-a-usb-a-socket) says which
models have one.

[Compared with the stock firmware](comparison.md) shows what you gain and what you
lose.

## Security of the shipped images

**The images are development images. They run an SSH server, and root can log in
over the network without a password.** Anyone who can reach the device can take
full control of it. This is deliberate — the system is still being brought up,
and a device whose userspace fails to start has to stay reachable — but it means
a libretouch device does not belong on an untrusted network, and must never be
exposed to the internet.

On a shared network, use a [serial console](serial-console.md) instead, or set a
root password with `passwd` after first boot. The same caveat applies to the
recovery paths: [USB RNDIS network boot](usb-rndis-boot.md) puts an
unauthenticated shell on the link between your computer and the device.

## Before you start

**Stock firmware 15.00.20 or newer has to be installed**, on any device and for
every procedure here. libretouch keeps the stock bootloader and boots through
it, and only that version onwards can boot with a device tree.
[Prerequisites](prerequisites.md) explains how to check, what to do about an
older device, and why `lisa_scm` prefers a specific version.

## Getting libretouch onto a device

Start by [building an image](build.md). From there the route depends on the
socket the device has:

- with a USB-A socket — [create a USB installation](install-usb.md) and boot it,
- without one — [USB RNDIS network boot](usb-rndis-boot.md) over the micro-USB
  service port.

Neither touches the internal flash. [Development setups](development-setups.md)
covers running libretouch this way day to day, and [installing to internal
flash](install-flash.md) is the permanent step once a device is proven.

## Installation and recovery

- [Build an image](build.md)
- [Prerequisites](prerequisites.md) — the stock firmware version libretouch needs
- [Create a USB installation](install-usb.md) — write an image to a USB drive
- [Development setups](development-setups.md) — booting from that drive, and
  the other ways to run libretouch without installing it
- [USB RNDIS network boot](usb-rndis-boot.md)
- [Hardware overview](hardware.md)
- [Serial console](serial-console.md)
- [Service access on stock firmware](service-access.md)
- [Install to internal flash](install-flash.md)
- [Restore stock firmware](restore-stock-firmware.md)
- [U-Boot update mechanism (`sweup`)](uboot-update.md)
- [The libretouch bootloader](bootloader.md) — what our own U-Boot is, and
  installing it in place of the stock one
- [Unbrick a device](unbrick.md)

## Using the device

- [Bluetooth LE Audio](bluetooth-le-audio.md) — experimental, compared with
  normal Bluetooth
- [Driver guide](drivers/README.md)
- [Flash degradation](flash-degradation.md)

## Extending libretouch

- [Add support for a new device](new-device.md)
