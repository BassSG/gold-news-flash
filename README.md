# 📰 Gold News Flash

> Premium Discord news briefing cards for XAUUSD traders — AI-powered impact scoring with gold/macro intelligence.

```
gold-news-flash/
├─ news_flash_scoring.py   # Phase 1: Impact Scoring Engine
├─ .gitignore
└─ README.md
```

---

## 🎯 What is this?

`gold-news-flash` is a Python-based news intelligence system that:

1. **Fetches** breaking news from RSS feeds (Thai + Global + AI)
2. **Scores** each headline by XAUUSD/trading relevance using rule-based impact scoring
3. **Renders** premium PNG briefing cards for Discord delivery
4. **Ranks** news by true impact — not just recency

Built for traders who need signal, not noise.

---

## 🏗️ Architecture

```
RSS Feeds ──► Scoring Engine ──► Ranked News ──► PNG Card Generator ──► Discord
              (Phase 1)            (Phase 2)          (Phase 3)           (Phase 4)
```

### Phase 1: Impact Scoring Engine ✅
- **File:** `news_flash_scoring.py`
- Rule-based scoring (no LLM needed)
- Scores on: impactScore (0-100), goldBias (bullish/bearish/neutral/mixed), confidence, timeHorizon, drivers, eventType
- Source reliability weighting: Reuters/Bloomberg = 12pts, BBC/CNBC = 8pts, Thai PBS = 7pts
- Thai language support (keyword rules include ภาษาไทย)

---

## ⚡ Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/BassSG/gold-news-flash.git
cd gold-news-flash

# 2. Run the scoring engine
python3 news_flash_scoring.py

# 3. Output: /tmp/scoring_test_output.json
```

---

## 📊 Scoring Categories

| Category | Weight | Examples |
|----------|--------|----------|
| `war_geopolitics` | 32 | missile strikes, war, invasions, sanctions |
| `central_bank_macro` | 26 | Fed, CPI, NFP, rate cuts, Powell |
| `gold_oil_fx` | 24 | gold, XAUUSD, dollar index, Treasury yields |
| `cyber_ai` | 16 | AI news, cyberattacks, data breaches |
| `thai_domestic` | 10 | Thai government, BOT, ทอง, น้ำมัน |
| `general` | 4 | everything else |

---

## 📁 File Structure

```
gold-news-flash/
├── news_flash_scoring.py    # Phase 1: Impact Scoring Engine (self-contained, no deps)
├── README.md                # This file
└── .gitignore               # Python .gitignore
```

---

## 🏆 Roadmap

- [x] **Phase 1:** Impact Scoring Engine (rule-based, no LLM)
- [ ] **Phase 2:** Gold/Macro Driver Classification
- [ ] **Phase 3:** XAUUSD Signal Section (bullish/bearish/neutral bias)
- [ ] **Phase 4:** Premium Market Pulse Design (PNG cards)
- [ ] **Phase 5:** Discord Delivery + LINE OA

---

## 🎨 Design System

- **Colors:** Gold (#c9a84c) on Dark (#0d1117)
- **Priority:** 🔴 Critical ≥85 | 🟡 High ≥65 | 🟢 Medium ≥40 | ⚪ Low <40
- **Style:** Premium, clean, trader-focused — not a generic news aggregator

---

## 📡 Tech Stack

- Python 3 (stdlib-only for Phase 1)
- No external API calls (rule-based scoring)
- Discord webhook for delivery
- PIL/Pillow for PNG card generation (future)

---

## 👤 Author

**Bass (EBassWave)** — XAUUSD Trader & System Builder

Built with ❤️ for traders who need signal, not noise.

---

## ⬡ Premium

*Gold News Flash — Intelligence for XAUUSD Traders*