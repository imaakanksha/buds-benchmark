<h1 align="center">🎧 buds-benchmark</h1>
<p align="center">
  <strong>Data-driven TWS earbuds comparison & recommendation framework for India</strong>
</p>
<p align="center">
  <img src="https://img.shields.io/badge/python-3.11+-blue?style=flat-square&logo=python" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/products-10-orange?style=flat-square" alt="10 Products">
  <img src="https://img.shields.io/badge/last%20updated-June%202026-brightgreen?style=flat-square" alt="Last Updated">
</p>

---

## 🔍 The Problem

Buying earbuds in India is broken:

- 📺 YouTube reviews are **subjective and sponsored**
- 📝 "Top 10" blog posts are **affiliate-driven rankings** with no methodology
- 🤷 Nobody tells you which **codecs actually work on YOUR phone**
- 💰 Prices listed are **MRP, not real selling prices**
- 🧠 No tool exists that lets you **input your priorities** and get a personalized answer

## 🛠️ The Solution

An open-source **scoring engine + curated database** that generates objective, phone-specific recommendations.

```bash
$ python cli.py recommend --budget 4000 --phone samsung

  🎧 Best Earbuds Under ₹4,000 for Samsung
  ┌──────┬───────────────────────────┬─────────┬───────┬───────┬─────────┬────────────────┐
  │ Rank │ Model                     │  Price  │ Score │  ANC  │ Battery │ Codec on Phone │
  ├──────┼───────────────────────────┼─────────┼───────┼───────┼─────────┼────────────────┤
  │  🥇  │ CMF Buds Pro 2            │ ₹3,799  │ 139.8 │ 50dB  │   43h   │   LDAC ✅      │
  │  🥈  │ Realme Buds Air 8         │ ₹3,599  │ 137.0 │ 55dB  │   58h   │   AAC          │
  │  🥉  │ Realme Buds T500 Pro      │ ₹2,999  │ 135.3 │ 50dB  │   56h   │   AAC          │
  └──────┴───────────────────────────┴─────────┴───────┴───────┴─────────┴────────────────┘

  🏆 Top Pick: CMF Buds Pro 2 at ₹3,799 on flipkart
```

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **📊 Structured Database** | Every earbud spec in version-controlled YAML — easy to read, diff, and contribute |
| **📱 Phone Compatibility** | Knows which codecs work on Samsung, iPhone, OnePlus, Pixel |
| **⚖️ Transparent Scoring** | 13 parameters, each scored 0-10 with documented rules |
| **👤 User Profiles** | Pre-built profiles: balanced, samsung-user, audiophile, commuter, budget-hunter |
| **⚔️ Head-to-Head** | Compare any two earbuds side-by-side with visual score bars |
| **📄 Report Generator** | Auto-generate markdown comparison reports |
| **💰 Real Prices** | Actual selling prices from Amazon, Flipkart, Croma — not MRP |

## 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/imaakanksha/buds-benchmark.git
cd buds-benchmark

# Install dependencies
pip install -r requirements.txt

# Get recommendations
python cli.py recommend --budget 4000 --phone samsung

# Compare two models
python cli.py compare cmf-buds-pro-2 realme-buds-t500-pro --phone samsung

# List all products in the database
python cli.py list

