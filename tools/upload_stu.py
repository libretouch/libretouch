#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Install a SoundTouch .stu package through the stock network updater.

The device cannot receive the package directly over the LAN: its direct-upload
port is firewalled.  This tool instead runs a small HTTP server, generates the
required update index, asks the device's port-8090 API to fetch that index, and
keeps serving the .stu until it has been transferred.

Only the Python standard library is required.

Example:
    ./upload_stu.py 10.0.2.25 libretouch-image.stu

If automatic address detection chooses an address the device cannot reach:
    ./upload_stu.py 10.0.2.25 image.stu --advertise-address 10.0.1.33

To use an index and package already hosted by another server:
    ./upload_stu.py 10.0.2.25 --update-server http://server/index.xml
"""

from __future__ import annotations

import argparse
import http.client
import os
import re
import socket
import struct
import sys
import threading
import time
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

API_PORT = 8090
DEFAULT_SERVE_PORT = 8000
CHUNK_SIZE = 256 * 1024
STU_HEADER_SIZE = 20
STU_SECTION_HEADER_SIZE = 292


class UserError(Exception):
    """An error that should be shown without a traceback."""


@dataclass(frozen=True)
class Section:
    name: str
    revision: str
    size: int


@dataclass(frozen=True)
class StuInfo:
    size: int
    crc32: int
    sections: tuple[Section, ...]

    def release(self) -> str | None:
        for section in self.sections:
            if section.name == "ubi.img" and section.revision:
                return section.revision.split("@", 1)[0]
        for section in self.sections:
            candidate = section.revision.split("@", 1)[0]
            if candidate and candidate[0].isdigit() and "." in candidate:
                return candidate
        return None

    def targets(self) -> tuple[tuple[str, str], ...]:
        """Return the module/codename targets encoded after '@' in revisions."""
        found: list[tuple[str, str]] = []
        for section in self.sections:
            if "@" not in section.revision:
                continue
            target_text = section.revision.split("@", 1)[1]
            module: str | None = None
            for token in target_text.split("+"):
                token = token.strip().lower()
                if not token:
                    continue
                if "/" in token:
                    module, codename = token.split("/", 1)
                elif module:
                    codename = token
                else:
                    continue
                target = (module, codename)
                if target not in found:
                    found.append(target)
        return tuple(found)


@dataclass(frozen=True)
class DeviceModel:
    device_id: str
    module: str
    codename: str
    product_name: str
    index_name: str | None = None
    default_for_target: bool = True

    @property
    def target(self) -> tuple[str, str]:
        return self.module, self.codename

    @property
    def product_name_for_index(self) -> str:
        return self.index_name or self.product_name


DEVICE_MODELS = (
    DeviceModel("0x0923", "scm", "spotty", "SoundTouch 20"),
    DeviceModel("0x0924", "scm", "mojo", "SoundTouch 30"),
    DeviceModel("0x0925", "scm", "taigan", "SoundTouch Portable"),
    DeviceModel("0x0931", "scm", "stockholm", "Stockholm (legacy/unknown)"),
    DeviceModel("0x0932", "scm", "nelson", "Wave SoundTouch"),
    DeviceModel("0x0933", "scm", "otto", "VideoWave"),
    DeviceModel("0x0934", "scm", "corey", "Lifestyle"),
    DeviceModel("0x0935", "scm", "luke", "SoundTouch Stereo JC"),
    DeviceModel("0x0936", "scm", "colin", "SoundTouch SA-4"),
    DeviceModel("0x0938", "scm", "triode", "Cinemate"),
    DeviceModel("0x0939", "sm2", "rhino", "SoundTouch 10"),
    DeviceModel("0x093A", "sm2", "burns", "SoundTouch SA-5"),
    DeviceModel("0x093B", "sm2", "spotty", "SoundTouch 20"),
    DeviceModel("0x093C", "sm2", "mojo", "SoundTouch 30"),
    DeviceModel("0x093D", "sm2", "nelson", "Wave SoundTouch"),
    DeviceModel("0x093E", "sm2", "otto", "VideoWave"),
    DeviceModel("0x093F", "sm2", "corey", "Lifestyle"),
    DeviceModel("0x0940", "sm2", "luke", "SoundTouch Stereo JC"),
    DeviceModel("0x0941", "sm2", "colin", "SoundTouch SA-4"),
    DeviceModel("0x0942", "sm2", "triode", "Cinemate"),
    DeviceModel("0x0944", "scm", "otto", "VideoWave", None, False),
    DeviceModel("0x0945", "scm", "corey", "Lifestyle", None, False),
    DeviceModel("0x0946", "sm2", "otto", "VideoWave", None, False),
    DeviceModel("0x0947", "sm2", "corey", "Lifestyle", None, False),
    DeviceModel("0x0948", "sm2", "bardeen", "Lifestyle", "Bardeen"),
    DeviceModel("0x0949", "sm2", "ginger", "SoundTouch 300", "Ginger"),
    DeviceModel("0x094A", "sm2", "binky", "SoundTouch Wireless Link Adapter", "Binky"),
)

# A lisa_scm adapter obtains its software-update identity from the product on
# its ABL link.
LISA_SCM_DEVICE_IDS = {
    "0x0923", "0x0924", "0x0925", "0x0932",
    "0x0933", "0x0934", "0x0935", "0x0936",
}


def _cstring(raw: bytes, label: str) -> str:
    raw = raw.split(b"\0", 1)[0]
    try:
        return raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise UserError(f"invalid non-ASCII {label} in STU") from exc


def inspect_stu(path: Path) -> StuInfo:
    """Validate all STU framing and CRCs without loading the image into RAM."""
    actual_size = path.stat().st_size
    whole_crc = 0
    sections: list[Section] = []

    with path.open("rb") as stream:
        header = stream.read(STU_HEADER_SIZE)
        if len(header) != STU_HEADER_SIZE:
            raise UserError("file is too short to contain an STU header")
        whole_crc = zlib.crc32(header, whole_crc)

        header_size, magic, declared_size, section_header_size, stored_crc = \
            struct.unpack(">I4sIII", header)
        if header_size != STU_HEADER_SIZE or magic != b"BOSE":
            raise UserError("invalid STU header or magic")
        if declared_size != actual_size:
            raise UserError(
                f"STU length mismatch: header says {declared_size:,} bytes, "
                f"file has {actual_size:,}"
            )
        if section_header_size != STU_SECTION_HEADER_SIZE:
            raise UserError(
                f"unsupported STU section-header size {section_header_size}"
            )
        calculated_crc = zlib.crc32(header[:16]) & 0xFFFFFFFF
        if stored_crc != calculated_crc:
            raise UserError(
                f"STU header CRC mismatch: stored 0x{stored_crc:08X}, "
                f"calculated 0x{calculated_crc:08X}"
            )

        offset = STU_HEADER_SIZE
        while offset < actual_size:
            section_header = stream.read(STU_SECTION_HEADER_SIZE)
            if len(section_header) != STU_SECTION_HEADER_SIZE:
                raise UserError(f"truncated section header at offset {offset}")
            whole_crc = zlib.crc32(section_header, whole_crc)

            name = _cstring(section_header[0x04:0x84], "section name")
            size = struct.unpack_from(">I", section_header, 0x84)[0]
            duplicate_size = struct.unpack_from(">I", section_header, 0x88)[0]
            revision = _cstring(section_header[0x94:0x118], "revision")
            payload_crc = struct.unpack_from(">I", section_header, 0x118)[0]
            section_crc = struct.unpack_from(">I", section_header, 0x120)[0]

            if not name:
                raise UserError(f"empty section name at offset {offset}")
            if size != duplicate_size:
                raise UserError(
                    f"section {name!r} has inconsistent payload lengths "
                    f"({size:,} and {duplicate_size:,})"
                )
            calculated_section_crc = zlib.crc32(section_header[:0x120]) & 0xFFFFFFFF
            if section_crc != calculated_section_crc:
                raise UserError(f"section {name!r} header CRC mismatch")
            if offset + STU_SECTION_HEADER_SIZE + size > actual_size:
                raise UserError(f"section {name!r} payload extends past EOF")

            calculated_payload_crc = 0
            remaining = size
            while remaining:
                chunk = stream.read(min(CHUNK_SIZE, remaining))
                if not chunk:
                    raise UserError(f"section {name!r} payload is truncated")
                remaining -= len(chunk)
                calculated_payload_crc = zlib.crc32(chunk, calculated_payload_crc)
                whole_crc = zlib.crc32(chunk, whole_crc)
            calculated_payload_crc &= 0xFFFFFFFF
            if payload_crc != calculated_payload_crc:
                raise UserError(
                    f"section {name!r} payload CRC mismatch: "
                    f"stored 0x{payload_crc:08X}, "
                    f"calculated 0x{calculated_payload_crc:08X}"
                )

            sections.append(Section(name, revision, size))
            offset += STU_SECTION_HEADER_SIZE + size

    if not sections:
        raise UserError("STU contains no sections")
    return StuInfo(actual_size, whole_crc & 0xFFFFFFFF, tuple(sections))


def infer_advertise_address(device: str, api_port: int) -> str:
    """Ask the routing table which local IPv4 address reaches the device."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect((device, api_port))
            return str(sock.getsockname()[0])
    except OSError as exc:
        raise UserError(
            "could not determine the local address used to reach the device; "
            "pass --advertise-address explicitly"
        ) from exc


