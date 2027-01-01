# Using the Speaker

This page describes the SoundTouch 20 Series III (`spotty_sm2`), the device on
which everything works. [Project status](https://github.com/libretouch/libretouch/blob/main/STATUS.md)
lists the state of each feature.

After it has booted, the speaker is in standby. The power key, a preset key, or
something that starts to play wakes it. After some time without playback it goes
back to standby.

## The browser app

The speaker is set up and controlled from a web page that it serves itself.

1. Connect the speaker to your network, either with an Ethernet cable or as
   described under [Wi-Fi](#wi-fi).
2. Open `https://<address>/` in a browser. Your router shows the address. Once
   the speaker has a name, it is also found under that: one called "Kitchen" is
   at `https://kitchen.local/`.
3. The browser warns about the certificate, because the speaker has made it
   itself. Accept it for this address.
4. Choose *Connect*. Compare the code with the one on the speaker's display, and
   press the Aux/Bluetooth key to allow the browser. The power key refuses it.

Under *Settings* you find the name of the speaker, bass, the time until standby,
night mode, Wi-Fi, Bluetooth devices, and the browsers and apps that have access.

## Wi-Fi

Press Aux and volume down together. The display shows a QR code for one of two
ways, and Aux switches between them:

- **Wi-Fi Easy Connect:** scan the code with a phone that is on the network. The
  phone passes its access on.
- **Setup network:** the speaker opens a network of its own. Scan the code to
  join it, then choose your network in the browser app.

The power key ends the setup. A speaker that is connected with a cable can join
a Wi-Fi network from the browser app.

## Music

| Source | How to play something |
|---|---|
| Bluetooth | Hold the Aux/Bluetooth key until the LED blinks, then connect from the phone and compare the code. The last few devices are listed under *Sources*, from where the speaker connects to them |
| Internet radio | Search or browse the directory under *Sources*, or add the address of a station |
| Media servers (DLNA) | Servers on your network appear under *Sources* as folders to browse |
| Apps that play to DLNA renderers | Choose the speaker in the app |
| Aux in | Choose it with the Aux key or under *Sources* |

To keep something as one of the six presets, tap the star under what is playing,
or next to an item in a list. The *Presets* page plays them, and swaps or clears
them after *Edit*.

When the speaker goes to standby, it disconnects phones that are connected over
Bluetooth, because otherwise any sound of the phone, such as a notification,
would wake it. They stay paired. If you want to wake the speaker by pressing
play on the phone, turn on *Stay connected in standby* for that phone under
*Settings*.

[Bluetooth LE Audio](bluetooth-le-audio.md) works with a USB stick. It is
experimental and not recommended.

## Home Assistant

The [libretouch integration](https://github.com/libretouch/libretouch-homeassistant)
finds the speakers on your network and controls them, without a cloud or an MQTT
broker.
