# KORRINGTON-ALPHA 🏆

**Institutional-Grade Automated Trading Engine for XAU/USD**  
*Built by Korrington Technology Ltd*

A fully automated, cloud-deployed trading engine with 14 confluence layers, ICT smart money concepts, harmonic patterns, and Blue Guardian prop firm rule enforcement. Runs 24/7 on Railway and connects to Claude.ai as a live MCP server.

---

## Architecture

```
Twelve Data API (live OHLCV)
        ↓
KORRINGTON-ALPHA Engine (14 layers, 34-point scoring)
        ↓
Blue Guardian Rules (prop firm safety)
        ↓
MetaApi Cloud → MT5 Execution
        ↓
Telegram Alerts
        ↓
Claude.ai MCP (analyze & control from chat)
```

---

## 14 Confluence Layers (34 Points Total)

| Layer | Concept | Max Points |
|-------|---------|-----------|
| 1 | Market Structure (BOS, ChoCh, MSS) | 3 |
| 2 | ICT Killzones + Silver Bullet + Macros | 3 |
| 3 | Liquidity (BSL/SSL sweeps, inducement) | 3 |
| 4 | Order Blocks (OB, Breaker, Mitigation, Propulsion) | 3 |
| 5 | Fair Value Gaps + Consequent Encroachment | 3 |
| 6 | Premium/Discount + OTE (0.62–0.79 Fib) | 2 |
| 7 | Supply & Demand Zones | 2 |
| 8 | Classic Chart Patterns (H&S, flags, wedges, etc.) | 2 |
| 9 | Harmonic Patterns (Gartley, Bat, Crab, Butterfly, etc.) | 3 |
| 10 | Candlestick Patterns (engulfing, pin bar, star, etc.) | 2 |
| 11 | RSI + MACD Divergence (regular + hidden) | 2 |
| 12 | Fibonacci Levels (0.382–0.786 + extensions) | 2 |
| 13 | Key Levels (PDH/PDL, PWH/PWL, round numbers) | 2 |
| 14 | Trendlines + Power of 3 phase | 2 |

**Grade Thresholds:**
- 💎 A+ (25–34): Full execution, max confidence
- ⭐ A (18–24): Full execution
- ✅ B (12–17): Skip or paper trade
- ❌ Below 12: No trade

---

## ICT Concepts Implemented

- Order Blocks, Breaker Blocks, Mitigation Blocks, Propulsion Blocks
- Fair Value Gaps (FVG), Inverse FVG, Consequent Encroachment
- Buy Side / Sell Side Liquidity, Equal Highs/Lows
- Liquidity Sweeps, Inducement detection
- Premium / Discount zones, Optimal Trade Entry (OTE)
- Power of 3 (Accumulation → Manipulation → Distribution)
- Killzones: London Open, NY Open, London Close, Asian
- Silver Bullet windows (03:00, 10:00, 14:00 EST)
- ICT Macro windows (09:50, 10:50, 13:50, 15:15 EST)
- Market Structure Shift (MSS), Change of Character (ChoCh), Break of Structure (BOS)

## Chart Patterns Implemented

H&S, Inverse H&S, Double/Triple Top/Bottom, Rising/Falling Wedge,
Bull/Bear Flag, Ascending/Descending/Symmetrical Triangle,
Cup & Handle, Rectangle, Broadening Formation

## Harmonic Patterns Implemented

Gartley, Bat, Crab, Deep Crab, Butterfly, Shark, Cypher, ABCD, Three Drives, 5-0

---

## Deploy to Railway

### 1. Get Twelve Data API Key (Free)
Sign up at [twelvedata.com](https://twelvedata.com) — 800 free calls/day

### 2. Get MetaApi Token (Free Tier)
Sign up at [metaapi.cloud](https://metaapi.cloud) — connect your MT5 broker account

### 3. Push to GitHub
```bash
git init
git add .
git commit -m "KORRINGTON-ALPHA v1.0"
git remote add origin https://github.com/YOUR_USERNAME/korrington-alpha.git
git push -u origin main
```

### 4. Deploy on Railway
1. [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Select `korrington-alpha` repo
3. Add environment variables (see below)
4. Copy your Railway URL

### 5. Add to Claude.ai
Settings → Integrations → Add custom integration:
```
https://your-app.up.railway.app/mcp
```

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `TWELVE_DATA_API_KEY` | Twelve Data API key |
| `METAAPI_TOKEN` | MetaApi auth token |
| `METAAPI_ACCOUNT_ID` | Your MT5 account ID on MetaApi |
| `TELEGRAM_BOT_TOKEN` | Telegram bot token |
| `TELEGRAM_CHAT_ID` | Your Telegram chat ID |
| `ACCOUNT_BALANCE` | Account size for position sizing |
| `MAX_RISK_PCT` | Risk per trade (default 0.01 = 1%) |
| `MAX_DAILY_TRADES` | Max trades per day (default 5) |
| `DD_LIMIT` | Daily drawdown limit (default 0.05 = 5%) |
| `CONSISTENCY_LIMIT` | Blue Guardian consistency cap (default 0.40 = 40%) |

---

## Claude.ai Usage (once connected as MCP)

```
"Give me a full analysis of XAU/USD on the 1H"
"Generate a trade signal for XAUUSD"
"Show me the confluence breakdown"
"What are my open trades?"
"Execute the next A+ signal"
"What's the current gold price?"
```

---

## Blue Guardian Rules Enforced

- ✅ Daily drawdown monitor (halts within 1% of limit)
- ✅ Consistency rule (today's P&L cannot exceed 40% of best day)
- ✅ Maximum daily trades cap
- ✅ News blackout (30min before/after high-impact events)
- ✅ Guardian Shield (blocks after consecutive losses)

---

*KORRINGTON Technology Ltd — Building the future of AI trading*
