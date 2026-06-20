# Scoring Methodology

> Full transparency on how buds-benchmark scores every earbud.

## Principles

1. **Objective over subjective.** Scores are based on measurable specs, not opinions.
2. **Transparent.** Every scoring function has documented rules. No black boxes.
3. **Auditable.** Anyone can verify why a product scored what it did.
4. **Bias-aware.** We acknowledge and document where subjective judgment enters.

## The 13 Parameters

### 1. ANC Strength
- **Input:** ANC depth in decibels (dB)
- **Formula:** `score = min(10, depth_db / 5.5)`
- **Scale:** 55dB = 10, 50dB = 9.1, 46dB = 8.4, 32dB = 5.8, 0dB = 0

### 2. Sound Quality (Hardware)
- **Input:** Driver type (single/dual), driver size, codec availability
- **Rules:**
  - Dual driver = 9.0 base
  - Single driver ≥12mm = 7.5
  - Single driver ≥10mm = 6.0
  - Single driver ≥8mm = 5.0
  - Hi-Res codec (LDAC/LHDC/aptX HD) = +1.0 bonus

### 3. Sound Quality (On Phone)
- **Input:** Driver hardware + what codec ACTUALLY activates on the user's phone
- **Why this matters:** A ₹4,000 earbud with LHDC 5.0 sounds identical to a ₹2,000 one on a Samsung phone — both fall back to AAC. Only LDAC works on Samsung.
- **Rules:**
  - Dual driver base = 8.5, Single ≥12mm = 7.0
  - Active Hi-Res codec (LDAC/LHDC working) = +1.5
  - AAC fallback = +0.5

### 4. Battery Life
- **Input:** Total hours (earbuds + case)
- **Scale:** 120h = 10, 55-100h = 7.5-10 (linear), 40-55h = 5.5-7.5 (linear)

### 5. Bluetooth Version
- **Scale:** 6.1 = 10, 5.4 = 8, 5.3 = 7, 5.2 = 6

### 6. IP Rating
- **Scale:** IP55+ = 10, IP54 = 8, IPX4/5 = 6, IPX2 = 4

### 7. Mic/Call Quality
- **Input:** Total microphone count
- **Scale:** 6-mic = 10, 4-mic = 7, 3-mic = 6, 2-mic = 5

### 8. App Quality
- **Input:** Brand (proxy for companion app feature depth)
- **This is subjective.** We curate scores based on: EQ bands, ANC customization, firmware updates, find-my-earbuds, gesture customization.
- **Scores:** Nothing X = 10, Sony = 9, Samsung = 8.5, Realme/OnePlus/JBL = 8, boAt = 6

### 9. Fast Charging
- **Input:** Minutes charged → hours of playback gained
- **Formula:** `efficiency = hours_gained / minutes`
- **Scale:** efficiency ≥ 1.0 = 10, ≥ 0.5 = 8, ≥ 0.3 = 6, else 4, none = 3

### 10. Gaming/Low Latency
- **Input:** Latency spec from product tags/features
- **Scale:** 40-45ms = 10, 60ms = 8, unspecified = 5

### 11. Build & Design
- **Input:** Brand (proxy for industrial design quality) + wear detection bonus
- **This is subjective.** Based on materials, finish quality, and design reputation.

### 12. Freshness
- **Input:** Launch date
- **Scale:** 2026 (recent month) = 10, 2026 (early) = 9, 2025 = 7, 2024 = 6

### 13. Price Value
- **Input:** Best available price in INR
- **Scale:** ≤₹1,500 = 10, ≤₹2,000 = 9.5, ≤₹3,000 = 8, ≤₹4,000 = 6

## User Profile Weights

Raw scores are multiplied by profile weights. A weight of 2.0 means that parameter counts double.

| Profile | Key Weights (>1.0) |
|---------|-------------------|
| balanced | All 1.0 |
| samsung-user | sound_on_phone: 2.0, mic: 1.5, app: 1.5 |
| budget-hunter | price_value: 2.5, battery: 1.2 |
| audiophile | sound_hardware: 2.0, sound_on_phone: 2.0 |
| commuter | anc: 2.0, battery: 1.5, ip: 1.5, mic: 1.5, fast_charge: 1.5 |

## Bias Acknowledgment

Parameters 8 (App Quality) and 11 (Build/Design) use **curated brand-level scores** rather than per-product measurements. This introduces subjective bias.

We mitigate this by:
1. Documenting the scores transparently
2. Making them easily overridable via YAML
3. Keeping their default weight at 1.0 (no amplification)

If you disagree with a brand score, you can override it in your custom profile or submit a PR with evidence.
