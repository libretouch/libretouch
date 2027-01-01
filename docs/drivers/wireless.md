# Wireless Networking Driver (SM2)

Networks are joined at the speaker or in the browser app, as described in
[User manual](https://libretouch.net/manual/network/). This page is about what is underneath:
`libretouch-wifi.service` runs `wpa_supplicant` for `wlan0`, libretouch-ctrl
tells it what to join, and `systemd-networkd` gets the address.

The saved networks are in `/var/lib/libretouch-wifi/`. They do not survive on a
USB or RNDIS setup when the root filesystem is written anew from an image.

## Country

The country controls which channels and transmit powers the device may use. Set
it in the browser app. To see what applies:

```sh
iw reg get
```

## Looking at the connection

```sh
systemctl status libretouch-wifi
networkctl status wlan0
iw dev wlan0 link
```
