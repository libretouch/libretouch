# Bluetooth LE Audio

**LE Audio is experimental, and we do not recommend it.** The only thing it adds
is that you can seek within a track from the browser app or Home Assistant. In
return you lose covers and the artist's name. Without a Bluetooth stick in the
speaker, none of this page applies: it then uses normal Bluetooth, which works
well.

## Comparison

| | Normal Bluetooth | LE Audio |
|---|---|---|
| Stability | Good | Basic |
| Hardware | The speaker's own radio | A USB stick that supports LE Audio, in a USB-A socket |
| Phone | Any | One with LE Audio, which has to be on for the speaker |
| Play, pause, skip | Yes | Yes |
| **Seek within a track** | **No** | **Yes** |
| Title and track length | Yes | Yes |
| Artist | Yes | No, the phone did not send it |
| Covers | Yes, if the phone offers them | No |
| Volume, from the phone and the speaker | Yes | Yes |
| Codecs | aptX HD, aptX, AAC, SBC | LC3 |
| Auracast (broadcasts) | No | No |

The LE Audio column comes from one Android phone with one stick, in January
2027. We did not compare sound quality, range or delay.

## Good to know

- **The phone plays by itself at first.** It took about 12 seconds from
  connecting until the music came from the speaker.
- **Phones have to be paired again,** because the stick is a Bluetooth device of
  its own.
- Connecting from the speaker, and *Stay connected in standby*, have not been
  tried with LE Audio.

## Trying it anyway

You need a stick that supports *LE Audio with isochronous channels*. A high
Bluetooth version on the box is not enough: we had a Bluetooth 6.0 stick that
cannot do it. The ASUS USB-BT600 (Realtek RTL8761CU) is the one that we tested.

1. Plug the stick into the speaker. It replaces the speaker's own radio as long
   as it is plugged in, also for phones without LE Audio.
2. Pair the phone as described in the [user manual](https://libretouch.net/manual/music/#bluetooth).
3. In the phone's settings for the speaker, turn on *LE Audio* if it is off.

To go back, unplug the stick.
