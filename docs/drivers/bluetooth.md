# Bluetooth Driver

Bluetooth is plain BlueZ, with nothing libretouch-specific about it. The
controller is the WL1835's, and it does both Classic and Low Energy.

The service runs from the start, and playing from a phone needs no commands: see
[User manual](https://libretouch.net/manual/music/#bluetooth). It is only discoverable while the pairing
window is open.

To look for devices, use `bluetoothctl` as usual. Set the scan transport to `bredr` for
Classic or `le` for Low Energy:

```text
bluetoothctl
power on
menu scan
transport bredr
back
scan on
```

Stop with `scan off` when finished.
