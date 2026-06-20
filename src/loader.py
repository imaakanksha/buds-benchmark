"""Load product data from YAML files and convert to Pydantic models."""

from __future__ import annotations

from pathlib import Path

import yaml

from src.models import (
    ANCSpec,
    ANCType,
    AudioSpec,
    BatterySpec,
    BuildSpec,
    ConnectivitySpec,
    DriverType,
    FastCharge,
    MicrophoneSpec,
    PhoneCompatibility,
    PriceEntry,
    Product,
    UserProfile,
)

DATA_DIR = Path(__file__).parent.parent / "data"
PROFILES_DIR = Path(__file__).parent.parent / "profiles"


def _parse_product(raw: dict) -> Product:
    """Parse a raw YAML dict into a Product model."""
    audio_raw = raw.get("audio", {})
    audio = AudioSpec(
        driver_type=DriverType(audio_raw.get("driver_type", "single")),
        driver_sizes_mm=audio_raw.get("driver_sizes_mm", []),
        driver_material=audio_raw.get("driver_material", "dynamic"),
        codecs=audio_raw.get("codecs", ["AAC", "SBC"]),
        hi_res_certified=audio_raw.get("hi_res_certified", False),
        spatial_audio=audio_raw.get("spatial_audio", False),
    )

    anc_raw = raw.get("anc", {})
    anc = ANCSpec(
        type=ANCType(anc_raw.get("type", "none")),
        depth_db=anc_raw.get("depth_db"),
        adaptive=anc_raw.get("adaptive", False),
        transparency_mode=anc_raw.get("transparency_mode", False),
    )

    batt_raw = raw.get("battery", {})
    fast_charge = None
    if "fast_charge" in batt_raw and batt_raw["fast_charge"]:
        fc = batt_raw["fast_charge"]
        fast_charge = FastCharge(minutes=fc["minutes"], hours_gained=fc["hours_gained"])

    battery = BatterySpec(
        total_hours=batt_raw.get("total_hours", 0),
        earbud_hours=batt_raw.get("earbud_hours"),
        fast_charge=fast_charge,
        wireless_charging=batt_raw.get("wireless_charging", False),
    )

    conn_raw = raw.get("connectivity", {})
    connectivity = ConnectivitySpec(
        bluetooth_version=str(conn_raw.get("bluetooth_version", "5.3")),
        multipoint=conn_raw.get("multipoint", False),
        max_devices=conn_raw.get("max_devices", 1),
    )

    build_raw = raw.get("build", {})
    build = BuildSpec(
        ip_rating=build_raw.get("ip_rating", "none"),
        weight_per_bud_g=build_raw.get("weight_per_bud_g"),
        wear_detection=build_raw.get("wear_detection", False),
    )

    mic_raw = raw.get("microphone", {})
    microphone = MicrophoneSpec(
        count=mic_raw.get("count", 0),
        enc_type=mic_raw.get("enc_type"),
    )

    # Parse compatibility
    compat = {}
    for phone, cdata in raw.get("compatibility", {}).items():
        compat[phone.lower()] = PhoneCompatibility(
            codec=cdata.get("codec", "AAC"),
            hi_res=cdata.get("hi_res", False),
        )

    # Parse prices
    prices = []
    for pdata in raw.get("prices", []):
        prices.append(PriceEntry(
            platform=pdata["platform"],
            price=pdata["price"],
            url=pdata.get("url"),
        ))

    return Product(
        id=raw["id"],
        name=raw["name"],
        brand=raw["brand"],
        launched=raw.get("launched", "unknown"),
        mrp=raw.get("mrp", 0),
        audio=audio,
        anc=anc,
        battery=battery,
        connectivity=connectivity,
        build=build,
        microphone=microphone,
        compatibility=compat,
        prices=prices,
        special_features=raw.get("special_features", []),
        tags=raw.get("tags", []),
    )


def load_product(product_id: str) -> Product:
    """Load a single product by its ID (filename without extension)."""
    filepath = DATA_DIR / "products" / f"{product_id}.yaml"
    if not filepath.exists():
        raise FileNotFoundError(f"Product file not found: {filepath}")

    with open(filepath, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    return _parse_product(raw)


def load_all_products() -> list[Product]:
    """Load all products from the data/products directory."""
    products_dir = DATA_DIR / "products"
    if not products_dir.exists():
        return []

    products = []
    for filepath in sorted(products_dir.glob("*.yaml")):
        with open(filepath, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        if raw:
            products.append(_parse_product(raw))

    return products


def load_profile(profile_name: str) -> UserProfile:
    """Load a user profile by name."""
    filepath = PROFILES_DIR / f"{profile_name}.yaml"
    if not filepath.exists():
        raise FileNotFoundError(f"Profile not found: {filepath}")

    with open(filepath, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    return UserProfile(
        name=raw.get("name", profile_name),
        description=raw.get("description", ""),
        phone=raw.get("phone"),
        budget=raw.get("budget"),
        weights=raw.get("weights", {}),
    )


def load_all_profiles() -> list[UserProfile]:
    """Load all available user profiles."""
    if not PROFILES_DIR.exists():
        return []

    profiles = []
    for filepath in sorted(PROFILES_DIR.glob("*.yaml")):
        with open(filepath, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        if raw:
            profiles.append(UserProfile(
                name=raw.get("name", filepath.stem),
                description=raw.get("description", ""),
                phone=raw.get("phone"),
                budget=raw.get("budget"),
                weights=raw.get("weights", {}),
            ))

    return profiles
