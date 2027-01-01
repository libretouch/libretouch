# Connect to your network

With an Ethernet cable there is nothing to do; go on with
[the browser app](app.md). For Wi-Fi, the speaker needs your
password once, because it does not take it over from the stock firmware. There are
three ways:

| Way | Use it if |
|---|---|
| [Any phone](#any-phone) | you have a phone with a camera. This is the usual way |
| [Android sharing](#android-sharing) | your Android phone is on the Wi-Fi already and has *Add device* in its Wi-Fi settings |
| [Browser app](#with-the-browser-app) | the speaker is connected with a cable, or you want to change the network later |

## Any phone

The speaker opens a small Wi-Fi network of its own, on which you tell it which
network to use.

1. Press **Aux and volume down** together on the speaker. The menu *Wi-Fi setup*
   opens on the display.
2. *Any phone* is selected already. Press **Aux** to start.
3. The display shows a QR code, in turn with a short instruction. Scan the code with
   the camera of your phone.
4. Tap the message that appears on the phone, and join the network.
5. A page opens on the phone, or a notification to sign in to the network, which
   leads to it. If neither appears, [open it yourself](#setup-page).
6. Tap your own Wi-Fi network in the list. If it is not there, choose *Other
   network…* and type its name.
7. Enter the password of your Wi-Fi and tap *Connect*.
8. The display shows the name of your network and *Connected*. The network of the
   speaker disappears, and your phone returns to its usual one.

![The menu on the display, and the instructions shown in turn with the two codes](images/wifi-setup.png)

If the password was wrong, the page says so, and you can try again.

### If no page opens { #setup-page }

Stay connected to the network of the speaker, and scan this code, or open
[http://192.0.2.1](http://192.0.2.1) in the browser of the phone. The address is
the same for every speaker, and works only on its setup network. The display shows
the same code as soon as the phone has joined.

![QR code of the address http://192.0.2.1](images/setup-page.svg){ width="200" }

If that does not help, turn mobile data off for the setup.

## Android sharing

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

## With the browser app

1. Connect the speaker to your router with an Ethernet cable, unless it is on the
   network already.
2. Open the browser app as described in [Open the browser app](app.md), and go to
   *Settings*.
3. Under *Wi-Fi*, choose your country if none is set. Some 5 GHz networks are not
   found without it.
4. Tap *Choose a network*, and then yours in the list, or *Other network…* to type
   its name.
5. Enter the password and tap *Connect*.
6. As soon as it says *Connected to* and the name of your network, you can unplug the
   cable. The address of the speaker on Wi-Fi is shown next to it. Use that one from
   then on.

## Leaving the Wi-Fi setup

The power key leads back to the menu, and from the menu out of the setup. It also
ends by itself after ten minutes.