def build_index(
    info: StuInfo,
    release: str,
    host_url: str,
    url_path: str,
    filename: str,
    models: tuple[DeviceModel, ...],
    hardware_revision: str,
) -> bytes:
    root = ET.Element("INDEX", {"REVISION": "02.11.00"})
    for model in models:
        device = ET.SubElement(
            root,
            "DEVICE",
            {"ID": model.device_id, "PRODUCTNAME": model.product_name_for_index},
        )
        hardware = ET.SubElement(
            device, "HARDWARE", {"REVISION": hardware_revision}
        )
        release_node = ET.SubElement(
            hardware,
            "RELEASE",
            {"REVISION": release, "HTTPHOST": host_url, "URLPATH": url_path},
        )
        ET.SubElement(
            release_node,
            "IMAGE",
            {
                "SUBID": "0",
                "LENGTH": str(info.size),
                "CRC": f"0x{info.crc32:08X}",
                "FILENAME": filename,
            },
        )
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root) + b"\n"


def resolve_models(info: StuInfo, device_id: str | None,
                   product_name: str | None) -> tuple[DeviceModel, ...]:
    if device_id:
        try:
            numeric_id = int(device_id, 0)
        except ValueError as exc:
            raise UserError(f"invalid device ID: {device_id}") from exc
        if not (0 <= numeric_id <= 0xFFFF):
            raise UserError("device ID must fit in 16 bits")
        normalized = f"0x{numeric_id:04X}"
        known = next(
            (model for model in DEVICE_MODELS if model.device_id == normalized), None
        )
        if known:
            if product_name:
                known = DeviceModel(
                    known.device_id, known.module, known.codename,
                    product_name, product_name, known.default_for_target,
                )
            return (known,)
        if not product_name:
            raise UserError(
                f"unknown device ID {normalized}; also pass --product-name"
            )
        return (DeviceModel(normalized, "custom", "custom", product_name),)

    targets = info.targets()
    if not targets:
        raise UserError(
            "STU revisions contain no @module/codename target; pass --device-id"
        )
    selected: list[DeviceModel] = []
    for model in DEVICE_MODELS:
        direct_match = model.target in targets
        lisa_match = (
            ("scm", "lisa") in targets
            and model.device_id in LISA_SCM_DEVICE_IDS
        )
        if model.default_for_target and (direct_match or lisa_match) and model not in selected:
            selected.append(model)
    models = tuple(selected)
    unresolved = [
        f"{module}/{codename}" for module, codename in targets
        if not any(model.target == (module, codename) for model in models)
        and (module, codename) != ("scm", "lisa")
    ]
    if unresolved:
        raise UserError(
            "no default device ID is known for STU target(s): "
            + ", ".join(unresolved)
            + "; pass --device-id"
        )
    if product_name:
        if len(models) != 1:
            raise UserError(
                "--product-name can override only a single index entry; "
                "also pass --device-id"
            )
        model = models[0]
        models = (DeviceModel(
            model.device_id, model.module, model.codename,
            product_name, product_name, model.default_for_target,
        ),)
    return models


