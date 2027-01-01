# Install libretouch

All you need is a USB drive. The speaker does not have to be opened, and it does not
have to be on a network.

1. **Check the version of the stock firmware.** Hold preset 5 and volume down, and
   look for the version with the volume keys. It has to be **15.00.20 or newer**.
   If it is older, [install a newer stock firmware](https://libretouch.net/docs/restore-stock-firmware/)
   first, in the same way as libretouch below.
2. **Get the firmware file.** There is no download yet. For now you
   [build it yourself](https://libretouch.net/docs/build/) on a Linux computer, for the machine
   `libretouch-nand`. The result is a file that ends in `.stu`.
3. **Prepare the drive.** Format a USB drive of 32 GB or less as FAT32, and copy the
   file to it under the name **`Update.stu`**, by itself. Small, older drives work
   best.
4. **Unplug the speaker**, and insert the drive into the USB port on the back.
5. Hold **preset 4 and volume down**, and plug the power in while you hold both.
   Release them when the display shows a crossed-out hand.
6. **Wait about two minutes, and do not unplug the speaker.** It installs libretouch
   and restarts by itself. The display is dark then, because the speaker is in
   standby.
7. Remove the drive, and press the power key to wake the speaker.

If nothing happens in step 5, try another drive. If the installation was
interrupted, repeat it from step 4.

It can also be done [over the network](https://libretouch.net/docs/install-flash/#install-over-the-network),
without a drive.
