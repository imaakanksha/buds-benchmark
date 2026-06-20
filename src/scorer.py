"""Scoring engine for buds-benchmark.

Scores each product on 13 parameters using transparent, documented rules.
Each parameter yields a score from 0-10. Weights from user profiles are applied
to produce a final weighted score.
"""

from __future__ import annotations

from src.models import DriverType, ANCType, Product, ScoredProduct, UserProfile


# ── App quality mapping (curated, based on feature depth of each companion app) ──
APP_SCORES: dict[str, float] = {
    "nothing": 10.0,
    "cmf by nothing": 10.0,
    "realme": 8.0,
    "oneplus": 8.0,
    "oppo": 8.0,
    "jbl": 8.0,
    "samsung": 8.5,
    "sony": 9.0,
    "boat": 6.0,
    "noise": 7.0,
    "mivi": 5.0,
    "boult": 5.0,
}

# ── Build/design quality mapping (curated, based on materials + industrial design) ──
BUILD_SCORES: dict[str, float] = {
    "nothing": 9.0,
    "cmf by nothing": 9.0,
    "samsung": 8.5,
    "sony": 9.0,
    "jbl": 8.0,
    "oneplus": 8.0,
    "realme": 7.5,
    "oppo": 7.5,
    "boat": 6.0,
    "noise": 6.0,
    "mivi": 5.5,
    "boult": 5.0,
}


def _bt_version_to_float(bt: str) -> float:
    """Convert Bluetooth version string to a float for comparison."""
    try:
        return float(bt)
    except ValueError:
        return 5.0


def _score_anc(product: Product) -> float:
    """Score ANC strength. Linear scale: 55dB=10, 0dB=0."""
    if product.anc.type == ANCType.NONE or product.anc.depth_db is None:
        return 0.0
    db = product.anc.depth_db
    # Scale: 55dB = 10, 30dB = 4, 0 = 0
    return min(10.0, max(0.0, db / 5.5))


def _score_sound_hardware(product: Product) -> float:
    """Score sound quality based on hardware alone (driver type + size + codec availability)."""
    score = 0.0

    # Driver type
    if product.audio.driver_type == DriverType.DUAL:
        score = 9.0
    else:
        # Single driver: score by size
        max_driver = max(product.audio.driver_sizes_mm) if product.audio.driver_sizes_mm else 0
        if max_driver >= 12:
            score = 7.5
        elif max_driver >= 10:
            score = 6.0
        elif max_driver >= 8:
            score = 5.0
        else:
            score = 3.0

    # Hi-Res codec bonus
    hi_res_codecs = {"LDAC", "LHDC", "LHDC 5.0", "aptX HD", "aptX Adaptive"}
    if any(c in hi_res_codecs for c in product.audio.codecs):
        score += 1.0

    return min(10.0, score)


def _score_sound_on_phone(product: Product, phone: str | None) -> float:
    """Score sound quality factoring in what codec ACTUALLY activates on the user's phone."""
    if not phone:
        return _score_sound_hardware(product)

    base = 0.0

    # Driver hardware score
    if product.audio.driver_type == DriverType.DUAL:
        base = 8.5
    else:
        max_driver = max(product.audio.driver_sizes_mm) if product.audio.driver_sizes_mm else 0
        if max_driver >= 12:
            base = 7.0
        elif max_driver >= 10:
            base = 5.5
        else:
            base = 4.0

    # Codec bonus based on what actually works on the phone
    actual_codec = product.get_codec_for_phone(phone)
    if actual_codec in ("LDAC", "LHDC", "LHDC 5.0", "aptX Adaptive"):
        base += 1.5  # Hi-Res actually works
    elif actual_codec == "AAC":
        base += 0.5  # Standard codec
    # SBC gets no bonus

    return min(10.0, base)


def _score_battery(product: Product) -> float:
    """Score battery life. Scale: 120h=10, 60h=8, 40h=5.5, 20h=3."""
    hrs = product.battery.total_hours
    if hrs >= 100:
        return 10.0
    elif hrs >= 55:
        return 7.5 + (hrs - 55) / 18  # 55h=7.5, 100h=10
    elif hrs >= 40:
        return 5.5 + (hrs - 40) / 7.5  # 40h=5.5, 55h=7.5
    else:
        return max(1.0, hrs / 7.3)  # Linear scale below 40h


def _score_bluetooth(product: Product) -> float:
    """Score Bluetooth version. 6.1=10, 5.4=8, 5.3=7, 5.2=6."""
    bt = _bt_version_to_float(product.connectivity.bluetooth_version)
    if bt >= 6.0:
        return 10.0
    elif bt >= 5.4:
        return 8.0
    elif bt >= 5.3:
        return 7.0
    else:
        return 6.0


def _score_ip_rating(product: Product) -> float:
    """Score IP/water resistance rating."""
    rating = product.build.ip_rating.upper()
    if "IP55" in rating or "IP56" in rating or "IP57" in rating or "IP68" in rating:
        return 10.0
    elif "IP54" in rating:
        return 8.0
    elif "IPX4" in rating or "IPX5" in rating:
        return 6.0
    elif "IPX2" in rating:
        return 4.0
    return 2.0


