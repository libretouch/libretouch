# Compared with the Stock Firmware

Bose ended the cloud service for SoundTouch speakers on 6 May 2026. This page
shows what a SoundTouch 20 Series III can do since then with the firmware it came
with, and what it can do with libretouch. If you use AirPlay, Spotify Connect or
several speakers together, stay with the stock firmware for now.

| | Stock firmware | libretouch |
|---|---|---|
| Bluetooth and Aux | Yes | Yes |
| Presets | No | Yes |
| Internet radio | No, only from an app on the phone | Yes |
| Music from a media server (DLNA) | Unclear[^media] | Yes |
| AirPlay | Yes | No |
| Spotify Connect | Yes | No |
| Same music on several speakers | Yes, in a group | No |
| Stereo pair of two speakers (SoundTouch 10 only) | No | No |
| App | Bose's app, for setup and playback | Any browser, or Home Assistant |
| Updates | No | Yes, by building a new image |

[^media]: It [was supported](https://support.bose.com/article/soundtouch-20-iii-adding-a-music-library-stored-on-a-computer-or-nas-drive),
    for servers added to the SoundTouch account in Bose's app. Bose does not say
    whether that still works. According to users, playing does, but one of them
    could not add a new server without the cloud.

libretouch is experimental, and its images are development images: read the
[security note](README.md#security-of-the-shipped-images) first. You can
[go back to the stock firmware](restore-stock-firmware.md).

As of December 2026. For the stock firmware, this follows
[what Bose says about the end of the service](https://www.bose.com/soundtouch-end-of-life),
and for media servers
[reports from users](https://github.com/thlucas1/homeassistantcomponent_soundtouchplus/discussions/37).
Is something wrong or out of date? Please
[open an issue](https://github.com/libretouch/libretouch/issues).
