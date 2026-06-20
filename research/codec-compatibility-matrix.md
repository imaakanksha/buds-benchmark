# Codec Compatibility Matrix: Why Your Earbuds' Hi-Res Might Not Work

> **TL;DR:** LHDC doesn't work on Samsung phones. LDAC doesn't work on iPhones. If you buy earbuds for their "Hi-Res" codec but your phone doesn't support it, you're paying for a feature you can't use.

## The Problem

Earbud manufacturers advertise "Hi-Res Audio" support via codecs like LHDC 5.0 or LDAC. What they don't tell you is that **codec support depends on your phone**, not just your earbuds.

## The Matrix

| Codec | Samsung | iPhone | OnePlus/Oppo | Pixel | Xiaomi |
|-------|---------|--------|-------------|-------|--------|
| **SBC** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **AAC** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **LDAC** | ✅ (Dev Options) | ❌ | ✅ | ✅ | ✅ |
| **LHDC 5.0** | ❌ | ❌ | ✅ | ❌ | ❌ |
| **aptX** | ✅ | ❌ | ✅ | ✅ | ✅ |
| **Samsung SSC** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Apple AAC (optimized)** | ❌ | ✅ | ❌ | ❌ | ❌ |

## What This Means

### If you have a Samsung phone:
- **LDAC works** — but you may need to enable it in Developer Options
- **LHDC does NOT work** — earbuds fall back to AAC
- **SSC (Samsung Scalable Codec)** only works with Samsung earbuds

### If you have an iPhone:
- **Only AAC works** — Apple doesn't support LDAC, LHDC, or aptX
- Buying earbuds for their LDAC support is wasted money on iPhone

### If you have a OnePlus/Oppo/Realme phone:
- **LHDC 5.0 works** — these brands develop LHDC
- **LDAC also works** — Android standard
- You get the most codec options

## How to Check Your Active Codec

On Android:
1. Connect your earbuds
2. Go to **Settings > Developer Options** (tap Build Number 7 times to enable)
3. Find **Bluetooth Audio Codec** 
4. It shows what's currently active

## Practical Impact

The difference between LDAC (990kbps) and AAC (256kbps) is measurable but subtle on budget earbuds. At driver sizes under 13mm, the hardware can't fully resolve the extra detail that Hi-Res codecs provide. The codec matters more on premium earbuds (₹10K+) with larger, more capable drivers.

**Bottom line:** Check your phone's codec support BEFORE paying a premium for Hi-Res codec support in your earbuds.