# Generate a full markdown report
python cli.py report --budget 4000 --phone samsung --output reports/samsung-under-4k.md
```

📖 **New to buds-benchmark?** See the [Getting Started Guide](GETTING_STARTED.md) for detailed usage, profile customization, and India-specific buying tips.

## 📁 Project Structure

```
buds-benchmark/
├── data/products/          # 📦 One YAML file per earbud (10 products)
├── profiles/               # 👤 User priority presets (5 profiles)
├── src/                    # 🐍 Scoring engine, recommender, report generator
├── tests/                  # ✅ pytest test suite
├── reports/                # 📄 Pre-generated comparison reports
├── research/               # 🔬 4 deep-dive analysis articles
├── cli.py                  # 🖥️ Command-line interface
├── GETTING_STARTED.md      # 📖 Detailed usage guide with buying tips
├── METHODOLOGY.md          # 📐 Scoring methodology (fully transparent)
└── CONTRIBUTING.md         # 🤝 How to add new earbuds
```

## 📐 How Scoring Works

Each product is scored **0-10 on 13 parameters:**

| # | Parameter | What It Measures |
|---|-----------|-----------------|
| 1 | ANC Strength | Noise cancellation depth (dB) |
| 2 | Sound (Hardware) | Driver type, size, codec availability |
| 3 | Sound (On Phone) | What codec ACTUALLY activates on your phone |
| 4 | Battery Life | Total hours with case |
| 5 | Bluetooth Version | Future-proofing (6.1 > 5.4 > 5.3) |
| 6 | IP Rating | Water/dust resistance |
| 7 | Mic/Call Quality | Microphone count and ENC technology |
| 8 | App Quality | Companion app feature depth |
| 9 | Fast Charging | Minutes-to-hours-gained efficiency |
| 10 | Gaming | Low-latency mode availability |
| 11 | Build & Design | Materials, weight, wear detection |
| 12 | Freshness | How recently launched |
| 13 | Price Value | Lower price = higher score |

Scores are multiplied by **user profile weights** to produce a final weighted score. Different profiles emphasize different parameters.

See [METHODOLOGY.md](METHODOLOGY.md) for the complete scoring rules, formulas, and bias audit.

## 📱 Phone Compatibility Matrix

A critical insight most comparison sites miss:

| Earbud | Codec | Samsung | iPhone | OnePlus |
|--------|-------|---------|--------|---------|
| CMF Buds Pro 2 | LDAC | ✅ Hi-Res | AAC | ✅ Hi-Res |
| Realme Buds Air 8 | LHDC 5.0 | ❌ AAC fallback | AAC | ✅ Hi-Res |
| Realme T500 Pro | LHDC 5.0 | ❌ AAC fallback | AAC | ✅ Hi-Res |
| OnePlus Nord 4 Pro | LHDC 5.0 | ❌ AAC fallback | AAC | ✅ Hi-Res |

> **LHDC doesn't work on Samsung phones.** Samsung supports LDAC (via Developer Options) but not LHDC. This means earbuds advertising "Hi-Res LHDC 5.0" will fall back to standard AAC on Samsung.

## 🤝 Contributing

**Adding a new earbud is just creating one YAML file.** See [CONTRIBUTING.md](CONTRIBUTING.md) for the template and guidelines.

```bash
# 1. Create data/products/your-earbud-name.yaml
# 2. Follow the YAML schema
# 3. Submit a PR
```

We also welcome:
- 💰 Price updates (prices change frequently)
- 📱 New phone compatibility data
- 🔬 Research articles
- 🐛 Bug reports and feature requests

## 📊 Pre-Generated Reports

Browse these reports directly on GitHub — [full index](reports/README.md):

- [Best Earbuds Under ₹4,000 for Samsung](reports/under-4000/samsung-optimized.md) — Samsung-optimized profile
- [Best Earbuds Under ₹4,000 (Balanced)](reports/under-4000/balanced.md) — equal weight on all parameters
- [Best Earbuds Under ₹2,000](reports/under-2000/budget-picks.md) — max value per rupee

## 🔬 Research Library

Deep-dive articles that explain the *why* behind the data — [full index](research/README.md):

- [Codec Compatibility: Why LHDC Doesn't Work on Samsung](research/codec-compatibility-matrix.md)
- [Headphones vs Earbuds: 14-Dimension Analysis](research/headphones-vs-earbuds.md)
- [Under ₹4,000: First-Principles Scoring with Bias Audit](research/under-4000-india-june-2026.md)
- [CMF Buds 2A vs Pro 2: Head-to-Head](research/cmf-buds-2a-vs-pro-2.md)

## 💡 Key Findings

Insights discovered during research that most comparison sites miss:

1. **LHDC doesn't work on Samsung.** Earbuds advertising "Hi-Res LHDC 5.0" fall back to AAC on Samsung phones. Only LDAC works.
2. **ANC ≠ ENC.** Budget brands advertise "ENC" to imply noise cancellation, but ENC only cleans your voice for callers — it doesn't block noise for YOU.
3. **Dual drivers are a real physics advantage.** Two specialized drivers (bass + tweeter) produce measurably better frequency separation than one general-purpose driver.
4. **BT 6.1 vs 5.4 has zero audible difference.** It's a future-proofing spec, not a sound quality improvement.
5. **Quick commerce doesn't carry specific models.** Blinkit, Zepto, and Instamart stock generic brands, not specific models like CMF Buds Pro 2.
6. **MRP is fiction.** Always check actual selling price — MRP is inflated by 30-50% on most earbuds.

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.11+ |
| Data Models | Pydantic v2 |
| CLI | Typer + Rich |
| Data Format | YAML |
| Testing | pytest |

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.

## 👩‍💻 Author

**Akanksha** — Senior SDE at Samsung SDS, specializing in Python, GenAI, and Agentic AI.

- 🌐 [akanksha.dev](https://akanksha.dev)
- 🐙 [GitHub](https://github.com/imaakanksha)
- 💼 [LinkedIn](https://linkedin.com/in/imaakanksha)

---

<p align="center">
  <em>Built because buying earbuds shouldn't require a PhD in audio engineering.</em>
</p>
