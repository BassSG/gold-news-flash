#!/usr/bin/env python3
"""
News Flash Scoring - Phase 1

Small, dependency-free scoring engine for ranking news headlines before they are
shown by News Flash. Running this file executes deterministic self-tests and
writes /tmp/scoring_test_output.json.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple


OUTPUT_PATH = Path("/tmp/scoring_test_output.json")


SOURCE_WEIGHTS: Dict[str, int] = {
    "reuters": 12,
    "bloomberg": 12,
    "associated press": 10,
    "ap news": 10,
    "bbc": 8,
    "cnbc": 8,
    "financial times": 8,
    "thai pbs": 7,
    "the standard": 6,
    "techcrunch": 6,
    "venturebeat": 5,
    "the verge": 5,
}


CATEGORY_WEIGHTS: Dict[str, int] = {
    "war_geopolitics": 32,
    "central_bank_macro": 26,
    "gold_oil_fx": 24,
    "cyber_ai": 16,
    "thai_domestic": 10,
    "general": 4,
}


KEYWORD_WEIGHTS: Sequence[Tuple[str, int, str]] = (
    (r"\b(missile|strike|airstrike|attack|explosion|drone attack)\b", 28, "war_geopolitics"),
    (r"\b(war|invasion|retaliation|blockade|ceasefire collapsed)\b", 26, "war_geopolitics"),
    (r"\b(iran|israel|russia|ukraine|gaza|red sea|hormuz|taiwan)\b", 14, "war_geopolitics"),
    (r"\b(fed|fomc|powell|ecb|boj|central bank|interest rate|rate cut|rate hike)\b", 24, "central_bank_macro"),
    (r"\b(cpi|inflation|jobs report|nonfarm payrolls|nfp|pce|gdp)\b", 20, "central_bank_macro"),
    (r"\b(gold|xauusd|bullion|treasury yields?|dollar index|dxy)\b", 22, "gold_oil_fx"),
    (r"\b(oil|brent|wti|opec|natural gas)\b", 16, "gold_oil_fx"),
    (r"\b(ai|artificial intelligence|openai|nvidia|semiconductor|chip)\b", 13, "cyber_ai"),
    (r"\b(cyberattack|data breach|ransomware|outage)\b", 16, "cyber_ai"),
    (r"(รัฐบาล|นายก|ธนาคารแห่งประเทศไทย|เงินเฟ้อ|ดอกเบี้ย|ทอง|น้ำมัน)", 14, "thai_domestic"),
    (r"(สงคราม|โจมตี|ระเบิด|ชายแดน|ฉุกเฉิน)", 24, "war_geopolitics"),
)


URGENCY_WEIGHTS: Sequence[Tuple[str, int]] = (
    (r"\b(breaking|urgent|alert|just in|developing)\b", 22),
    (r"\b(confirms?|confirmed|official|announces?|launches?)\b", 12),
    (r"\b(says|reports?|sources?)\b", 6),
    (r"(ด่วน|ล่าสุด|ประกาศ|ยืนยัน|ฉุกเฉิน)", 18),
)


NEGATIVE_QUALITY_PATTERNS: Sequence[Tuple[str, int]] = (
    (r"\b(opinion|analysis|live updates|recap|explainer)\b", -8),
    (r"\b(rumor|unverified|could|may|might)\b", -10),
    (r"(บันเทิง|ดารา|ละคร|หวย|ไวรัล)", -16),
)


@dataclass(frozen=True)
class NewsItem:
    title: str
    source: str = ""
    category_hint: str = ""


@dataclass(frozen=True)
class ScoredNews:
    title: str
    source: str
    score: int
    priority: str
    category: str
    reasons: List[str]


def normalize_text(value: str) -> str:
    """Normalize whitespace and HTML-ish leftovers without changing Thai text."""
    value = re.sub(r"&amp;", "&", value or "")
    value = re.sub(r"\s+", " ", value).strip()
    return value


def _match_weighted_patterns(text: str, patterns: Iterable[Tuple[str, int]]) -> Tuple[int, List[str]]:
    score = 0
    reasons: List[str] = []
    for pattern, weight in patterns:
        if re.search(pattern, text, flags=re.IGNORECASE):
            score += weight
            reasons.append(f"{pattern}:{weight:+d}")
    return score, reasons


def _keyword_score_and_category(text: str, category_hint: str = "") -> Tuple[int, str, List[str]]:
    score = 0
    category_scores: Dict[str, int] = {}
    reasons: List[str] = []

    for pattern, weight, category in KEYWORD_WEIGHTS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            score += weight
            category_scores[category] = category_scores.get(category, 0) + weight
            reasons.append(f"{category}:{weight:+d}")

    hinted_category = normalize_text(category_hint).lower()
    if hinted_category in CATEGORY_WEIGHTS:
        category_scores[hinted_category] = category_scores.get(hinted_category, 0) + CATEGORY_WEIGHTS[hinted_category]
        score += CATEGORY_WEIGHTS[hinted_category]
        reasons.append(f"hint:{hinted_category}:{CATEGORY_WEIGHTS[hinted_category]:+d}")

    if category_scores:
        category = max(category_scores.items(), key=lambda item: item[1])[0]
    else:
        category = "general"
        score += CATEGORY_WEIGHTS[category]
        reasons.append(f"category:general:{CATEGORY_WEIGHTS[category]:+d}")

    return score, category, reasons


def _source_score(source: str) -> Tuple[int, List[str]]:
    source_key = normalize_text(source).lower()
    if not source_key:
        return 0, []

    for known_source, weight in SOURCE_WEIGHTS.items():
        if known_source in source_key:
            return weight, [f"source:{known_source}:{weight:+d}"]
    return 3, ["source:known:+3"]


def priority_from_score(score: int) -> str:
    if score >= 85:
        return "critical"
    if score >= 65:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def score_news_item(item: NewsItem) -> ScoredNews:
    title = normalize_text(item.title)
    source = normalize_text(item.source)
    text = f"{title} {source}".strip()

    score = 0
    reasons: List[str] = []

    keyword_score, category, keyword_reasons = _keyword_score_and_category(text, item.category_hint)
    score += keyword_score
    reasons.extend(keyword_reasons)

    urgency_score, urgency_reasons = _match_weighted_patterns(text, URGENCY_WEIGHTS)
    score += urgency_score
    reasons.extend(urgency_reasons)

    quality_score, quality_reasons = _match_weighted_patterns(text, NEGATIVE_QUALITY_PATTERNS)
    score += quality_score
    reasons.extend(quality_reasons)

    source_score, source_reasons = _source_score(source)
    score += source_score
    reasons.extend(source_reasons)

    if len(title) < 20:
        score -= 15
        reasons.append("short_title:-15")
    elif len(title) > 160:
        score -= 6
        reasons.append("long_title:-6")

    score = max(0, min(100, score))
    return ScoredNews(
        title=title,
        source=source,
        score=score,
        priority=priority_from_score(score),
        category=category,
        reasons=reasons,
    )


def rank_news(items: Sequence[NewsItem], limit: int | None = None) -> List[ScoredNews]:
    scored = [score_news_item(item) for item in items]
    scored.sort(key=lambda item: (item.score, item.source, item.title), reverse=True)
    if limit is None:
        return scored
    return scored[:limit]


def _self_test_items() -> List[NewsItem]:
    return [
        NewsItem(
            title="BREAKING: Israel launches missile strike near Iran nuclear site, oil and gold jump",
            source="Reuters",
        ),
        NewsItem(
            title="Fed signals rate cut delay after hotter CPI report pushes dollar higher",
            source="Bloomberg",
        ),
        NewsItem(
            title="OpenAI announces new enterprise AI security tools for developers",
            source="TechCrunch",
        ),
        NewsItem(
            title="ด่วน รัฐบาลประกาศมาตรการพยุงราคาน้ำมันและจับตาทองคำ",
            source="Thai PBS",
        ),
        NewsItem(
            title="Celebrity live updates and entertainment recap",
            source="Unknown Blog",
        ),
    ]


def run_self_test() -> Dict[str, object]:
    ranked = rank_news(_self_test_items())
    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "engine": "news_flash_scoring_phase_1",
        "tests": {
            "item_count": len(ranked),
            "top_priority": ranked[0].priority,
            "top_category": ranked[0].category,
            "top_score_min_85": ranked[0].score >= 85,
            "lowest_priority": ranked[-1].priority,
        },
        "ranked": [asdict(item) for item in ranked],
    }

    OUTPUT_PATH.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


def main() -> None:
    output = run_self_test()
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
