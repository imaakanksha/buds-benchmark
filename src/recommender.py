"""Recommendation engine that filters and ranks products for a user's needs."""

from __future__ import annotations

from src.models import Product, ScoredProduct, UserProfile
from src.scorer import Scorer


class Recommender:
    """Generate personalized earbud recommendations.

    Usage:
        rec = Recommender(budget=4000, phone="samsung", profile=profile)
        results = rec.recommend(products, top_n=5)
    """

    def __init__(
        self,
        profile: UserProfile,
        budget: int | None = None,
        phone: str | None = None,
    ):
        self.profile = profile
        self.budget = budget or profile.budget
        self.phone = phone or profile.phone

        # Override profile phone if explicitly provided
        if self.phone:
            self.profile.phone = self.phone

        self.scorer = Scorer(self.profile)

    def _filter_by_budget(self, products: list[Product]) -> list[Product]:
        """Filter products that exceed the budget."""
        if not self.budget:
            return products
        return [p for p in products if p.best_price <= self.budget]

    def recommend(
        self,
        products: list[Product],
        top_n: int = 5,
        include_over_budget: bool = False,
    ) -> list[ScoredProduct]:
        """Generate ranked recommendations.

        Args:
            products: List of all available products.
            top_n: Number of top recommendations to return.
            include_over_budget: If True, includes all products but marks over-budget ones.

        Returns:
            Sorted list of ScoredProduct objects.
        """
        if include_over_budget:
            eligible = products
        else:
            eligible = self._filter_by_budget(products)

        if not eligible:
            return []

        scored = self.scorer.score_all(eligible)
        return scored[:top_n]

    def compare(self, product_a: Product, product_b: Product) -> dict:
        """Compare two products head-to-head.

        Returns a dict with scores, parameter-by-parameter comparison,
        and a verdict.
        """
        scored_a = self.scorer.score(product_a)
        scored_b = self.scorer.score(product_b)

        comparison = {
            "products": [product_a.name, product_b.name],
            "scores": {
                product_a.name: scored_a.weighted_score,
                product_b.name: scored_b.weighted_score,
            },
            "winner": (
                product_a.name
                if scored_a.weighted_score >= scored_b.weighted_score
                else product_b.name
            ),
            "margin": abs(scored_a.weighted_score - scored_b.weighted_score),
            "breakdown": {},
        }

        for param in Scorer.PARAMETERS:
            sa = scored_a.breakdown.get(param, 0)
            sb = scored_b.breakdown.get(param, 0)
            comparison["breakdown"][param] = {
                product_a.name: sa,
                product_b.name: sb,
                "winner": product_a.name if sa >= sb else product_b.name,
                "diff": round(abs(sa - sb), 1),
            }

        return comparison
