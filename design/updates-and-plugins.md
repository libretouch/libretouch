# Updates over the network, persistent data and third-party plugins

**Status: proposal.** Section 2 is implemented and tested, the rest is not.
Checked on a SoundTouch 20 Series III on 2026-12-31.

Three things are wanted: updates that install themselves, plugins from other
people, and settings that survive both. They share their foundations, so they
are designed together.

## Goals

- An update that fails leaves a speaker that works, without anyone touching it.
- An update loses neither settings nor plugins.
- A plugin can be installed without building an image, and cannot hold up or
  break a system update.
- Nothing is installed because somebody else on the network asked for it.

Not goals: a general package manager, a catalogue of plugins, updating the
bootloader.

## What is there today

| | Today |
|---|---|
| Slots | Ping and Pong, 5.2 MB for the kernel and 100.7 MB for the root file system each |
| Image | kernel 3.5 MB, root file system 54.6 MB, about 32 MB of each slot not assigned |
| Persistent partition | 39.8 MB, shared by both slots, about 35 MB free, not used by libretouch |
| Settings | in `/var/lib` and `/etc` of the running slot, lost when the slot is written |
| Watchdog | hardware, 30 s, fed by systemd from about 2 s after the kernel starts |
| Kernel panic | restarts after 10 s |
| Plugins | separate programs on D-Bus, started from `batahola-plugin@.service`, with a versioned protocol |

### Three gaps

This is how it was before section 2 was implemented.

