# AGENTS.md — libretouch (top-level build repository)

## What this repository is

libretouch is an alternative firmware for Bose SoundTouch hardware, built with
Yocto/OpenEmbedded for TI **AM335x (Cortex-A8)** boards. This repository is the
top-level *integration* repository: build configuration, user documentation, and
the pinned layer submodules. It contains no recipes of its own.

Everything that describes the hardware — machines, recipes, kernel and U-Boot
patches, device trees — lives in `sources/meta-libretouch`, which is a **separate
repository with its own `AGENTS.md`**. Read that file before changing anything
below `sources/meta-libretouch/`.

## Repository layout

| Path | Purpose |
|---|---|
| `setup-environment` | Sourced once per shell; sets `BUILDDIR`, `BBPATH` and the default `MACHINE` |
| `build/conf/bblayers.conf` | Layer list, referenced relative to `${TOPDIR}` |
| `build/conf/local.conf` | Build-local configuration (machine, distro, dirs) |
| `docs/` | User documentation, published as-is — see the rules below |
| `sources/` | Pinned Git submodules, including `meta-libretouch` |
| `STATUS.md` | Supported-device and feature matrix |

`build/tmp*`, `build/workspace`, `downloads/` and `sstate-cache/` are generated
and ignored. Never commit build output, device dumps, captures or binaries here.

## Layers and submodules

- **Every layer under `sources/` except `meta-libretouch` is upstream and must
  never be edited.** Fixes belong in a `.bbappend` or a patch inside
  meta-libretouch.
- The submodule revisions are pinned deliberately. Do not update them casually —
  the TI and Yocto layer revisions have to stay compatible with one another.
  Updating `sources/meta-libretouch` is the normal case; bumping anything else
  needs a reason.

## Building

Running bitbake, devtool, or any other bitbake utility must be done inside the
build container described in [docs/build.md](docs/build.md). How that container
is entered is a property of the developer's machine, not of this repository.
Inside it, from the repository root:

```sh
source setup-environment
MACHINE=libretouch-usb bitbake linux-ti-staging
```

`source setup-environment` puts the build directory on `BBPATH`, so bitbake can
be invoked from the repository root. `MACHINE` defaults to `libretouch-usb`.
The machines are `libretouch-nand`, `libretouch-usb` and `libretouch-net`, one
per boot method; see the layer's `AGENTS.md` for what each one is.

- If you are not asked to work on something on your own, do not build yourself,
  the user will do that.
- If you build yourself, keep console output small — use `tail`.

## Devtool

For packages set up with devtool, **NEVER** modify patches in the meta-layer.
**ALWAYS** modify the code in `build/workspace/sources/*` and create a git
commit there; bitbake picks that up automatically.

To determine which packages are set up with devtool, check which subfolders of
`build/workspace/sources/` exist.

When the Linux kernel is using devtool, **NEVER** copy a `.config` file into the
workspace folder — the recipe uses an external build and the source must stay as
clean as `make mrproper` leaves it.

When the Linux kernel is using devtool and you update `SRC_URI`, also update the
copy of the files in the `oe-local-files` folder.

## User documentation (`docs/`)

`docs/` is written for device owners and is published as-is. Two rules apply to
every page there:

1. **Nothing about reverse-engineering, and nothing in a legal grey area.** No
   mention of analysing, extracting from, decompiling or redistributing the
   original firmware, and no material derived from it. Naming a stock firmware
   *version* as a prerequisite is fine; describing where knowledge of it came
   from is not.
2. **Link only to other `docs/` pages, to `STATUS.md`, or to meta-libretouch.**
   No links to kernel or U-Boot sources, to `AGENTS.md`, or to internal
   engineering notes — those are not part of the published repositories.

Every page a user is told to follow must be reachable from `docs/README.md`, and
every tool a page tells the user to run must actually be present in this
repository (see `tools/`).

## Hardware safety

**Never flash anything on the device without explicit approval.** This covers
every write to NAND — `nandwrite`, `flash_erase`, `ubiformat`, `ubiupdatevol`,
`fw_setenv`, `saveenv` at the U-Boot prompt, an STU update, a `dd` to
`/dev/mtd*`, or any other U-Boot command that does one of these. Ask first, every time, for every partition. Approval for one write
is not approval for the next. Read-only inspection needs no approval.

The device's on-flash MLO and U-Boot *can* be rewritten, but as a matter of
policy they are left alone. Our own MLO and U-Boot do boot `spotty_sm2` from
NAND, Ping/Pong selection included, but they implement no `sweup` and none of
the keypad emergency functions, so a device carrying them has lost the stock
installation, update and recovery routes. A bad write to those partitions is
recoverable only through the USB-RNDIS path — which works, but is slow and
involved.

## Clean implementation

libretouch is a clean implementation. No binaries and no copyrighted material
from the original firmware shall ever be added to either repository, and
**NEVER** mention reverse-engineering in any file you write unless **explicitly**
requested.

## Other tools

- Do not look for files outside the workspace unless asked to do so
- Never use `find` on the root path
- Be careful when searching for files in the build folder, it has a huge number
  of files