def print_device_models() -> None:
    print(f"{'ID':8s} {'Module':6s} {'Codename':12s} Product")
    for model in DEVICE_MODELS:
        suffix = " [developer keys]" if not model.default_for_target else ""
        print(
            f"{model.device_id:8s} {model.module:6s} {model.codename:12s} "
            f"{model.product_name}{suffix}"
        )


class UpdateServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], package: Path, index: bytes,
                 base_path: str, verbose: bool):
        super().__init__(address, UpdateRequestHandler)
        self.package = package
        self.index = index
        self.base_path = base_path
        self.verbose = verbose
        self.transfer_started = threading.Event()
        self.transfer_complete = threading.Event()
        self.bytes_sent = 0


class UpdateRequestHandler(BaseHTTPRequestHandler):
    server: UpdateServer

    def do_HEAD(self) -> None:
        self._serve(send_body=False)

    def do_GET(self) -> None:
        self._serve(send_body=True)

    def _serve(self, send_body: bool) -> None:
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        index_path = f"/{self.server.base_path}/index.xml"
        package_path = f"/{self.server.base_path}/{self.server.package.name}"

        if path == index_path:
            self.send_response(200)
            self.send_header("Content-Type", "application/xml")
            self.send_header("Content-Length", str(len(self.server.index)))
            self.end_headers()
            if send_body:
                self.wfile.write(self.server.index)
            return
        if path != package_path:
            self.send_error(404)
            return

        size = self.server.package.stat().st_size
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.end_headers()
        if not send_body:
            return

        self.server.transfer_started.set()
        sent = 0
        try:
            with self.server.package.open("rb") as stream:
                while True:
                    chunk = stream.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    sent += len(chunk)
                    self.server.bytes_sent = sent
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            return
        if sent == size:
            self.server.transfer_complete.set()

    def log_message(self, fmt: str, *args: object) -> None:
        if self.server.verbose:
            print(f"  HTTP {self.client_address[0]}: {fmt % args}")


