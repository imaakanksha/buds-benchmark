"""Pydantic models for buds-benchmark product data."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DriverType(str, Enum):
    """Earbud driver configuration type."""

    SINGLE = "single"
    DUAL = "dual"


class ANCType(str, Enum):
    """Active Noise Cancellation technology type."""

    HYBRID = "hybrid"
    FEEDFORWARD = "feedforward"
    NONE = "none"


class FastCharge(BaseModel):
    """Fast charging specification."""

    minutes: int = Field(..., description="Minutes of charging")
    hours_gained: float = Field(..., description="Hours of playback gained")


class AudioSpec(BaseModel):
    """Audio hardware and codec specifications."""

    driver_type: DriverType = Field(..., description="Single or dual driver setup")
    driver_sizes_mm: list[float] = Field(..., description="Driver sizes in mm")
    driver_material: str = Field(default="dynamic", description="Driver material/technology")
    codecs: list[str] = Field(default_factory=lambda: ["AAC", "SBC"])
    hi_res_certified: bool = Field(default=False)
    spatial_audio: bool = Field(default=False)


class ANCSpec(BaseModel):
    """Active Noise Cancellation specifications."""

    type: ANCType = Field(default=ANCType.NONE)
    depth_db: Optional[int] = Field(default=None, description="ANC depth in decibels")
    adaptive: bool = Field(default=False)
    transparency_mode: bool = Field(default=False)


class BatterySpec(BaseModel):
    """Battery and charging specifications."""

    total_hours: int = Field(..., description="Total playback hours with case")
    earbud_hours: Optional[float] = Field(default=None, description="Single earbud playback hours")
    fast_charge: Optional[FastCharge] = Field(default=None)
    wireless_charging: bool = Field(default=False)


class ConnectivitySpec(BaseModel):
    """Bluetooth and connectivity specifications."""

    bluetooth_version: str = Field(..., description="e.g., '5.4', '6.1'")
    multipoint: bool = Field(default=False)
    max_devices: int = Field(default=1)


class BuildSpec(BaseModel):
    """Build quality and durability specifications."""

    ip_rating: str = Field(default="none", description="e.g., 'IP55', 'IPX4'")
    weight_per_bud_g: Optional[float] = Field(default=None)
    wear_detection: bool = Field(default=False)


class MicrophoneSpec(BaseModel):
    """Microphone and call quality specifications."""

    count: int = Field(default=0, description="Total microphone count")
    enc_type: Optional[str] = Field(default=None, description="e.g., 'AI-DNN', 'Quad-mic ENC'")


class PhoneCompatibility(BaseModel):
    """Codec and feature compatibility with a specific phone brand."""

    codec: str = Field(..., description="Active codec on this phone, e.g., 'LDAC', 'AAC'")
    hi_res: bool = Field(default=False, description="Whether Hi-Res audio activates")


class PriceEntry(BaseModel):
    """Price on a specific platform."""

    platform: str = Field(..., description="e.g., 'amazon', 'flipkart'")
    price: int = Field(..., description="Price in INR")
    url: Optional[str] = Field(default=None)


class Product(BaseModel):
    """Complete TWS earbud product specification."""

    id: str = Field(..., description="Unique slug, e.g., 'cmf-buds-pro-2'")
    name: str = Field(..., description="Display name")
    brand: str = Field(...)
    launched: str = Field(..., description="Launch date, e.g., '2026-04'")
    mrp: int = Field(..., description="Maximum Retail Price in INR")

    audio: AudioSpec
    anc: ANCSpec
    battery: BatterySpec
    connectivity: ConnectivitySpec
    build: BuildSpec
    microphone: MicrophoneSpec

    compatibility: dict[str, PhoneCompatibility] = Field(default_factory=dict)
    prices: list[PriceEntry] = Field(default_factory=list)
    special_features: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)

    @property
    def best_price(self) -> int:
        """Return the lowest available price across all platforms."""
        if not self.prices:
            return self.mrp
        return min(p.price for p in self.prices)

    @property
    def best_platform(self) -> str:
        """Return the platform with the lowest price."""
        if not self.prices:
            return "N/A"
        return min(self.prices, key=lambda p: p.price).platform

    def get_codec_for_phone(self, phone: str) -> str:
        """Return the active codec for a specific phone brand."""
        phone = phone.lower()
        if phone in self.compatibility:
            return self.compatibility[phone].codec
        return "AAC"  # Default fallback

    def hi_res_on_phone(self, phone: str) -> bool:
        """Check if Hi-Res audio activates on a specific phone."""
        phone = phone.lower()
        if phone in self.compatibility:
            return self.compatibility[phone].hi_res
        return False


class ScoredProduct(BaseModel):
    """A product with its scoring breakdown."""

    product: Product
    total_score: float = Field(default=0.0)
    weighted_score: float = Field(default=0.0)
    breakdown: dict[str, float] = Field(default_factory=dict)
    rank: int = Field(default=0)

    model_config = ConfigDict(arbitrary_types_allowed=True)


class UserProfile(BaseModel):
    """User preference profile with parameter weights."""

    name: str = Field(..., description="Profile name, e.g., 'samsung-user'")
    description: str = Field(default="")
    phone: Optional[str] = Field(default=None, description="Phone brand for compatibility check")
    budget: Optional[int] = Field(default=None, description="Maximum budget in INR")

    weights: dict[str, float] = Field(
        default_factory=lambda: {
            "anc": 1.0,
            "sound_hardware": 1.0,
            "sound_on_phone": 1.0,
            "battery": 1.0,
            "bluetooth": 1.0,
            "ip_rating": 1.0,
            "mic_quality": 1.0,
            "app_quality": 1.0,
            "fast_charging": 1.0,
            "gaming": 1.0,
            "build_design": 1.0,
            "freshness": 1.0,
            "price_value": 1.0,
        }
    )
