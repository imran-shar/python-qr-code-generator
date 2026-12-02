#!/usr/bin/env python3
"""QR Code Generator — Day 7 of the Daily AI & CS Mini Projects series.

Turn text, links or Wi-Fi details into a QR code image (PNG) using the
`qrcode` library — the first third-party library in this series.

Run it:

    pip install "qrcode[pil]"
    python qr_generator.py "https://swiftcv.neocities.org"
    python qr_generator.py "Hello, world!" --output hello.png
    python qr_generator.py --wifi-ssid "MyHomeWifi" --wifi-password "secret123"

The core logic is kept in small, pure functions (build_qr, make_wifi_payload,
...) so it can be unit-tested without writing any files.
"""

import argparse
import os
import sys

import qrcode
from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_L
from qrcode.constants import ERROR_CORRECT_M, ERROR_CORRECT_Q

ERROR_LEVELS = {
    "L": ERROR_CORRECT_L,  # ~7% of the code can be restored
    "M": ERROR_CORRECT_M,  # ~15% (default — a good all-round choice)
    "Q": ERROR_CORRECT_Q,  # ~25%
    "H": ERROR_CORRECT_H,  # ~30% (best for damaged / printed codes)
}


# ---------------------------------------------------------------------------
# Core logic (pure functions — easy to test without touching the disk)
# ---------------------------------------------------------------------------

def validate_data(data):
    """Return True if `data` is a non-empty string worth encoding."""
    return isinstance(data, str) and bool(data.strip())


def build_qr(data, error_correction="M", box_size=10, border=4,
             fill_color="black", back_color="white"):
    """Build a QR code image for `data` and return the PIL image.

    Raises ValueError for empty data, an unknown error-correction level,
    or a box size / border that is too small.
    """
    if not validate_data(data):
        raise ValueError("Nothing to encode — give some non-empty text.")
    level = error_correction.strip().upper()
    if level not in ERROR_LEVELS:
        raise ValueError(
            f"Unknown error-correction level '{error_correction}'. "
            "Use one of L, M, Q or H."
        )
    if not isinstance(box_size, int) or isinstance(box_size, bool) or box_size < 1:
        raise ValueError("box_size must be a whole number of 1 or more.")
    if not isinstance(border, int) or isinstance(border, bool) or border < 0:
        raise ValueError("border must be a whole number of 0 or more.")

    qr = qrcode.QRCode(
        error_correction=ERROR_LEVELS[level],
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    image = qr.make_image(fill_color=fill_color, back_color=back_color)
    # qrcode 8.x returns its own PilImage wrapper; unwrap it so callers
    # always get a plain PIL Image (with .size, .save, .getdata, ...).
    return image.get_image() if hasattr(image, "get_image") else image


def make_wifi_payload(ssid, password=None, auth="WPA", hidden=False):
    """Build the standard WIFI: payload phones understand when scanned.

    Example: WIFI:T:WPA;S:MyHomeWifi;P:secret123;; — with no password
    the auth becomes nopass and the P: part is left out.
    """
    if not validate_data(ssid):
        raise ValueError("Wi-Fi network name (SSID) cannot be empty.")
    auth = (auth or "WPA").strip().upper()
    if auth not in ("WPA", "WEP", "NOPASS"):
        raise ValueError("Wi-Fi auth must be WPA, WEP or nopass.")
    if password:
        payload = f"WIFI:T:{auth};S:{ssid};P:{password};"
    else:
        payload = f"WIFI:T:nopass;S:{ssid};"
    if hidden:
        payload += "H:true;"
    return payload + ";"


def default_output_name(data):
    """Suggest a safe file name for a QR code, e.g. 'qr_hello_world.png'."""
    safe = "".join(ch if ch.isalnum() else "_" for ch in data.strip().lower())
    safe = safe.strip("_") or "qr_code"
    return f"qr_{safe[:30]}.png"


def generate_qr(data, output_path=None, **options):
    """Build a QR code for `data` and save it as a PNG.

    Returns the path of the file written. `output_path` defaults to a
    name derived from the data (see default_output_name). Any extra
    keyword arguments are passed to build_qr.
    """
    if not validate_data(data):
        raise ValueError("Nothing to encode — give some non-empty text.")
    path = output_path or default_output_name(data)
    if not path.lower().endswith(".png"):
        path += ".png"
    image = build_qr(data, **options)
    image.save(path)
    return path


def qr_image_size(data, **options):
    """Return the (width, height) in pixels of the QR image for `data`."""
    return build_qr(data, **options).size


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate a QR code image (PNG) from text, a link "
                    "or Wi-Fi details."
    )
    parser.add_argument(
        "data", nargs="?",
        help="Text or link to encode (not needed with --wifi-ssid).",
    )
    parser.add_argument(
        "--output", "-o", default=None,
        help="Where to save the PNG (default: a name based on the text).",
    )
    parser.add_argument(
        "--error-correction", default="M",
        help="How much damage the code can survive: L, M (default), Q or H.",
    )
    parser.add_argument(
        "--box-size", type=int, default=10,
        help="Pixels per QR module (default: 10; bigger = larger image).",
    )
    parser.add_argument(
        "--border", type=int, default=4,
        help="Quiet-zone modules around the code (default: 4).",
    )
    parser.add_argument(
        "--fill", default="black",
        help="Colour of the QR modules (default: black).",
    )
    parser.add_argument(
        "--back", default="white",
        help="Background colour (default: white).",
    )
    parser.add_argument(
        "--wifi-ssid", default=None,
        help="Instead of text, encode Wi-Fi login details for this SSID.",
    )
    parser.add_argument(
        "--wifi-password", default=None,
        help="Wi-Fi password (use with --wifi-ssid).",
    )
    parser.add_argument(
        "--wifi-auth", default="WPA",
        help="Wi-Fi security: WPA (default), WEP or nopass.",
    )
    parser.add_argument(
        "--wifi-hidden", action="store_true",
        help="Mark the Wi-Fi network as hidden (use with --wifi-ssid).",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.wifi_ssid:
        try:
            data = make_wifi_payload(
                args.wifi_ssid, args.wifi_password,
                auth=args.wifi_auth, hidden=args.wifi_hidden,
            )
        except ValueError as exc:
            print(f"Error: {exc}")
            return 1
    else:
        data = args.data
        if not validate_data(data or ""):
            print("Error: give some text to encode, or use --wifi-ssid.")
            print("Example: python qr_generator.py \"https://example.com\"")
            return 1
    try:
        path = generate_qr(
            data, args.output,
            error_correction=args.error_correction,
            box_size=args.box_size,
            border=args.border,
            fill_color=args.fill,
            back_color=args.back,
        )
    except ValueError as exc:
        print(f"Error: {exc}")
        return 1
    size = qr_image_size(data)
    print(f"QR code saved to {path} ({size[0]}x{size[1]} px).")
    print("Scan it with any phone camera to open it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
