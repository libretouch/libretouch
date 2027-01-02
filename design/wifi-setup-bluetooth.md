# Wi-Fi setup over Bluetooth

**Status: built and tested, for speakers with a display.**
January 2027. One phone was tested, a Galaxy S24 with Chrome. What is said about
other software comes from its documentation and source code.

A speaker without a display cannot show the password of its setup network, so
it needs another way to get onto Wi-Fi. Bluetooth is one: an app or a web page
sends the network's name and password to the speaker.

## Ways to set up Wi-Fi

| Way | Phones | Needs a display | State |
|---|---|---|---|
| Setup network with a sign-in page | all | yes, for the password | built, default |
| Wi-Fi Easy Connect | some Android phones; not offered by a Galaxy S24 | yes, for the code | built, not tested to the end |
| Improv over Bluetooth | see below | no | built for speakers with a display, tested with one phone |

Improv is an addition. The setup network stays the default where there is a
display.

## Improv

[Improv Wi-Fi](https://improv-wifi.netlify.app/ble) is an open standard for
this: a Bluetooth LE service that takes the network and its password, can list
networks, and returns an address to open afterwards. We would not need an app of
our own:

| Who | With what |
|---|---|
| Home Assistant users, Android and iPhone | the [Home Assistant app](https://home-assistant.io/integrations/improv_ble); needs a Home Assistant server |
| Chrome, Edge and related browsers, not on iPhones | a [ready-made button](https://github.com/improv-wifi/sdk-ble-js) on libretouch.net; needs internet on the phone |
| An app of our own, if ever | libraries for [Android](https://github.com/improv-wifi/sdk-android) and [iOS](https://github.com/improv-wifi/sdk-iOS) |

Not covered: an iPhone without Home Assistant, with a speaker without a display.
For that, the speaker could say the password of the setup network, as digits.

Boards without Bluetooth, such as `lisa_scm`, cannot use any of this.

## Protecting the password

Improv sends the password in clear text. Its authorization, a key pressed on the
device, decides who may send, not who can listen. **The speaker therefore has to
require encryption for the command that carries the password.** In BlueZ that is
a flag of the characteristic:

| Flag | Pairing | Protects against |
|---|---|---|
| `encrypt-write` | any, also without a question | listening, if the pairing used Secure Connections |
| `encrypt-authenticated-write` | with a question, also the older kind | also somebody in between, if the pairing used Secure Connections |
| `secure-write` | LE Secure Connections, with the same number on both sides | both |

- With a display: `secure-write`. The number is confirmed on the phone; the
  speaker only shows it.
- Without a display only `encrypt-write` is left. Somebody in between would have
  to be near and act while the setup is open. BlueZ has no flag that asks for
  Secure Connections without a compared number, so older pairing, which can be
  broken by listening, would have to be refused in another way. Open.
- An app that cannot handle the encryption is not supported. The password is
  never accepted in clear text.

The apps know nothing of this; the phone's system has to pair when the write is
refused. Chromium's notes say that
[Android and macOS do so by themselves](https://chromium.googlesource.com/chromium/src/+/aacceaa1298d958398737a81a4a38a75c82e42d5),
and that on Windows and Linux the browser has to pair explicitly.

## One pairing for Wi-Fi and music

With Cross-Transport Key Derivation (Bluetooth 4.2), both sides compute the key
for classic Bluetooth from a pairing over LE. The kernel of the speaker has it
and offers it whenever Secure Connections are on, the default of BlueZ.
[iOS has it since version 13](https://support.apple.com/guide/security/sec82597d97e/web);
the Galaxy S24 does it too.

A phone that has set up Wi-Fi is then paired for music too. That took two fixes,
both local patches in meta-libretouch:

| Where | What was wrong |
|---|---|
| BlueZ | The phone was not put on the list of devices that may connect, because its support for classic Bluetooth is found out only after the pairing. |
| Kernel | The derived key was taken for one that needs AES, which the onboard radio does not have on classic Bluetooth, and every connection was ended. |

To settle:

- Whether a phone may connect for audio by itself after the setup. That must not
  change the source. The S24 connected when it was told to.
- Who sets up Wi-Fi from a laptop does not want it as a source. Either the
  pairing is removed after the setup, or the speaker asks.
- Derived keys can replace existing ones, which
  [has been used for attacks](https://arxiv.org/pdf/2009.11776). New pairings are
  accepted only for a limited time after a key press, as today.
- Pairing without a number to compare is refused while the setup is open.

## On the speaker

libretouch-ctrl

1. opens the setup from the Wi-Fi menu, entry "Bluetooth", for a limited time,
2. registers the Improv service with BlueZ and announces it over LE. A speaker
   without a name of its own is called "libretouch" and the last four digits of its
   Bluetooth address, because it can be named only after the pairing. The setup
   network has the same name,
3. lists networks, and hands what it receives to the same code as the sign-in
   page,
4. reports the result, with the address of the browser app,
5. withdraws the service when the setup ends.

The page for it is `web/wifi/`, at https://libretouch.net/wifi; the
display shows a code for it. It speaks
the protocol itself instead of using the ready-made button: it can explain the
number to compare, and brings no other software along.

The Improv service is not announced outside of the setup. Running it next to the
LE Audio announcement is not tested.

## Test results

On a SoundTouch 20 with the onboard radio:

| Question | Answer |
|---|---|
| Does the radio pair with LE Secure Connections? | yes |
| Does a phone pair by itself when a write is refused? | Chrome on a Galaxy S24: yes, with the ready-made button |
| Is classic audio paired after that, without another question? | yes, with the two fixes |
| Does the phone connect for audio by itself? | not seen; music played after connecting in the phone's settings |
| Is a command refused after pairing without a number? | yes |
| Is a network that does not exist reported? | yes, after 23 seconds |

The speaker was on the network about two seconds after it had received the
password.

## Open

- The Home Assistant app, on Android and iPhone.
- Other phones, and browsers on computers.
- Speakers without a display.