def api_request(device: str, port: int, method: str, path: str,
                body: bytes | None = None, timeout: float = 10.0) -> tuple[int, bytes]:
    headers = {"Accept": "application/xml"}
    if body is not None:
        headers["Content-Type"] = "application/xml"
    connection = http.client.HTTPConnection(device, port, timeout=timeout)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def xml_summary(body: bytes) -> str:
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return body.decode("utf-8", "replace").strip()[:300]
    values = list(root.attrib.items())
    for child in root.iter():
        if child is root:
            continue
        values.extend(child.attrib.items())
        if child.text and child.text.strip():
            values.append((child.tag, child.text.strip()))
    details = ", ".join(f"{key}={value}" for key, value in values)
    return f"{root.tag}: {details}" if details else root.tag


def xml_reports_failure(body: bytes) -> bool:
    """Recognize explicit failures without mistaking *_ERROR_NONE for one."""
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        text = body.decode("utf-8", "replace").upper()
        return "FAILED" in text or "FAILURE" in text

    fields: list[tuple[str, str]] = []
    for node in root.iter():
        fields.extend((key.lower(), value.strip()) for key, value in node.attrib.items())
        if node.text and node.text.strip():
            fields.append((node.tag.lower(), node.text.strip()))

    harmless = {"", "0", "NONE", "NO_ERROR", "SW_UPDATE_ERROR_NONE"}
    for key, value in fields:
        upper = value.upper()
        if "FAIL" in upper:
            return True
        if ("error" in key or "failure" in key) and upper not in harmless:
            return True
    return False


