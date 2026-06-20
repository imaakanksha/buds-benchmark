# 🚀 Getting Started

A step-by-step guide to using buds-benchmark for finding your perfect earbuds.

## Installation

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Setup

```bash
# Clone the repository
git clone https://github.com/imaakanksha/buds-benchmark.git
cd buds-benchmark

# Install dependencies
pip install -r requirements.txt
```

That's it. No database setup, no API keys, no Docker. Everything runs locally.

---

## Quick Start (3 commands)

### 1. See what's in the database

```bash
python cli.py list
```

This shows all earbuds with their prices, ANC depth, and battery life.

### 2. Get recommendations for your phone

```bash
# For Samsung phone, budget ₹4,000
python cli.py recommend --budget 4000 --phone samsung

# For iPhone, budget ₹3,000
python cli.py recommend --budget 3000 --phone iphone

# For OnePlus, budget ₹5,000
python cli.py recommend --budget 5000 --phone oneplus
```

### 3. Compare two specific models

```bash
python cli.py compare cmf-buds-pro-2 realme-buds-t500-pro --phone samsung
```

---

## Using Profiles

Profiles change how parameters are weighted. Different people care about different things.

### Available Profiles

| Profile | Best For | Key Emphasis |
|---------|----------|-------------|
| `balanced` | General use | Equal weight on everything |
| `samsung-user` | Samsung phone owners | LDAC codec, call quality, app quality |
| `audiophile` | Music lovers | Sound hardware, sound on phone |
| `commuter` | Daily commuters | ANC, battery, IP rating, fast charging |
| `budget-hunter` | Price-conscious | Maximum value per rupee |

### Using a profile

```bash
# Audiophile under ₹4,000
python cli.py recommend --budget 4000 --profile audiophile

# Samsung user under ₹4,000
python cli.py recommend --budget 4000 --phone samsung --profile samsung-user

# Budget hunter under ₹3,000
python cli.py recommend --budget 3000 --profile budget-hunter
```

### Creating your own profile

1. Copy any existing profile from `profiles/`
2. Adjust the weights (higher = more important, default = 1.0)
3. Save as `profiles/my-profile.yaml`

```yaml
name: my-custom-profile
description: My personal priorities
phone: samsung
budget: 4000

weights:
  anc: 2.0              # ANC is very important to me
  sound_hardware: 1.5
  sound_on_phone: 2.0   # I care about what I actually hear
  battery: 1.0
  bluetooth: 0.5         # Don't care much about BT version
  ip_rating: 1.5         # I workout
  mic_quality: 1.0
  app_quality: 0.5
  fast_charging: 1.5     # Need quick top-ups
  gaming: 0.3            # Don't game
  build_design: 1.0
  freshness: 0.5
  price_value: 1.0
```

```bash
python cli.py recommend --budget 4000 --profile my-custom-profile
```

---

## Generating Reports

Create full markdown comparison reports you can share or publish:

```bash
# Generate to file
python cli.py report --budget 4000 --phone samsung --output my-report.md

# Print to terminal
python cli.py report --budget 4000 --phone samsung
```

---

## Understanding the Output

### What the scores mean

Each product is scored 0-10 on 13 parameters:

| Score | Meaning |
|-------|---------|
| 9-10 | Best in class |
| 7-8 | Very good |
| 5-6 | Average / acceptable |
| 3-4 | Below average |
| 0-2 | Poor / missing feature |

### What "Codec on Phone" means

This is a critical column. It shows what audio codec will ACTUALLY activate on your phone:

- **LDAC ✅** = Hi-Res audio works on your phone (990kbps)
- **AAC** = Standard quality (256kbps) — the earbud's Hi-Res codec doesn't work on your phone
- **SBC** = Basic quality — fallback codec

> **Key insight:** If an earbud advertises "LHDC 5.0" but you have a Samsung phone, you'll get AAC. Only LDAC works on Samsung. See [research/codec-compatibility-matrix.md](research/codec-compatibility-matrix.md).

---

## Adding a New Earbud

It's just one YAML file. See [CONTRIBUTING.md](CONTRIBUTING.md) for the template.

```bash
# 1. Create the file
touch data/products/my-new-earbud.yaml

# 2. Fill in the specs (copy template from CONTRIBUTING.md)

# 3. Verify it works
python cli.py list
python -m pytest tests/
```

---

## Key Concepts

### ANC vs ENC

| | ANC (Active Noise Cancellation) | ENC (Environmental Noise Cancellation) |
|---|---|---|
| **What it does** | Blocks noise FOR YOU (what you hear) | Cleans YOUR VOICE for the caller |
| **Who benefits** | You, the listener | The person on the other end of the call |
| **Technology** | Anti-phase sound waves via microphones | AI noise filtering on outgoing audio |
| **dB rating** | Higher = more noise blocked (55dB is excellent) | Not rated in dB |

> Budget brands often advertise "ENC" to imply noise cancellation. But ENC only helps call quality — it doesn't block ambient noise for your ears. Only ANC does that.

### Dual vs Single Drivers

| | Dual Driver | Single Driver |
|---|---|---|
| **Setup** | Separate bass + treble drivers | One driver handles everything |
| **Advantage** | Better frequency separation, cleaner mids | Simpler, lighter, cheaper |
| **Under ₹4K** | CMF Buds Pro 2, Realme Buds Air 8 | All others |

### Bluetooth Versions

| Version | Real-World Impact |
|---------|------------------|
| **6.1** | Newest. Better energy efficiency. No audible difference vs 5.4 today |
| **5.4** | Standard. Stable, fast connection |
| **5.3** | Slightly older. Still perfectly fine |

> BT version affects connection stability and power consumption, NOT sound quality. Sound quality depends on codec (LDAC > AAC > SBC).

---

## Buying Tips for India

### Where to buy

| Platform | Best For | Notes |
|----------|----------|-------|
| **Flipkart** | Most earbuds | Often has launch-day deals, bank offers |
| **Amazon** | Wide selection | Check seller rating for genuine products |
| **Croma** | In-store testing | Can try before buying, reliable warranty |
| **Brand websites** | Launch offers | realme.com, oneplus.in, nothing.tech |

### Where NOT to buy earbuds

| Platform | Why |
|----------|-----|
| Quick commerce (Blinkit, Zepto, Instamart) | Limited selection, mostly generic boAt/Noise. Won't have specific models like CMF Buds Pro 2 |
| Unknown sellers on Amazon | Risk of refurbished/fake products. Check for "Sold by [Brand]" |

### Price tips

- **MRP ≠ selling price.** MRP is inflated. Always check actual selling price.
- **Bank offers** on Flipkart/Amazon can save ₹200-500 extra.
- **Sale seasons** (Big Billion Days, Great Indian Festival) offer 10-30% off.
- **New launches** are often priced aggressively for the first 2-4 weeks.
