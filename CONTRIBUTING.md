# Contributing to buds-benchmark

Thank you for helping make earbuds comparison more transparent! 🎧

## How to Add a New Earbud

**It's just one YAML file.** Here's how:

### 1. Create the file

```bash
# Use the product name as slug (lowercase, hyphens)
touch data/products/your-earbud-name.yaml
```

### 2. Fill in the template

```yaml
id: your-earbud-name          # Must match filename
name: Your Earbud Name         # Display name
brand: BrandName
launched: "2026-01"             # YYYY-MM format
mrp: 4999                      # Maximum Retail Price in INR

audio:
  driver_type: single           # single | dual
  driver_sizes_mm: [12.4]       # List of driver sizes
  driver_material: dynamic      # e.g., titanium-coated, planar
  codecs: ["AAC", "SBC"]        # All supported codecs
  hi_res_certified: false
  spatial_audio: false

anc:
  type: hybrid                  # hybrid | feedforward | none
  depth_db: 50                  # ANC depth in decibels
  adaptive: true
  transparency_mode: true

battery:
  total_hours: 50               # Total with case
  earbud_hours: 12              # Single earbud (optional)
  fast_charge:
    minutes: 10
    hours_gained: 5
  wireless_charging: false

connectivity:
  bluetooth_version: "5.4"
  multipoint: true
  max_devices: 2

build:
  ip_rating: IP55
  weight_per_bud_g: 4.5
  wear_detection: false

microphone:
  count: 4
  enc_type: AI-ENC

compatibility:                  # What codec ACTUALLY works on each phone
  samsung:
    codec: AAC                  # LDAC, AAC, or SBC
    hi_res: false
  iphone:
    codec: AAC
    hi_res: false

prices:                         # Real selling prices (not MRP!)
  - platform: amazon
    price: 2999
  - platform: flipkart
    price: 2999

special_features:
  - Feature 1
  - Feature 2

tags:
  - relevant-tag
```

### 3. Verify your data

```bash
# Run the tests to make sure your YAML is valid
python -m pytest tests/

# Check that the product loads correctly
python cli.py list
```

### 4. Submit a Pull Request

- Title: `Add [Product Name]`
- Include the source of your specs (official website, review site)
- Include the source of your pricing (screenshot or link)

## How to Update Prices

Prices change frequently. To update:

1. Edit the `prices` section of the relevant YAML file
2. Use the **actual selling price** (not MRP) from the platform
3. Add a commit message like: `Update CMF Buds Pro 2 price on Flipkart to ₹3,599`

## How to Add a Phone Compatibility Entry

If you've tested a specific earbud on a phone brand and know which codec activates:

1. Add or update the `compatibility` section in the product YAML
2. Specify the **actual codec** that activates (not what's advertised)
3. Note: You can check active codec on Android via `Developer Options > Bluetooth Audio Codec`

## Code Contributions

For changes to the scoring engine, recommender, or CLI:

1. Fork the repo
2. Create a feature branch
3. Add tests for your changes
4. Run `python -m pytest tests/`
5. Submit a PR with a clear description

## Guidelines

- **Accuracy over speed.** Double-check specs against official sources.
- **Real prices only.** We list actual selling prices, not MRP.
- **Be specific about compatibility.** Don't guess — test or verify from reliable sources.
- **One product per YAML file.** Keep it clean.
