# Wi-Fi setup over Bluetooth

**Status: proposal. Nothing here is implemented or tested.** January 2027. The
statements about other software come from its documentation and source code.

A speaker without a display cannot show the password of its setup network, so
it needs another way to get onto Wi-Fi. Bluetooth is one: an app or a web page
sends the network's name and password to the speaker.

## Ways to set up Wi-Fi

| Way | Phones | Needs a display | State |
|---|---|---|---|
| Setup network with a sign-in page | all | yes, for the password | built, default |
| Wi-Fi Easy Connect | some Android phones; not offered by a Galaxy S24 | yes, for the code | built, not tested to the end |
| Improv over Bluetooth | see below | no | this proposal |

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
| `encrypt-write` | without a question | listening |
| `encrypt-authenticated-write` | the same number on both sides, confirmed with a key | also somebody in between |

- With a display: the second one. Without: the first one. Somebody in between
  would have to be near and act within the minute after the key press.
- Only LE Secure Connections are accepted. Older pairing without a question can
  be broken by listening.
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
for Android there is a [general statement](https://arxiv.org/pdf/2009.11776) only.

A phone that has set up Wi-Fi would then be paired for music too. To settle:

- A phone may connect for audio at once. That must not change the source.
- Who sets up Wi-Fi from a laptop does not want it as a source. Either the
  pairing is removed after the setup, or the speaker asks.
- Derived keys can replace existing ones, which
  [has been used for attacks](https://arxiv.org/pdf/2009.11776). New pairings are
  accepted only for a limited time after a key press, as today.

## On the speaker

libretouch-ctrl has what is needed: the keys, the pairing window, and joining
Wi-Fi networks. It would

1. open the setup after a key press, for a limited time,
2. register the Improv service with BlueZ and announce it over LE; the LE Audio
   announcement must give way or share,
3. hand what it receives to the same code as the sign-in page, and report the
   result,
4. return the address of the browser app,
5. withdraw the service when the setup ends.

Nothing is announced outside of the setup.

## To be tested first

These decide whether the proposal holds. None needs the Improv service itself;
a characteristic that requires encryption is enough.

1. Does the onboard radio pair with LE Secure Connections?
2. Does a phone pair by itself when a write is refused: the Home Assistant app on
   Android and iPhone, and Chrome on Android?
3. Is classic audio paired after that, without another question?
4. Does the phone connect for audio by itself, and what does the speaker do?
