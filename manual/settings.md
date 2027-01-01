# Settings

All of these are in the browser app, under *Settings*.

| Setting | What it does |
|---|---|
| Bass | Reduces the bass |
| Bluetooth | Pairs a new device. *Stay connected in standby* lets a phone wake the speaker by pressing play, but any other sound of the phone wakes it, too. Other phones are disconnected in standby, and stay paired |
| Night mode | Dims the display and makes the speaker quieter between two times of the day. The number of the volume stays the same |
| Wi-Fi | Changes the network. Also works while the speaker is connected with a cable |
| Speaker | The name, and how long the speaker waits without playback until it goes to standby: 15 minutes unless you change it |
| Connected browsers and apps | Shows who can control the speaker, and removes them |

## Home Assistant

The [libretouch integration](https://github.com/libretouch/libretouch-homeassistant)
finds the speakers on your network and controls them, without a cloud or an MQTT
broker.
