# QR Code Generator — Day 7

Turn text, links or Wi-Fi login details into a scannable QR code image
(PNG). The first project in this series to use a third-party library —
`qrcode` — instead of only the Python standard library.

## Features

- Encode any text or link into a QR code PNG
- Wi-Fi QR codes: scan with a phone camera to join the network, no typing
- Choose the error-correction level (L / M / Q / H) — higher levels survive
  damage and poor printing
- Control the image size (`--box-size`) and quiet-zone border (`--border`)
- Custom module and background colours
- Safe input handling: empty text and bad options are rejected with a
  clear error, never a crash

## How to run

Requires Python 3.8+ and the `qrcode` library:

```bash
pip install -r requirements.txt
python qr_generator.py "https://swiftcv.neocities.org"
```

```
QR code saved to qr_https_swiftcv_neocities_org.png (290x290 px).
Scan it with any phone camera to open it.
```

**Useful options:**

```bash
python qr_generator.py "Hello, world!" --output hello.png
python qr_generator.py "https://example.com" --error-correction H --box-size 15
python qr_generator.py --wifi-ssid "MyHomeWifi" --wifi-password "secret123"
python qr_generator.py --wifi-ssid "CafeWifi" --wifi-auth nopass
python qr_generator.py "https://example.com" --fill darkblue --back lightyellow
```

## Run the tests

```bash
pip install -r requirements.txt
python -m unittest test_qr_generator -v
```

## What you learn

- **A first third-party library** — installing with pip and reading its docs
- **Error correction** — why a QR code still scans when part of it is covered
- **Image output** — saving PNG files with Pillow
- **CLI design** — `argparse` options, sensible defaults, clear errors
- **Unit testing** — testing image output in a temp directory, without
  leaving files behind

## Project structure

```
qr_generator.py       # the app (QR building + Wi-Fi payload + CLI)
test_qr_generator.py  # 29 unit tests
requirements.txt      # qrcode[pil] — the only dependency
README.md             # this file
.gitignore            # keeps Python cache, venv and QR images out of the repo
```

Part of the [Daily AI & CS Mini Projects](https://github.com/imran-shar) series — Day 7 of 30, beginner level.
