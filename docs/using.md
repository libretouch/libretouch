# User Manual

From a speaker with the stock firmware to one that plays music with libretouch,
and everything it can do then. This manual is for the **SoundTouch 20 Series III**,
the only model that is fully supported.
[Other models](hardware.md#models-and-support-status) are not ready yet.

## Before you start

- **See what changes.** AirPlay, Spotify Connect and playing on several speakers
  do not work with libretouch.
  [Compare it with the stock firmware](comparison.md).
- **Use it only on a network you trust.** libretouch is experimental. Anyone on
  the same network can log in to the speaker without a password until you
  [set one](README.md#security-of-the-shipped-images).
- **You can go back.** The stock firmware can be
  [restored from a USB drive](restore-stock-firmware.md), with the keys of the
  speaker.

## 1. Install libretouch

You need a computer with Python 3.10 or newer on the same network as the speaker.
The speaker does not have to be opened.

1. **Get the firmware file.** There is no download yet. For now you
   [build it yourself](build.md) on a Linux computer, for the machine
   `libretouch-nand`. The result is a file that ends in `.stu`.
2. **Connect the speaker to your network.** If it is not on your Wi-Fi any more,
   use an Ethernet cable.
3. **Check the version of the stock firmware.** Hold preset 5 and volume down, and
   look for the version with the volume keys. It has to be 15.00.20 or newer.
   Otherwise [update the stock firmware](restore-stock-firmware.md) first.
4. **Find the address of the speaker.** Your router lists it, for example as
   `192.168.1.42`.
5. **Start the installation.** In the folder `tools` of libretouch, run

    ```sh
    python3 upload_stu.py 192.168.1.42 libretouch-image.stu
    ```

    with the address of your speaker and the name of your file. The program shows
    which models the file is for. Answer `y` only if yours is among them.
6. **Wait, and leave the speaker plugged in.** It installs libretouch and restarts.
   Do not unplug or restart it for three more minutes after that: only then does it
   keep the new system.

The speaker is then in standby, with the display off. Press the power key to wake
it.

[Install to internal flash](install-flash.md) has the details, and help if the
installation does not start.

## 2. Connect it to your network { #wi-fi }

With an Ethernet cable there is nothing to do; go on with
[the browser app](#3-open-the-browser-app). For Wi-Fi, the speaker needs your
password once, because it does not take it over from the stock firmware. There are
three ways:

| Way | Use it if |
|---|---|
| [Any phone](#any-phone) | you have a phone with a camera. This is the usual way |
| [Android sharing](#android-sharing) | your Android phone is on the Wi-Fi already and has *Add device* in its Wi-Fi settings |
| [Browser app](#with-the-browser-app) | the speaker is connected with a cable, or you want to change the network later |

### Any phone

The speaker opens a small Wi-Fi network of its own, on which you tell it which
network to use.

1. Press **Aux and volume down** together on the speaker. The menu *Wi-Fi setup*
   opens on the display.
2. *Any phone* is selected already. Press **Aux** to start.
3. The display shows a QR code, in turn with a short instruction. Scan the code with
   the camera of your phone.
4. Tap the message that appears on the phone, and join the network.
5. A page opens on the phone, or a notification to sign in to the network, which
   leads to it. If neither appears, scan the second code, which the display shows
   as soon as the phone has joined.
6. Tap your own Wi-Fi network in the list. If it is not there, choose *Other
   network…* and type its name.
7. Enter the password of your Wi-Fi and tap *Connect*.
8. The display shows the name of your network and *Connected*. The network of the
   speaker disappears, and your phone returns to its usual one.

![The menu on the display, and the instructions shown in turn with the two codes](images/wifi-setup.png)

If the password was wrong, the page says so, and you can try again.

### Android sharing

The phone passes its own Wi-Fi access on to the speaker, so you do not type a
password. This is called Wi-Fi Easy Connect, and only some Android phones can do
it. The names in the settings differ a little between phones.

1. Check the phone first: connect it to the Wi-Fi that the speaker should use, open
   the Wi-Fi settings, and tap that network for its details. If there is no *Add
   device*, use [Any phone](#any-phone) instead. The QR code icon next to *Add
   network* is something else and does not work here.
2. Press **Aux and volume down** together on the speaker.
3. Select *Android sharing* with **volume down**, and press **Aux**.
4. Tap *Add device* on the phone, and scan the code on the display.
5. Confirm on the phone that it may share the network.
6. The display shows *Connecting…*, and then the name of the network and
   *Connected*.

### With the browser app

1. Connect the speaker to your router with an Ethernet cable, unless it is on the
   network already.
2. Open the browser app as described [below](#3-open-the-browser-app), and go to
   *Settings*.
3. Under *Wi-Fi*, choose your country if none is set. Some 5 GHz networks are not
   found without it.
4. Tap *Choose a network*, and then yours in the list, or *Other network…* to type
   its name.
5. Enter the password and tap *Connect*.
6. As soon as it says *Connected to* and the name of your network, you can unplug the
   cable. The address of the speaker on Wi-Fi is shown next to it. Use that one from
   then on.

### Leaving the Wi-Fi setup

The power key leads back to the menu, and from the menu out of the setup. It also
ends by itself after ten minutes.

## 3. Open the browser app

The speaker is controlled from a web page that it serves itself. There is no app to
install.

1. Open `https://` followed by the address of the speaker, for example
   `https://192.168.1.42`. With Wi-Fi it can be a different address than before;
   your router lists it.
2. The browser warns about the certificate, because the speaker has made it itself.
   Accept it for this address.
3. Choose **Connect**. The speaker shows a code. If it is the same as in the
   browser, press **Aux** on the speaker. The power key refuses.
4. Give the speaker a name under *Settings*. One called "Kitchen" is then also
   found at `https://kitchen.local`.

Every phone, tablet or computer is connected once in this way.

![The four pages of the browser app on a phone: Playing, Sources, Presets and Settings](images/browser-app.png)

You can try it without a speaker in the [demo](https://libretouch.net/demo/).

## 4. Play something { #music }

### Bluetooth

1. Hold the Aux key until the Bluetooth light blinks, or choose *Settings*, *Pair a
   new device*.
2. Within a minute, choose the speaker in the Bluetooth settings of your phone.
3. Compare the code on the phone with the one on the display, and confirm it on the
   phone.

Later you connect from the phone, or from the speaker: the last few devices are
listed under *Sources*.

### Internet radio

Choose the radio under *Sources*, then search or browse the directory. A station
that is not listed can be added with the address of its stream.

### Music from your network

- **From a media server,** such as a NAS: DLNA servers appear under *Sources*.
  Browse their folders and choose what to play.
- **From an app on the phone** that plays to DLNA devices: choose the speaker in
  that app.

### Aux

Connect the device to the Aux input and press the Aux key.

[Bluetooth LE Audio](bluetooth-le-audio.md) needs a USB stick. It is experimental
and not recommended.

## 5. Save presets { #presets }

Tap the star under what is playing, or next to an item in a list, and choose one of
the six numbers. The keys 1 to 6 on the speaker and the remote play it, also from
standby.

On the *Presets* page, *Edit* lets you swap and delete them.

## Keys

| Key | What it does |
|---|---|
| Power | Switches between standby and on. When switched on, the speaker continues with what it played last |
| 1 to 6 | Play a preset |
| Volume | Louder and quieter, in steps of 5 |
| Aux | Chooses the Aux input; allows a browser that asks for access |
| Aux, held | Lets a new phone pair over Bluetooth, for one minute |
| Aux and volume down together | Wi-Fi setup |

The remote control also has keys to pause, and to go to the next or previous track.
The thumb keys do nothing yet.

## Settings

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

## Update libretouch

The speaker cannot update itself yet. To install a newer version,
[restore the stock firmware](restore-stock-firmware.md) from a USB drive and install
libretouch again. Settings and presets are lost.

## If something does not work

| Problem | What to do |
|---|---|
| The installation does not start | The speaker has to run the stock firmware, and its address has to be right. A firewall on the computer may block the speaker; see [Troubleshooting](install-flash.md#troubleshooting) |
| The display stays dark | The speaker is in standby. Press the power key |
| No page opens on the phone during Wi-Fi setup | Scan the second code on the display. If that does not help, turn mobile data off for the setup |
| The browser does not find the speaker | Use its address instead of the name. Your router lists it. Phone and speaker have to be on the same network; a guest network usually keeps them apart |
| The browser warns about the certificate | This is expected; see [Open the browser app](#3-open-the-browser-app) |
| The phone does not find the speaker over Bluetooth | Hold the Aux key until the light blinks. The speaker can be found for one minute only |
| The speaker no longer starts | [Restore the stock firmware](restore-stock-firmware.md) from a USB drive |

Is something missing or wrong? Please
[open an issue](https://github.com/libretouch/libretouch/issues).
