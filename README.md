# libretouch

libretouch is an alternative firmware for Bose SoundTouch hardware. This
repository is the top-level Yocto repository.
Clone this (with submodules) to build.

The current primary target is the Bluetooth SoundTouch 20 Series III
(`spotty_sm2`). The project is still experimental; see [STATUS.md](STATUS.md)
for the current hardware and feature status.

> **The images are development images.** They run an SSH server and let root log
> in with no password. Read [the security note](docs/README.md#security-of-the-shipped-images)
> before putting a device on a network you do not control.

**Do you have a speaker and want to use libretouch?** Read the
[user manual](https://libretouch.net/manual/).

## Quick start

Install Git and the host tools required by OpenEmbedded. The recommended
environment is the TI Ubuntu 22.04 build container, usable directly with
Docker or Podman, or interactively through Distrobox. See
[Building](docs/build.md) for the container and host setup options.

Clone the repository and its layers:

```sh
git clone --recursive https://github.com/libretouch/libretouch.git
cd libretouch
```

Set up the build environment and build the default USB-boot image:

```sh
source setup-environment
bitbake libretouch-image
```

The default machine is `libretouch-usb`. `setup-environment` adds the build
directory to `BBPATH`, so BitBake can be invoked from the repository root or
from another working directory after the environment has been sourced.

To select a machine explicitly:

```sh
MACHINE=libretouch-usb bitbake libretouch-image
MACHINE=libretouch-net bitbake libretouch-image
MACHINE=libretouch-nand bitbake libretouch-image
```

The generated images are under `build/deploy-ti/images/<machine>/` — the TI BSP
layer redirects image deployment out of `build/tmp/`. Build downloads and shared
state are stored in the ignored `downloads/` and `sstate-cache/` directories
beside the repository.

## Machines

Machines are named after the boot method, not the product: one machine builds
for every supported board, and the bootloader picks the device tree that matches
the board it is running on.

| Machine | Purpose |
| --- | --- |
| `libretouch-usb` | USB boot from a flash drive — kernel, device tree and initramfs from FAT, rootfs from ext4 |
| `libretouch-net` | USB-RNDIS network boot; the recovery and unbricking path |
| `libretouch-nand` | Installation to internal NAND, packaged as an `.stu` update |

For the current supported hardware and feature matrix, see
[STATUS.md](STATUS.md). For installation, USB boot, recovery and flashing
cautions, see the [user documentation](docs/README.md).

## Repository layout

```text
libretouch/
├── build/conf/       BitBake layer and local configuration
├── docs/             User documentation: install, boot, recovery, drivers
├── sources/          Pinned Git submodules, including meta-libretouch
├── tools/            Host-side tools used by the documented procedures
├── web/              libretouch.net: landing page and MkDocs configuration
├── setup-environment Build environment setup script
├── STATUS.md         Hardware and feature status snapshot
├── LICENSE           GNU General Public License, version 2
└── README.md         Project entrypoint
```

Do not place debug utilities, captures, binaries, or device dumps in this
repository. Keep those in a separate working area.

## Updating layers

The top-level repository records exact submodule commits. Inspect or update
them deliberately:

```sh
git submodule status
git submodule update --remote sources/meta-libretouch
git add sources/meta-libretouch
git commit -m 'meta-libretouch: update pinned revision'
```

Do not update all layers casually: the TI and Yocto layer revisions must remain
compatible with one another.

## License

Unless a file says otherwise in its own header, this repository, including its
documentation and website, is licensed under the
[GNU General Public License, version 2](LICENSE) (`GPL-2.0-only`). The layers
under `sources/` are separate projects with licenses of their own.

## Further documentation

- [User documentation](docs/README.md) — installation, USB boot, recovery,
  unbricking, and the driver guide.
- [Building](docs/build.md) — host/container setup, build commands, outputs,
  and troubleshooting.
- [Project status](STATUS.md) — supported devices, feature matrix, and
  hardware overview.