1. **There is no automatic way back.** The bootloader starts the slot marked
   `Linxt` and does not change the mark. If the new system never gets as far as
   clearing it, every restart picks the same slot again. Confirmed on the
   device, see [the test](#test-of-the-slot-marks).
2. **A slot is confirmed too early.** `libretouch-slot-finalize` runs after
   `local-fs.target`: before sound, network or the web page have started.
3. **The watchdog only covers systemd.** A system in which systemd runs but
   nothing plays is healthy as far as it knows. Before systemd has started,
   nothing covers a kernel that hangs: the watchdog driver switches the
   watchdog off when it starts, 0.4 s after the kernel, and systemd switches it
   on again at about 2 s.

## 1. Persistent data

The volume on `NAND.Persistent-Storage` is mounted at `/persist`. libretouch
uses `/persist/libretouch` only and leaves everything else there alone, because
the stock firmware keeps its data on the same volume and may be restored later.

```
/persist/libretouch/
    state/      settings, one directory per service
    before/     copy of state/ made before the last update
    identity/   machine-id, SSH host keys
    plugins/    see section 4
    update/     log and result of the last update
```

- The directories of the services in `/var/lib` become bind mounts of `state/`:
  `batahola`, `bluetooth`, `libretouch-ctrl`, `libretouch-http`,
  `libretouch-wifi`. The services do not change.
- `alsa`, `wireplumber` and `systemd` stay in the slot; they can be recreated.
- On the first start with an empty `state/`, the settings of the slot are
  copied.
- If the volume cannot be mounted, the speaker starts with the settings of the
  slot and says so on the web page. It never formats the volume by itself.

**Two systems read the same settings.** After a rollback the older one has to
cope with what the newer one wrote:

- Formats are only extended. Unknown fields are ignored and kept.
- When that is not possible, the format gets a new number. A system that finds
  a number it does not know uses `before/`.

With the settings gone, nothing writes to the root file system any more. It can
be mounted read-only, and the 5 MB of slack in the image are no longer needed.

To be measured: what the mount adds to the start. Bluetooth, Batahola and the
control service have to wait for it.

## 2. Trying and confirming a slot

The mark has to be taken back by the new system itself, as early as possible:

| Step | New slot | Old slot | A restart now starts |
|---|---|---|---|
| Update written | `Linxt` | `Linux` | new |
| New system, first service | `Linub` | `Linux` | **old** |
| Health check passed | `Linux` | `Linpv` | new |

The bootloader starts the slot marked `Linux` when the other is marked `Linub`.
This was confirmed on the device in both directions.

The mark must be changed only while the other slot is marked `Linux`. The
service checks that first and leaves everything as it is otherwise.

**Health check.** All of these, for two minutes:

- no failed service
- Batahola answers and has found the sound output
- the control service and the web page answer
- there is a Wi-Fi interface. Whether it has an address is not checked: a router
  that is off must not undo an update

If that has not been reached after ten minutes, the speaker restarts into the
old system, but not while music plays. With section 3, a version that failed
will be remembered and not installed again by itself.

A restart or a power cut before the system is confirmed, about two and a half
minutes after its start, also leads back to the old one.

**What remains.** A kernel that does not reach the first service is still
started again and again. Options, to be tried in this order:

1. Start the new kernel with kexec from the old system and set no mark until it
   is healthy. Any restart then leads back. Needs kexec support in the kernel,
   and every driver has to cope with it.
2. Accept it: the kernel of a release is tested on every supported board, and
   recovery from a USB drive is documented.

Changing the bootloader or its environment is not an option: a mistake there
cannot be repaired from the running system.

**Watchdog.** `omap_wdt.early_enable=1` in the built-in kernel command line
starts it with its driver, 0.7 s after the kernel. That is not enough: the
kernel then feeds the watchdog itself until a program opens it, for as long as
that takes. `CONFIG_WATCHDOG_OPEN_TIMEOUT=60` limits this. The rescue shell of
the USB and network boot feeds the watchdog itself, so nobody working there is
interrupted. The time from the bootloader to the driver stays uncovered unless
the bootloader leaves the watchdog running.

## 3. System updates

### Package

- a manifest: version, supported boards, size and SHA-256 of kernel and root
  file system, oldest version that may update directly
- a signature of the manifest (Ed25519)
- the kernel and the root file system

The signing key is kept offline. Images contain two public keys, so that one
can be replaced. Files are served by an ordinary web server; the request
contains nothing that identifies the speaker.

### Installing

1. Fetch the manifest and check signature, board and version. An older version
   is only installed by hand.
2. Copy `state/` to `before/`.
3. Stream the root file system into the inactive slot. The image does not fit
   into memory (113 MB) or the persistent partition, so it is written as it
   arrives. Erase counts of the flash are kept.
4. Write the kernel without a mark.
5. Read both back and compare the checksums with the signed manifest.
6. Set `Linxt`. This is the last step: until then, a power cut changes nothing.
7. Restart.

The slot being written is the fallback, so from step 3 until the new system is
confirmed there is only one good system.

### When

- by hand from the web page, or automatically; automatic can be switched off
- automatic only in standby for at least 30 minutes, at night, at a random time
  within the window, with no Bluetooth device connected
- the display stays dark during such a restart: a loading screen at 3 a.m. is
  not wanted
- the web page shows what was installed, when, and whether it was undone

### Tool

| | SWUpdate | Own service |
|---|---|---|
| Signatures, streaming, recovery from errors | there and widely used | to be written |
| Slot marks | own handler | own code |
| Size, memory | to be measured | TLS is already in the image |
| Fits the web page | through its interface | directly |

Suggested: try SWUpdate first and take it if it keeps erase counts, runs in the
memory we have and adds no more than 1 MB. Checking signatures and writing flash
is code best not written twice.

## 4. Plugins

### Package

One file, an archive with:

| | |
|---|---|
| `plugin.toml` | id, name, version, licence, home page, protocol version, address and key for updates (optional) |
| `plugin` | the program |
| `defaults.toml` | settings to start with (optional) |

No scripts, no units, no other files: installing means unpacking.

### What a plugin may rely on

- the plugin protocol of Batahola. A daemon accepts the same major version and
  a minor version that is not newer than its own.
- `libc`, `libm` and `libpipewire-0.3`, in at least the versions named in the
  plugin documentation
- its own directory for data

Everything else has to be part of the program. The list is a promise: removing
something from it is a new major version, and the build checks that the image
contains it.

### Storage and updates of the system

```
/persist/libretouch/plugins/<id>/<version>/
```

- Several versions can be installed. At the start, the newest one the daemon
  accepts is used. After a rollback that may be the previous one, which is why
  the last version is kept.
- If none fits, the plugin is switched off and the web page says that it needs
  an update. Its settings stay.
- Before an update started by hand, the web page lists plugins that will not
  work with it. An automatic update does not wait for them.
- A limit for all plugins together (suggested: 20 MB) keeps room for settings.

### Isolation

Plugins of the image all run as the user `batahola`. Others get more limits:

- a user of their own for each plugin, and no access to the settings of others
- the restrictions of the existing unit, plus a memory limit (suggested: 24 MB)
  and a lower priority than playback. Five failures in a row switch it off.
- on D-Bus only the name of their own id. The policy allows the user `batahola`
  any plugin name today, so the daemon has to check the user behind a name.

A plugin can still use the network and play sound. The web page says so before
installing.

### Installing

1. The user uploads the file or enters an address on the web page.
2. The page shows name, version, licence, checksum and who signed it, and that
   it does not come from libretouch.
3. The user confirms with a button on the speaker, as when a browser is
   enrolled.

The key of a plugin is remembered with its first installation. Updates signed
with it need no button; anything else is a new installation.

The project publishes the mechanism, its documentation and one example. It
hosts and recommends no plugins of others.

## Before images can be published

Updates need published images, which there are none of yet:

- The images let root log in over SSH without a password. That has to go.
- The open points of the licence review have to be settled, and the sources
  offered for each release.
- Releases need version numbers and a test on every supported board.

Until then all of this can be used with images people build and sign themselves;
the public key is a build setting.

## Order

| | Step | Useful by itself |
|---|---|---|
| 1 | Persistent settings | settings survive every way of updating |
| 2 | Slot marks, health check, watchdog | a failed update by hand undoes itself |
| 3 | Signed updates, started by hand | |
| 4 | Plugins from `/persist`, installed over SSH | private plugins without an own image |
| 5 | Plugins on the web page | |
| 6 | Automatic updates | |

Step 4 depends only on step 1 and can be brought forward. Automatic updates come
last: they need everything else to have proved itself.

## Open questions

- Does the bootloader leave the watchdog running when it starts the kernel?
- Can the stock firmware still use the persistent volume after our kernel has
  written to it?
- Does kexec work on this board?
- Which boards have the same partitions? The build assumes that all do.
- Who may see a plugin's settings page, and does a plugin get one at all? See
  the proposal for plugin configuration in Batahola.

## Test of the slot marks

SoundTouch 20 Series III, U-Boot 2014.07-05722, 2026-12-31. Both slots held the
same working image. In Pong, `libretouch-slot-finalize` was switched off, so
that it behaved like a system that never gets as far as confirming itself. The
slot was read from the serial console and from the running system.

| Marks before the restart (Ping / Pong) | Started | Marks afterwards |
|---|---|---|
| `Linux` / `Linxt` | Pong | unchanged |
| `Linux` / `Linxt`, second restart | **Pong again** | unchanged |
| `Linux` / `Linub` | Ping | unchanged |
| `Linub` / `Linux` | Pong | unchanged |
| `Linxt` / `Linux` | Ping | `Linux` / `Linpv`, by `libretouch-slot-finalize` in Ping |

- The bootloader never changed a mark.
- A slot that is not confirmed is started again and again.
- `Linub` in the new slot leads back to the old one, whichever of the two is
  the new one.

Not tested: a kernel that cannot be loaded or that hangs, and a restart by the
watchdog. All restarts were ordered ones.

## Test of the trial and the watchdog

Same device and day, with the new system in Pong:

| Case | Result |
|---|---|
| Restart 45 s after the start, before the confirmation | Ping started |
| Web server missing, limit shortened to 60 s | restarted by itself after 70 s, Ping started |
| Nothing wrong | confirmed after 163 s, marks `Linpv` / `Linux` |

The watchdog was tested on a second device with a network boot whose NFS server
was off, so that the start got stuck before systemd:

| Kernel and initramfs | Result |
|---|---|
| Before the change | stuck until the test ended after 170 s |
| New kernel, old initramfs | reset about 50 s after the driver started, twice in a row |
| New kernel, new initramfs with the rescue shell feeding the watchdog | no reset in 150 s |

Not tested: a kernel that hangs before the watchdog driver starts or cannot be
loaded, the full limit of ten minutes, and giving up while music plays.
