"""Tests for the scoring engine."""

import pytest
from src.models import (
    AudioSpec, ANCSpec, ANCType, BatterySpec, BuildSpec, ConnectivitySpec,
    DriverType, MicrophoneSpec, Product, UserProfile, PhoneCompatibility,
    PriceEntry,
)
from src.scorer import Scorer


def _make_product(**overrides) -> Product:
    """Factory for creating test products with sensible defaults."""
    defaults = {
        "id": "test-product",
        "name": "Test Product",
        "brand": "TestBrand",
        "launched": "2026-01",
        "mrp": 3000,
        "audio": AudioSpec(
            driver_type=DriverType.SINGLE,
            driver_sizes_mm=[12.4],
            codecs=["AAC", "SBC"],
        ),
        "anc": ANCSpec(type=ANCType.HYBRID, depth_db=50),
        "battery": BatterySpec(total_hours=50),
        "connectivity": ConnectivitySpec(bluetooth_version="5.4"),
        "build": BuildSpec(ip_rating="IP55"),
        "microphone": MicrophoneSpec(count=4),
        "compatibility": {},
        "prices": [PriceEntry(platform="test", price=3000)],
    }
    defaults.update(overrides)
    return Product(**defaults)


@pytest.fixture
def balanced_profile() -> UserProfile:
    return UserProfile(name="test-balanced")


@pytest.fixture
def samsung_profile() -> UserProfile:
    return UserProfile(
        name="test-samsung",
        phone="samsung",
        weights={
            "anc": 1.0,
            "sound_hardware": 1.0,
            "sound_on_phone": 2.0,  # Double weight for Samsung sound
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
        },
    )


class TestANCScoring:
    """Test ANC scoring logic."""

    def test_max_anc(self, balanced_profile):
        product = _make_product(anc=ANCSpec(type=ANCType.HYBRID, depth_db=55))
        scorer = Scorer(balanced_profile)
        result = scorer.score(product)
        assert result.breakdown["anc"] == 10.0

    def test_mid_anc(self, balanced_profile):
        product = _make_product(anc=ANCSpec(type=ANCType.HYBRID, depth_db=50))
        scorer = Scorer(balanced_profile)
        result = scorer.score(product)
        assert 8.0 <= result.breakdown["anc"] <= 10.0

    def test_no_anc(self, balanced_profile):
        product = _make_product(anc=ANCSpec(type=ANCType.NONE))
        scorer = Scorer(balanced_profile)
        result = scorer.score(product)
        assert result.breakdown["anc"] == 0.0


class TestSoundScoring:
    """Test sound quality scoring."""

    def test_dual_driver_beats_single(self, balanced_profile):
        dual = _make_product(
            id="dual",
            audio=AudioSpec(driver_type=DriverType.DUAL, driver_sizes_mm=[11, 6]),
        )
        single = _make_product(
            id="single",
            audio=AudioSpec(driver_type=DriverType.SINGLE, driver_sizes_mm=[12.4]),
        )
        scorer = Scorer(balanced_profile)
        dual_score = scorer.score(dual).breakdown["sound_hardware"]
        single_score = scorer.score(single).breakdown["sound_hardware"]
        assert dual_score > single_score

    def test_hi_res_codec_bonus(self, balanced_profile):
        with_ldac = _make_product(
            id="ldac",
            audio=AudioSpec(
                driver_type=DriverType.SINGLE,
                driver_sizes_mm=[12.4],
                codecs=["LDAC", "AAC"],
            ),
        )
        without = _make_product(
            id="no-ldac",
            audio=AudioSpec(
                driver_type=DriverType.SINGLE,
                driver_sizes_mm=[12.4],
                codecs=["AAC", "SBC"],
            ),
        )
        scorer = Scorer(balanced_profile)
        assert scorer.score(with_ldac).breakdown["sound_hardware"] > \
               scorer.score(without).breakdown["sound_hardware"]


class TestSamsungCompatibility:
    """Test Samsung-specific sound scoring."""

    def test_ldac_on_samsung_scores_higher(self, samsung_profile):
        ldac_product = _make_product(
            id="ldac",
            audio=AudioSpec(
                driver_type=DriverType.DUAL,
                driver_sizes_mm=[11, 6],
                codecs=["LDAC", "AAC"],
            ),
            compatibility={"samsung": PhoneCompatibility(codec="LDAC", hi_res=True)},
        )
        lhdc_product = _make_product(
            id="lhdc",
            audio=AudioSpec(
                driver_type=DriverType.DUAL,
                driver_sizes_mm=[11, 6],
                codecs=["LHDC 5.0", "AAC"],
            ),
            compatibility={"samsung": PhoneCompatibility(codec="AAC", hi_res=False)},
        )
        scorer = Scorer(samsung_profile)
        ldac_score = scorer.score(ldac_product).breakdown["sound_on_phone"]
        lhdc_score = scorer.score(lhdc_product).breakdown["sound_on_phone"]
        assert ldac_score > lhdc_score, "LDAC should score higher on Samsung than LHDC (AAC fallback)"


class TestBatteryScoring:
    """Test battery scoring logic."""

    def test_massive_battery(self, balanced_profile):
        product = _make_product(battery=BatterySpec(total_hours=120))
        scorer = Scorer(balanced_profile)
        assert scorer.score(product).breakdown["battery"] == 10.0

    def test_low_battery(self, balanced_profile):
        product = _make_product(battery=BatterySpec(total_hours=22))
        scorer = Scorer(balanced_profile)
        assert scorer.score(product).breakdown["battery"] < 5.0


class TestRanking:
    """Test that score_all ranks products correctly."""

    def test_ranking_order(self, balanced_profile):
        products = [
            _make_product(id="cheap", mrp=1500, prices=[PriceEntry(platform="t", price=1500)],
                         anc=ANCSpec(type=ANCType.HYBRID, depth_db=30)),
            _make_product(id="expensive", mrp=4000, prices=[PriceEntry(platform="t", price=4000)],
                         anc=ANCSpec(type=ANCType.HYBRID, depth_db=55),
                         audio=AudioSpec(driver_type=DriverType.DUAL, driver_sizes_mm=[11, 6],
                                        codecs=["LDAC", "AAC"])),
        ]
        scorer = Scorer(balanced_profile)
        results = scorer.score_all(products)
        assert results[0].rank == 1
        assert results[1].rank == 2
        assert results[0].weighted_score >= results[1].weighted_score
