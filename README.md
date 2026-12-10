# Screen Price Bot 🚀

**Advanced Screen-Reading Auto-Clicker Bot for Android**

Yeh bot Android phone ke screen se price read karta hai (OCR) aur aapke set kiye hue Buy / Sell targets ke hisaab se automatically button tap karta hai.

### Features (Best Version)

- ✅ Continuous screen monitoring via ADB
- ✅ High-accuracy OCR with preprocessing (zoom + threshold + invert option)
- ✅ Buy / Sell target based auto-click
- ✅ **State Lock** — ek baar Buy hone ke baad dubara Buy nahi karega jab tak Sell na ho
- ✅ Confirm dialog support (extra tap after Buy/Sell)
- ✅ File + Console logging with timestamps
- ✅ Dry-run mode (testing ke liye actual tap nahi hota)
- ✅ Price sanity check
- ✅ Configurable cooldown, poll interval, invert image etc.

---

## Quick Start

### 1. Prerequisites

- Android phone with **USB Debugging** enabled
- ADB installed on computer
- Tesseract OCR installed
- Python 3.10+

### 2. Setup

```bash
git clone https://github.com/rchaurasiya1075/screen-price-bot.git
cd screen-price-bot
python -m venv venv

# Windows
venv\Scripts\activate
# Linux / Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Config

```bash
cp config.example.json config.json
```

Ab `config.json` edit karein:

- `buy_target` / `sell_target`
- `price_box` → `[x1, y1, x2, y2]`
- `buy_btn` / `sell_btn` → `[x, y]`
- Confirm buttons (optional)
- `dry_run: true` pehle testing ke liye

### 4. Run

```bash
python bot.py
```

---

## How to get Coordinates

1. Phone mein **Developer Options → Pointer Location** ON karein
2. Screen par finger rakh ke exact X,Y note karein
3. Price area ke liye top-left aur bottom-right corners

---

## Important Notes

- Pehle **dry_run: true** se test karein
- Live trading se pehle demo account / low amount se verify karein
- Dark theme ho to `invert_image: true` rakhein
- Latency hoti hai — high-frequency trading ke liye suitable nahi

---

Made with ❤️ for automation lovers