def monitor(device: str, api_port: int, server: UpdateServer | None,
            timeout: float, interval: float) -> None:
    deadline = time.monotonic() + timeout
    last_status: str | None = None
    offline_after_transfer = 0
    announced_transfer = False
    observed_active = False

    while time.monotonic() < deadline:
        if server and server.transfer_started.is_set() and not announced_transfer:
            print("Device is downloading the STU package.")
            announced_transfer = True
        if server and server.transfer_complete.is_set() and server.bytes_sent == server.package.stat().st_size:
            transfer = "package transfer complete"
        elif server:
            transfer = f"served {server.bytes_sent:,}/{server.package.stat().st_size:,} bytes"
        else:
            transfer = "external update server"

        try:
            status, body = api_request(device, api_port, "GET", "/swUpdateQuery")
            if status != 200:
                raise OSError(f"HTTP {status}")
            summary = xml_summary(body)
            offline_after_transfer = 0
            if summary != last_status:
                print(f"Update status: {summary} ({transfer})")
                last_status = summary
            upper = summary.upper()
            if any(state in upper for state in ("DOWNLOADING", "INSTALLING", "UPDATING")):
                observed_active = True
            if "COMPLETED" in upper and (not server or server.transfer_complete.is_set()):
                print("The device reports that the update completed.")
                return
            if xml_reports_failure(body):
                raise UserError(f"device reported an update failure: {summary}")
        except (TimeoutError, OSError, http.client.HTTPException):
            delivered = server.transfer_complete.is_set() if server else observed_active
            if delivered:
                offline_after_transfer += 1
                if offline_after_transfer >= 2:
                    if server:
                        print(
                            "The full package was delivered and the device is now "
                            "offline, consistent with installation/reboot."
                        )
                    else:
                        print(
                            "The update became active and the device is now offline, "
                            "consistent with installation/reboot."
                        )
                    return
        time.sleep(interval)

    if not server:
        raise UserError(
            "the device did not report completion or go offline after starting "
            "the externally served update"
        )
    if not server.transfer_started.is_set():
        raise UserError("timed out before the device requested the STU package")
    if not server.transfer_complete.is_set():
        raise UserError(
            f"timed out after serving {server.bytes_sent:,} of "
            f"{server.package.stat().st_size:,} package bytes"
        )
    raise UserError(
        "the package was delivered, but the device did not report completion "
        "or go offline before the timeout"
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install a .stu using the stock SoundTouch network updater",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("device", nargs="?", help="device IP address or hostname")
    parser.add_argument(
        "file", nargs="?", type=Path,
        help="local .stu package (required unless --update-server is used)",
    )
    parser.add_argument("--list-devices", action="store_true",
                        help="list known update IDs, codenames, and product names")
    parser.add_argument("-y", "--yes", action="store_true",
                        help="do not ask for confirmation")
    parser.add_argument("--api-port", type=int, default=API_PORT,
                        help=f"device update API port (default: {API_PORT})")
    parser.add_argument("--bind-address", default="0.0.0.0",
                        help="local HTTP bind address (default: all IPv4 addresses)")
    parser.add_argument("--advertise-address",
                        help="local address advertised to the device (default: infer it)")
    parser.add_argument("--serve-port", type=int, default=DEFAULT_SERVE_PORT,
                        help=f"local HTTP port; use 0 for automatic (default: {DEFAULT_SERVE_PORT})")
    parser.add_argument(
        "--update-server", "--external-index-url", dest="external_index_url",
        metavar="INDEX_URL",
        help="use an existing externally hosted index.xml URL instead of "
             "running a local HTTP server",
    )
    parser.add_argument("--release",
                        help="index release revision (default: read it from the STU)")
    parser.add_argument("--device-id",
                        help="override the index device ID (default: infer all STU targets)")
    parser.add_argument("--hardware-revision", default="00.01.00",
                        help="index hardware revision (default: 00.01.00)")
    parser.add_argument("--product-name",
                        help="override the product name for a single --device-id")
    parser.add_argument("--timeout", type=float, default=600.0,
                        help="overall update-monitor timeout in seconds (default: 600)")
    parser.add_argument("--poll-interval", type=float, default=2.0,
                        help="status polling interval in seconds (default: 2)")
    parser.add_argument("--verbose-http", action="store_true",
                        help="log requests made to the local HTTP server")
    return parser.parse_args()


def run() -> None:
    args = parse_args()
    if args.list_devices:
        print_device_models()
        return
    if not args.device:
        raise UserError("DEVICE is required unless --list-devices is used")
    if not (1 <= args.api_port <= 65535):
        raise UserError("--api-port must be between 1 and 65535")
    if args.timeout <= 0 or args.poll_interval <= 0:
        raise UserError("timeouts and polling intervals must be positive")

    package: Path | None = None
    info: StuInfo | None = None
    release: str | None = None
    models: tuple[DeviceModel, ...] = ()
    if args.external_index_url:
        if args.file is not None:
            raise UserError(
                "do not specify FILE with --update-server; the external index "
                "selects and describes the hosted STU package"
            )
        if args.release or args.device_id or args.product_name:
            raise UserError(
                "--release, --device-id, and --product-name apply only to a "
                "locally generated index"
            )
        parsed_url = urllib.parse.urlsplit(args.external_index_url)
        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            raise UserError("--update-server must be an absolute HTTP(S) index URL")
        if not parsed_url.path or parsed_url.path.endswith("/"):
            args.external_index_url = urllib.parse.urlunsplit(
                parsed_url._replace(path=parsed_url.path + "index.xml")
            )
    else:
        if args.file is None:
            raise UserError("FILE is required when no --update-server is specified")
        if not (0 <= args.serve_port <= 65535):
            raise UserError("--serve-port must be between 0 and 65535")
        package = args.file.resolve()
        if not package.is_file():
            raise UserError(f"package not found: {package}")
        if (package.name in ("index.xml", "", ".", "..")
                or not re.fullmatch(r"[A-Za-z0-9_.+-]+", package.name)):
            raise UserError(
                "package filename may contain only letters, digits, '.', '_', '+', and '-'"
            )

        print(f"Validating {package} ...")
        info = inspect_stu(package)
        release = args.release or info.release()
        if not release:
            raise UserError("could not infer a release revision; pass --release")
        print(
            f"Valid STU: {info.size:,} bytes, CRC 0x{info.crc32:08X}, "
            f"release {release}"
        )
        for section in info.sections:
            print(f"  {section.name:28s} {section.size:>12,} bytes  {section.revision}")

        models = resolve_models(info, args.device_id, args.product_name)
        print("Index targets:")
        for model in models:
            print(
                f"  {model.device_id}  {model.module}/{model.codename:12s}  "
                f"{model.product_name_for_index}"
            )

    try:
        status, body = api_request(args.device, args.api_port, "GET", "/swUpdateQuery")
    except (OSError, http.client.HTTPException) as exc:
        raise UserError(
            f"cannot reach the update API at http://{args.device}:{args.api_port}: {exc}"
        ) from exc
    if status != 200:
        raise UserError(
            f"update API probe returned HTTP {status}: "
            f"{body.decode('utf-8', 'replace')[:300]}"
        )
    print(f"Current device status: {xml_summary(body)}")

    server: UpdateServer | None = None
    thread: threading.Thread | None = None
    if args.external_index_url:
        index_url = args.external_index_url
    else:
        assert package is not None and info is not None and release is not None
        advertise_address = args.advertise_address or infer_advertise_address(
            args.device, args.api_port
        )
        token = f"stu-{os.getpid()}-{info.crc32:08x}"

        # Bind first so --serve-port 0 can be resolved before generating the index.
        try:
            server = UpdateServer(
                (args.bind_address, args.serve_port), package, b"", token,
                args.verbose_http,
            )
        except OSError as exc:
            raise UserError(
                f"cannot start local HTTP server on {args.bind_address}:"
                f"{args.serve_port}: {exc}; choose another --serve-port"
            ) from exc

        actual_port = int(server.server_address[1])
        url_host = (
            f"[{advertise_address}]" if ":" in advertise_address else advertise_address
        )
        host_url = f"http://{url_host}:{actual_port}"
        server.index = build_index(
            info, release, host_url, token, package.name, models,
            args.hardware_revision,
        )
        index_url = f"{host_url}/{token}/index.xml"

    print()
    print(f"Device:  http://{args.device}:{args.api_port}")
    print(f"Index:   {index_url}")
    print("Starting this update writes NAND and normally reboots the device.")
    print("Do not interrupt power while it is installing.")
    if not args.yes:
        if not sys.stdin.isatty():
            if server:
                server.server_close()
            raise UserError("refusing to start without confirmation; pass --yes")
        if input("Continue? [y/N] ").strip().lower() not in ("y", "yes"):
            if server:
                server.server_close()
            print("Aborted.")
            return

    if server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
    try:
        request = ET.tostring(
            ET.Element("swUpdateStart", {"indexUrl": index_url, "force": "true"})
        )
        status, body = api_request(
            args.device, args.api_port, "POST", "/swUpdateStart", request
        )
        if status not in (200, 202, 204):
            raise UserError(
                f"device rejected swUpdateStart with HTTP {status}: "
                f"{body.decode('utf-8', 'replace')[:500]}"
            )
        if body and xml_reports_failure(body):
            raise UserError(
                f"device rejected swUpdateStart: {xml_summary(body)}"
            )
        print(f"Update request accepted: {xml_summary(body) if body else f'HTTP {status}'}")
        monitor(
            args.device, args.api_port, server, args.timeout, args.poll_interval
        )
    finally:
        if server:
            server.shutdown()
            server.server_close()
        if thread:
            thread.join(timeout=2)


def main() -> None:
    try:
        run()
    except KeyboardInterrupt:
        print("\nInterrupted; no abort request was sent to the device.", file=sys.stderr)
        raise SystemExit(130)
    except UserError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