def _score_mic_quality(product: Product) -> float:
    """Score microphone/call quality based on mic count."""
    count = product.microphone.count
    if count >= 6:
        return 10.0
    elif count >= 4:
        return 7.0
    elif count >= 3:
        return 6.0
    elif count >= 2:
        return 5.0
    elif count >= 1:
        return 4.0
    return 3.0  # Unknown/no data


def _score_app_quality(product: Product) -> float:
    """Score companion app quality based on brand."""
    brand = product.brand.lower()
    return APP_SCORES.get(brand, 5.0)


def _score_fast_charging(product: Product) -> float:
    """Score fast charging capability."""
    fc = product.battery.fast_charge
    if fc is None:
        return 3.0  # No fast charge

    # Efficiency: hours gained per minute of charge
    efficiency = fc.hours_gained / fc.minutes if fc.minutes > 0 else 0
    if efficiency >= 1.0:  # 10min → 10+ hours
        return 10.0
    elif efficiency >= 0.5:
        return 8.0
    elif efficiency >= 0.3:
        return 6.0
    return 4.0


def _score_gaming(product: Product) -> float:
    """Score gaming/low-latency capability."""
    tags = [t.lower() for t in product.tags]
    features = [f.lower() for f in product.special_features]
    all_text = " ".join(tags + features)

    # Check for explicit latency values in tags/features
    if "45ms" in all_text or "40ms" in all_text:
        return 10.0
    elif "60ms" in all_text or "beast mode" in all_text:
        return 8.0
    elif "low latency" in all_text or "gaming" in all_text:
        return 7.0
    return 5.0  # Default/unknown


def _score_build_design(product: Product) -> float:
    """Score build quality and design based on brand + wear detection."""
    brand = product.brand.lower()
    score = BUILD_SCORES.get(brand, 6.0)

    if product.build.wear_detection:
        score += 0.5

    return min(10.0, score)


def _score_freshness(product: Product) -> float:
    """Score how new/current the product is."""
    launched = product.launched.lower()
    if "2026" in launched:
        # Check month
        if any(m in launched for m in ["04", "05", "06", "mar", "apr", "may", "jun"]):
            return 10.0
        return 9.0
    elif "2025" in launched:
        return 7.0
    elif "2024" in launched:
        return 6.0
    return 4.0


def _score_price_value(product: Product) -> float:
    """Score price value (lower price = higher score)."""
    price = product.best_price
    if price <= 1500:
        return 10.0
    elif price <= 2000:
        return 9.5
    elif price <= 2500:
        return 9.0
    elif price <= 3000:
        return 8.0
    elif price <= 3500:
        return 7.0
    elif price <= 4000:
        return 6.0
    elif price <= 5000:
        return 4.0
    return 2.0


class Scorer:
    """Scores products based on a user profile's weights.

    Usage:
        scorer = Scorer(profile)
        results = scorer.score_all(products)
    """

    PARAMETERS = [
        "anc",
        "sound_hardware",
        "sound_on_phone",
        "battery",
        "bluetooth",
        "ip_rating",
        "mic_quality",
        "app_quality",
        "fast_charging",
        "gaming",
        "build_design",
        "freshness",
        "price_value",
    ]

    def __init__(self, profile: UserProfile):
        self.profile = profile
        self._scorers = {
            "anc": _score_anc,
            "sound_hardware": _score_sound_hardware,
            "battery": _score_battery,
            "bluetooth": _score_bluetooth,
            "ip_rating": _score_ip_rating,
            "mic_quality": _score_mic_quality,
            "app_quality": _score_app_quality,
            "fast_charging": _score_fast_charging,
            "gaming": _score_gaming,
            "build_design": _score_build_design,
            "freshness": _score_freshness,
            "price_value": _score_price_value,
        }

    def score(self, product: Product) -> ScoredProduct:
        """Score a single product and return the full breakdown."""
        breakdown: dict[str, float] = {}

        for param in self.PARAMETERS:
            if param == "sound_on_phone":
                raw_score = _score_sound_on_phone(product, self.profile.phone)
            elif param in self._scorers:
                raw_score = self._scorers[param](product)
            else:
                raw_score = 5.0

            breakdown[param] = round(raw_score, 1)

        total_score = sum(breakdown.values())

        # Apply weights for weighted score
        weighted_score = 0.0
        for param, raw in breakdown.items():
            weight = self.profile.weights.get(param, 1.0)
            weighted_score += raw * weight

        return ScoredProduct(
            product=product,
            total_score=round(total_score, 1),
            weighted_score=round(weighted_score, 1),
            breakdown=breakdown,
        )

    def score_all(self, products: list[Product]) -> list[ScoredProduct]:
        """Score and rank all products. Returns sorted by weighted score (desc)."""
        scored = [self.score(p) for p in products]
        scored.sort(key=lambda s: s.weighted_score, reverse=True)

        for rank, sp in enumerate(scored, 1):
            sp.rank = rank

        return scored
