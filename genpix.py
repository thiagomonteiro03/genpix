#!/usr/bin/env python3

import sys
import os
import subprocess


# ─── Helper functions ────────────────────────────────────────────────────────

def get_clipboard() -> str:
    """Reads clipboard content in a cross-platform way."""
    # Try pyperclip first
    try:
        import pyperclip
        text = pyperclip.paste()
        if text:
            return text.strip()
    except ImportError:
        pass

    # macOS fallback
    if sys.platform == "darwin":
        try:
            return subprocess.check_output(["pbpaste"]).decode("utf-8").strip()
        except Exception:
            pass

    # Linux fallback (xclip or xsel)
    if sys.platform.startswith("linux"):
        for cmd in [["xclip", "-selection", "clipboard", "-o"],
                    ["xsel", "--clipboard", "--output"]]:
            try:
                return subprocess.check_output(cmd).decode("utf-8").strip()
            except Exception:
                continue

    return ""


def print_qr_terminal(data: str):
    """Displays the QR Code directly in the terminal using unicode blocks."""
    try:
        import qrcode
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=1,
            border=2,
        )
        qr.add_data(data)
        qr.make(fit=True)
        qr.print_tty()           # uses █ and spaces in the terminal
    except ImportError:
        print("[ERROR] Library 'qrcode' not found.")
        print("        Run: pip install qrcode[pil]")
        sys.exit(1)


def save_qr_image(data: str, ttl: int = 30):
    """Saves the QR Code as a PNG file and optionally auto-deletes it after ttl seconds."""
    try:
        import qrcode
        from PIL import Image
        import threading
        from datetime import datetime

        # Save to ~/.genpix/ with a timestamp in the filename
        save_dir = os.path.expanduser("~/.genpix")
        os.makedirs(save_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(save_dir, f"pix_{timestamp}.png")

        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        img.save(output_path)
        print(f"✅  QR Code saved to: {output_path}")

        # Try to open automatically
        _open_image(output_path)

        # Schedule auto-delete if ttl > 0
        if ttl > 0:
            print(f"🗑   Auto-deleting in {ttl} seconds...")
            def _delete():
                import time
                time.sleep(ttl)
                try:
                    os.remove(output_path)
                    print(f"\n🗑   Deleted: {output_path}")
                except FileNotFoundError:
                    pass
            threading.Thread(target=_delete, daemon=True).start()
            import time
            time.sleep(ttl + 0.5)  # keep process alive until deletion

    except ImportError as e:
        print(f"[ERROR] Missing dependency: {e}")
        print("        Run: pip install qrcode[pil] Pillow")
        sys.exit(1)


def clean_qr_images():
    """Lists and deletes all saved QR Code images from ~/.genpix/."""
    save_dir = os.path.expanduser("~/.genpix")
    if not os.path.exists(save_dir):
        print("No saved QR Code images found.")
        return

    files = [f for f in os.listdir(save_dir) if f.endswith(".png")]
    if not files:
        print("No saved QR Code images found.")
        return

    print(f"Found {len(files)} file(s) in {save_dir}:")
    for f in files:
        print(f"  - {f}")

    resp = input("\nDelete all? [y/N] ").strip().lower()
    if resp in ("y", "yes"):
        for f in files:
            os.remove(os.path.join(save_dir, f))
        print(f"✅  {len(files)} file(s) deleted.")
    else:
        print("Cancelled.")


def _open_image(path: str):
    """Opens the image with the system's default viewer."""
    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", path])
        elif sys.platform.startswith("linux"):
            subprocess.Popen(["xdg-open", path])
        elif sys.platform == "win32":
            os.startfile(path)
    except Exception:
        pass  # If it can't be opened, that's fine — the file has already been saved


def validate_pix(payload: str) -> bool:
    """Basic validation: PIX payload starts with '00020126' (EMV) or is a PIX URL."""
    payload = payload.strip()
    if payload.startswith("00020126"):
        return True
    if payload.lower().startswith("pix://") or "pix." in payload.lower():
        return True
    # Accept anything with reasonable length (some banks use proprietary formats)
    if len(payload) > 10:
        return True
    return False


def print_help():
    print("genpix — PIX QR Code generator\n")
    print("Usage:")
    print("  genpix              reads from clipboard")
    print("  genpix <payload>    uses the text passed as argument")
    print("  genpix -s           saves the QR as a PNG")
    print("  genpix -s --ttl 60  saves and auto-deletes after 60 seconds")
    print("  genpix -s --ttl 0   saves without auto-deleting")
    print("  genpix --clean      deletes all saved QR Code images")
    print("  genpix -h           show this help")
    print("\nFor full documentation, see: https://github.com/thiagomonteiro/genpix")


# ─── Main ────────────────────────────────────────────────────────────────────

def main():
    args = sys.argv[1:]
    save_image = False
    ttl = 30
    payload = ""

    # Simple arg parsing
    if "-h" in args or "--help" in args:
        print_help()
        sys.exit(0)

    if "--clean" in args:
        clean_qr_images()
        sys.exit(0)

    if "-s" in args:
        save_image = True
        args = [a for a in args if a != "-s"]

    if "--ttl" in args:
        idx = args.index("--ttl")
        try:
            ttl = int(args[idx + 1])
            args = args[:idx] + args[idx + 2:]
        except (IndexError, ValueError):
            print("[ERROR] --ttl requires a numeric value (e.g. --ttl 60)")
            sys.exit(1)

    # Payload can come as argument or from clipboard
    if args:
        payload = " ".join(args).strip()
    else:
        print("📋  Reading PIX payload from clipboard...")
        payload = get_clipboard()

    # Validation
    if not payload:
        print("[ERROR] Clipboard is empty. Copy the PIX code and try again.")
        print("        Or pass it as argument: genpix <payload>")
        sys.exit(1)

    if not validate_pix(payload):
        print("[WARNING] Content does not appear to be a valid PIX payload.")
        print(f"          Content: {payload[:80]}...")
        resp = input("          Generate anyway? [y/N] ").strip().lower()
        if resp not in ("y", "yes"):
            sys.exit(0)

    print(f"\n🔑  Payload: {payload[:60]}{'...' if len(payload) > 60 else ''}")
    print(f"📏  Length: {len(payload)} characters\n")

    # Always generate QR in terminal
    print_qr_terminal(payload)

    # Save image if -s flag was passed
    if save_image:
        save_qr_image(payload, ttl=ttl)


if __name__ == "__main__":
    main()
