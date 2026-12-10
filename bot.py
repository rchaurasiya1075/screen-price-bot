#!/usr/bin/env python3
"""
Screen Price Bot - Best Version
ADB + OCR based Auto Buy/Sell Clicker with State Lock, Logging & Confirm Support
"""

import json
import logging
import re
import subprocess
import time
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import pytesseract


def setup_logging(log_file: str) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_screen() -> Optional[np.ndarray]:
    """Capture current phone screen via ADB."""
    try:
        proc = subprocess.run(
            ["adb", "exec-out", "screencap", "-p"],
            capture_output=True,
            check=False,
            timeout=8,
        )
        if proc.returncode != 0 or not proc.stdout:
            return None
        arr = np.frombuffer(proc.stdout, np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return img
    except Exception as e:
        logging.error(f"Screen capture failed: {e}")
        return None


def tap_screen(x: int, y: int, dry_run: bool = False) -> None:
    """Perform a tap at (x, y)."""
    if dry_run:
        logging.info(f"[DRY-RUN] Would tap at ({x}, {y})")
        return
    subprocess.run(
        ["adb", "shell", "input", "tap", str(x), str(y)],
        check=False,
        timeout=5,
    )


def extract_number(
    img: np.ndarray,
    box: list[int],
    invert: bool = False,
) -> Optional[float]:
    """Crop price region, preprocess, and extract number using Tesseract."""
    x1, y1, x2, y2 = box
    h, w = img.shape[:2]

    x1, x2 = max(0, x1), min(w, x2)
    y1, y2 = max(0, y1), min(h, y2)

    if x2 <= x1 or y2 <= y1:
        return None

    cropped = img[y1:y2, x1:x2]

    # Preprocessing for better OCR accuracy
    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)
    if invert:
        gray = cv2.bitwise_not(gray)

    # Upscale for small text
    zoomed = cv2.resize(gray, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC)

    # Adaptive thresholding works better on varied backgrounds
    thresh = cv2.adaptiveThreshold(
        zoomed, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, 8
    )

    custom_config = r"--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789."
    text = pytesseract.image_to_string(thresh, config=custom_config)

    matches = re.findall(r"\d+\.\d+|\d+", text)
    if not matches:
        return None

    try:
        return float(matches[0])
    except ValueError:
        return None


def main() -> None:
    config_path = Path("config.json")
    if not config_path.exists():
        print("ERROR: config.json not found!")
        print("Copy config.example.json to config.json and edit the values.")
        return

    cfg = load_config(str(config_path))

    # Logging
    log_file = cfg.get("log_file", "bot.log")
    setup_logging(log_file)

    # Tesseract path (Windows usually needs this)
    tesseract_cmd = cfg.get("tesseract_cmd")
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    # Core settings
    buy_target = float(cfg["buy_target"])
    sell_target = float(cfg["sell_target"])
    price_box = cfg["price_box"]
    buy_x, buy_y = cfg["buy_btn"]
    sell_x, sell_y = cfg["sell_btn"]

    confirm_btn = cfg.get("confirm_btn")  # [x, y] or null
    poll_interval = float(cfg.get("poll_interval_sec", 0.5))
    cooldown = float(cfg.get("cooldown_sec", 2.5))
    confirm_delay = float(cfg.get("confirm_delay_sec", 1.0))
    invert = bool(cfg.get("invert_image", False))
    enable_state_lock = bool(cfg.get("enable_state_lock", True))
    dry_run = bool(cfg.get("dry_run", False))
    min_price = float(cfg.get("min_valid_price", 1.0))
    max_price = float(cfg.get("max_valid_price", 100000.0))

    # State
    position_open = False   # True = bought, waiting for sell

    logging.info("=" * 55)
    logging.info("Screen Price Bot started")
    logging.info(f"Buy  <= {buy_target}  |  Sell >= {sell_target}")
    logging.info(f"State Lock : {enable_state_lock}")
    logging.info(f"Dry Run    : {dry_run}")
    logging.info("Press Ctrl+C to stop")
    logging.info("=" * 55)

    while True:
        try:
            screen = get_screen()
            if screen is None:
                logging.warning("Unable to capture screen. Check ADB connection.")
                time.sleep(poll_interval)
                continue

            price = extract_number(screen, price_box, invert=invert)

            if price is None:
                time.sleep(poll_interval)
                continue

            # Sanity check
            if not (min_price <= price <= max_price):
                logging.warning(f"Invalid price detected: {price} — skipped")
                time.sleep(poll_interval)
                continue

            logging.info(f"Detected price: {price}")

            # ---------------- BUY ----------------
            if price <= buy_target:
                if enable_state_lock and position_open:
                    logging.debug(f"BUY skipped (position already open)")
                else:
                    logging.info(f"🛒 BUY triggered at {price}")
                    tap_screen(buy_x, buy_y, dry_run=dry_run)

                    if confirm_btn and not dry_run:
                        time.sleep(confirm_delay)
                        cx, cy = confirm_btn
                        logging.info("Tapping Confirm button...")
                        tap_screen(cx, cy, dry_run=False)

                    position_open = True
                    time.sleep(cooldown)

            # ---------------- SELL ----------------
            elif price >= sell_target:
                if enable_state_lock and not position_open:
                    logging.debug(f"SELL skipped (no open position)")
                else:
                    logging.info(f"💰 SELL triggered at {price}")
                    tap_screen(sell_x, sell_y, dry_run=dry_run)

                    if confirm_btn and not dry_run:
                        time.sleep(confirm_delay)
                        cx, cy = confirm_btn
                        logging.info("Tapping Confirm button...")
                        tap_screen(cx, cy, dry_run=False)

                    position_open = False
                    time.sleep(cooldown)

            else:
                time.sleep(poll_interval)

        except KeyboardInterrupt:
            logging.info("Bot stopped by user.")
            break
        except Exception as exc:
            logging.error(f"Unexpected error: {exc}", exc_info=True)
            time.sleep(1.5)


if __name__ == "__main__":
    main()
