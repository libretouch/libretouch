# OLED Display Driver

The OLED is exposed through the standard DRM/KMS interface as
`/dev/dri/card0`. It has a fixed 128 by 96 pixel mode; applications should use
DRM rather than a framebuffer device.

`libretouch-displayd` holds it. Stop it before testing:

```sh
systemctl stop libretouch-displayd
```

Use `modetest` to perform a basic modeset test:

```sh
modetest -M ssd130x -s 32:128x96
```

The `libretouch-gif-player` application plays an animated GIF through the same
DRM/KMS interface:

```sh
libretouch-gif-player animation.gif
```

Pass a DRM device explicitly when it is not `/dev/dri/card0`:

```sh
libretouch-gif-player animation.gif /dev/dri/card0
```
