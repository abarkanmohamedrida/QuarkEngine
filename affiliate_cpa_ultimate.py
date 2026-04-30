#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
CPA AI AUTOPILOT v2 — CLEAN FIXED VERSION
Stateless Core • Deterministic • Clean Architecture
"""
import os
import re
import math
import hashlib
import logging
import time
from dataclasses import dataclass, field
from typing import Optional, List, Dict
from enum import Enum
from datetime import datetime, timedelta
import random

# ═══════════════════════════════════════════════════════════════
# CONFIG & LOGGING
# ═══════════════════════════════════════════════════════════════
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger("cpa_v2")


class Platform(str, Enum):
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    TWITTER = "twitter"


class Store(str, Enum):
    TEMU = "temu"
    ALIEXPRESS = "aliexpress"


class Category(str, Enum):
    ELECTRONICS = "electronics"
    FASHION = "fashion"
    HOME = "home"
    BEAUTY = "beauty"


# ═══════════════════════════════════════════════════════════════
# SETTINGS (NO DB — CLEAN CONFIG)
# ═══════════════════════════════════════════════════════════════
@dataclass
class Settings:
    affiliate_ids: Dict[str, str] = field(default_factory=lambda: {
        Store.TEMU.value: os.getenv("TEMU_CPA_ID", "demo_temu"),
        Store.ALIEXPRESS.value: os.getenv("ALIEXPRESS_CPA_ID", "demo_ae"),
    })
    shortener: str = os.getenv("SHORTENER_URL", "https://lnk.bio/")
    seed: int = int(os.getenv("CPA_SEED", "42"))


settings = Settings()
rng = random.Random(settings.seed)


# ═══════════════════════════════════════════════════════════════
# DATA MODELS
# ═══════════════════════════════════════════════════════════════
@dataclass
class Product:
    name: str
    store: Store
    url: str
    price: float
    category: Category
    keywords: List[str] = field(default_factory=list)


@dataclass
class CPA_Post:
    post_id: str
    platform: str
    hook: str
    caption: str
    hashtags: List[str]
    cta: str
    affiliate_url: str
    ad_script: str
    soe_score: float
    soe_grade: str
    engagement_prob: float


# ═══════════════════════════════════════════════════════════════
# TREND ENGINE
# ═══════════════════════════════════════════════════════════════
class TrendEngine:

    BASE = {
        Platform.TIKTOK: ["#temufinds", "#aliexpressdeals", "#cpamarketing"],
        Platform.INSTAGRAM: ["#affiliatemarketing", "#temu", "#deals"],
        Platform.FACEBOOK: ["#facebookdeals", "#budgetshopping"],
        Platform.TWITTER: ["#deals", "#cpa", "#shopping"]
    }

    @staticmethod
    def get_tags(platform: Platform, keywords: List[str], limit: int = 8) -> List[str]:
        tags = list(TrendEngine.BASE.get(platform, []))

        for kw in keywords:
            tags.extend([f"#{kw}deal", f"#{kw}sale"])

        # remove duplicates while preserving order
        seen = set()
        final = []
        for t in tags:
            if t not in seen:
                seen.add(t)
                final.append(t)

        return final[:limit]


# ═══════════════════════════════════════════════════════════════
# SOE ENGINE (FIXED + CLEAN)
# ═══════════════════════════════════════════════════════════════
class SOEAlgorithm:

    @staticmethod
    def score(caption: str, hashtags: List[str], platform: Platform) -> Dict:

        score = 0
        tips = []

        ideal = {
            Platform.TIKTOK: 5,
            Platform.INSTAGRAM: 8,
            Platform.FACEBOOK: 3,
            Platform.TWITTER: 2
        }.get(platform, 5)

        # hashtags
        diff = abs(len(hashtags) - ideal)
        score += max(0, 25 - diff * 3)
        if diff > 2:
            tips.append(f"Use ~{ideal} hashtags")

        # caption length
        words = len(caption.split())
        if 30 <= words <= 150:
            score += 25
        else:
            score += 10
            tips.append("Improve caption length")

        # hook
        hook = caption.split("\n")[0].lower()
        power = ["wait", "only", "🚨", "عرض", "flash"]
        if any(p in hook for p in power):
            score += 25
        else:
            score += 10
            tips.append("Weak hook")

        # CTA
        cta_words = ["link", "shop", "tap", "اشتري", "buy"]
        if any(c in caption.lower() for c in cta_words):
            score += 25
        else:
            score += 10
            tips.append("Missing CTA")

        final = min(score, 100)

        grade = (
            "A" if final >= 85 else
            "B" if final >= 70 else
            "C" if final >= 50 else
            "D"
        )

        return {"score": final, "grade": grade, "tips": tips}


# ═══════════════════════════════════════════════════════════════
# LINK BUILDER (FIXED)
# ═══════════════════════════════════════════════════════════════
class CPALinkBuilder:

    @staticmethod
    def build(product: Product, platform: str) -> str:
        aff_id = settings.affiliate_ids.get(product.store.value, "unknown")

        uid = hashlib.sha256(product.url.encode()).hexdigest()[:10]
        base = product.url.split("?")[0]

        return (
            f"{base}?utm_source={platform}&utm_medium=cpa"
            f"&aff_id={aff_id}&ref={uid}"
        )

    @staticmethod
    def shorten(url: str) -> str:
        short_id = abs(hash(url)) % 1000000
        return f"{settings.shortener}{short_id:06d}"


# ═══════════════════════════════════════════════════════════════
# GENERATOR (FIXED)
# ═══════════════════════════════════════════════════════════════
class AdGenerator:

    HOOKS = {
        "en": [
            "🚨 You won't believe this deal!",
            "⏳ Limited time offer!",
            "💥 Tested & approved product"
        ],
        "ar": [
            "🚨 لن تصدق هذا العرض!",
            "⏳ عرض محدود جداً!",
            "💥 منتج مجرب ونتيجته قوية"
        ]
    }

    CTAS = {
        "en": ["🔗 Link in bio", "👆 Tap the link"],
        "ar": ["🔗 الرابط في البايو", "👆 اضغط الرابط"]
    }

    def generate(self, product: Product, lang: str = "en"):

        hook = rng.choice(self.HOOKS[lang])
        cta = rng.choice(self.CTAS[lang])

        body = (
            f"{product.name}\n"
            f"💰 Price: {product.price}$\n"
            f"📦 Category: {product.category.value}"
        )

        caption = f"{hook}\n{body}\n\n{cta}"

        hashtags = TrendEngine.get_tags(
            Platform.TIKTOK,
            product.keywords
        )

        script = (
            f"HOOK: {hook}\n"
            f"SHOW PRODUCT\n"
            f"DEMO\n"
            f"CTA: {cta}"
        )

        return {
            "hook": hook,
            "cta": cta,
            "caption": caption,
            "hashtags": hashtags,
            "script": script
        }


# ═══════════════════════════════════════════════════════════════
# ORCHESTRATOR
# ═══════════════════════════════════════════════════════════════
def run(product: Product, platform: Platform, lang: str = "en") -> CPA_Post:

    if product.price <= 0:
        raise ValueError("Invalid price")

    if not product.url.startswith("http"):
        raise ValueError("Invalid URL")

    gen = AdGenerator()
    content = gen.generate(product, lang)

    full_caption = content["caption"] + "\n\n" + " ".join(content["hashtags"])

    soe = SOEAlgorithm.score(full_caption, content["hashtags"], platform)

    raw_link = CPALinkBuilder.build(product, platform.value)
    short_link = CPALinkBuilder.shorten(raw_link)

    post_id = hashlib.sha256(
        f"{product.name}{time.time()}".encode()
    ).hexdigest()[:10]

    engagement = min(0.35, soe["score"] / 100 * 0.2 + 0.05)

    return CPA_Post(
        post_id=post_id,
        platform=platform.value,
        hook=content["hook"],
        caption=full_caption,
        hashtags=content["hashtags"],
        cta=content["cta"],
        affiliate_url=short_link,
        ad_script=content["script"],
        soe_score=soe["score"],
        soe_grade=soe["grade"],
        engagement_prob=engagement
    )


# ═══════════════════════════════════════════════════════════════
# EXAMPLE
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":

    product = Product(
        name="Wireless Earbuds Pro",
        store=Store.TEMU,
        url="https://temu.com/product/123",
        price=12.99,
        category=Category.ELECTRONICS,
        keywords=["earbuds", "tech"]
    )

    post = run(product, Platform.TIKTOK, lang="en")

    print("\n=== CPA POST ===")
    print(post.platform)
    print(post.soe_score, post.soe_grade)
    print(post.affiliate_url)
    print(post.caption)
