# genpix 🔐

A free, local PIX QR Code generator that runs entirely on your machine — no internet required, no data sent anywhere.

## Motivation

When you generate a PIX QR Code on web platforms, you're sending your payment data (PIX key, full name, city, transaction amount) to a third-party server. Even if the platform is trustworthy, there's no reason to share sensitive financial data unnecessarily.

**genpix** was created to solve this: generate PIX QR Codes locally, for free, with zero data leaving your machine. You can even run it with Wi-Fi turned off.

## Features

- Reads PIX payload directly from your clipboard
- Displays the QR Code in the terminal using Unicode blocks (no GUI needed)
- Optionally saves a high-resolution PNG that opens automatically
- Auto-deletes saved PNGs after a configurable time (default: 30s)
- Manual cleanup command to wipe all saved QR images
- Works on macOS, Linux, and Windows
- Accepts input from clipboard or as a command-line argument

## Requirements

- Python 3.7+
- pip

## Installation

**1. Install dependencies:**

```bash
pip3 install qrcode[pil] pyperclip Pillow
```

**2. Make the command globally available (macOS/Linux):**

```bash
sudo cp genpix.py /usr/local/bin/genpix
sudo chmod +x /usr/local/bin/genpix
```

> On Windows, add the script folder to your PATH or create a `.bat` alias.

## Usage

**Basic — display QR in terminal:**

```bash
# Copy your PIX code first (Ctrl+C / Cmd+C), then:
genpix
```

**Save as PNG (opens automatically):**

```bash
genpix -s
```

**Save PNG with custom auto-delete timer:**

```bash
genpix -s --ttl 60   # deletes after 60 seconds
genpix -s --ttl 0    # saves without deleting
```

**Pass payload directly as argument:**

```bash
genpix "00020126..."
```

**Delete all saved QR images:**

```bash
genpix --clean
```

Images are saved to `~/.genpix/` with a timestamp in the filename (e.g., `pix_20260421_143022.png`).

## Privacy

- No network connections are made at any time
- All processing happens in memory on your machine
- The PIX payload never leaves your computer
- You can verify this by running with Wi-Fi disabled — it works perfectly

## License

MIT — see [LICENSE](LICENSE)
