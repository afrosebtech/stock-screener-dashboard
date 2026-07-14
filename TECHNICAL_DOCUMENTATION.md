# 🛠️ Technical Documentation & System Design — B.Tech Guide

Bhai, as a B.Tech graduate, ye document aapko is project ka complete **Software Architecture, Mathematical Logic, aur Data Pipelines** samjhayega. Ise padh kar aapki backend design aur algorithmic thinking dono strong ho jayengi.

---

## 🏛️ 1. System Architecture & Data Flow

Is project ka design ek **reactive client-server model** par kaam karta hai, jisme data flows and processing operations niche diye diagram ke hisab se hote hain:

```mermaid
graph TD
    A[User UI - Streamlit Frontend] -->|Inputs: Symbol, Capital| B[Controller - dashboard.py]
    B -->|API Request| C[yfinance Wrapper]
    C -->|REST HTTP Request| D((Yahoo Finance Servers))
    D -->|JSON Data Response| C
    C -->|Pandas Dataframe| E[Math & Analytics Engine]
    E -->|RSI, EMA, MACD, Volume Calculations| B
    B -->|State Updates| F[(Local Storage: paper_portfolio.json)]
    F -->|JSON Read/Write| B
    B -->|Render UI Elements| A
```

### Tech Stack Details:
*   **Frontend UI Layer:** `Streamlit` (Reactive python web framework jo input change hote hi code rerun karta hai).
*   **Data Acquisition Layer:** `yfinance` (Wrapper API endpoints to fetch live OHLCV ticks).
*   **Mathematical Processing:** `Pandas` (Vectorized Series operations) & `NumPy` (Array operations).
*   **Data Persistence Layer:** `JSON` (NoSQL document style local storage for trades).

---

## 📈 2. Mathematical Logic & Code Implementation

Hamare project ke math engine mein teen major indicators compute hote hain. Inke formulas aur backend logic samjho:

### A. RSI (Relative Strength Index)
RSI market ki momentum measure karta hai ki stock overbought hai ya oversold.

#### Math Formula:
$$RSI = 100 - \left( \frac{100}{1 + RS} \right)$$
$$\text{Where } RS = \frac{\text{Exponential Average of Gains}}{\text{Exponential Average of Losses}}$$

#### Code Implementation:
```python
def calc_rsi(series: pd.Series, period: int = 14) -> float:
    delta = series.diff() # Daily price changes (Today close - Yesterday close)
    gain  = delta.clip(lower=0) # positive change only
    loss  = (-delta).clip(lower=0) # negative change only
    
    # Exponential Weighted Moving Average (EWMA)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    
    rs  = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return round(float(rsi.iloc[-1]), 2)
```

---

### B. EMA (Exponential Moving Average)
EMA price trends track karne ke liye hai. Ye recent price movements ko jyada weightage deta hai compared to SMA.

#### Math Formula:
$$EMA_t = \left( Price_t \times \alpha \right) + \left( EMA_{t-1} \times (1 - \alpha) \right)$$
$$\text{Where } \alpha = \frac{2}{Period + 1} \quad (\text{Smoothing Factor})$$

#### Code Implementation:
```python
def calc_ema(series: pd.Series, period: int) -> float:
    # Pandas ewm function executes vectorized smoothing operation
    ema = series.ewm(span=period, adjust=False).mean()
    return round(float(ema.iloc[-1]), 2)
```

---

### C. MACD (Moving Average Convergence Divergence)
Trend direction aur momentum crossover check karne ke liye use hota hai.

#### Math Logic:
1.  **MACD Line:** $EMA(Close, 12) - EMA(Close, 26)$
2.  **Signal Line:** $EMA(MACD\ Line, 9)$
3.  **MACD Histogram:** $MACD\ Line - Signal\ Line$

#### Code Implementation:
```python
def calc_macd(series: pd.Series):
    ema12    = series.ewm(span=12, adjust=False).mean()
    ema26    = series.ewm(span=26, adjust=False).mean()
    macd     = ema12 - ema26
    signal   = macd.ewm(span=9, adjust=False).mean()
    hist     = macd - signal
    return round(float(macd.iloc[-1]), 4), round(float(signal.iloc[-1]), 4), round(float(hist.iloc[-1]), 4)
```

---

## 🧮 3. Algorithmic Logic & Scoring Systems

### A. Screener Score (Out of 100) — `dashboard.py` (Tab 2)
Screener pass huye breakout stocks ko rank karne ke liye ek **weighted average scoring algorithm** ka use karta hai:

```python
score = (
    0.35 * rsi_score +   # Sweet Spot RSI (52.5 is perfect, gets 1.0)
    0.30 * vol_score +   # Volume Surge Ratio (3.0x or more gets 1.0)
    0.15 * macd_score +  # Bullish Crossover (1.0 if True)
    0.10 * ema20_ok +    # Price above EMA20 (1.0 if True)
    0.10 * ema50_ok      # Price above EMA50 (1.0 if True)
) * 100
```
#### Math Tuning:
`rsi_score = max(0.0, 1.0 - (abs(rsi - 52.5) / 12.5))` — Ye formula ek inverted bell-curve banata hai jo RSI 52.5 pe absolute peak peak values (`1.0`) deta hai aur limits `40` and `65` par slope karke `0.0` par chala jata hai.

---

### B. Position Sizing Algorithm (Tab 3)
Aapko kitni capital allocate karni chahiye based on math:

#### Formula:
$$Quantity = \lfloor \frac{\text{Total Capital} \times \text{Risk \%}}{Entry\ Price - Stop\ Loss} \rfloor$$

Example code block inside `dashboard.py`:
```python
max_allowed_loss = capital * (risk_pct / 100.0)
risk_per_share = entry_p - sl_p
qty = int(max_allowed_loss // risk_per_share)
total_invested = qty * entry_p
```
*Note: Safety check verification is performed to ensure `total_invested <= (capital * 0.20)` (20% portfolio diversification safety boundary).*

---

## 📂 4. Persistence Data Model (Paper Portfolio)

Paper trading data ko maintain karne ke liye, `paper_portfolio.json` local persist directory save-state schema use karta hai. Iska structure **JSON document schema** ke roop mein niche dekhiye:

```json
{
    "active_trades": [
        {
            "id": 1,
            "ticker": "INFY.NS",
            "buy_date": "2026-07-14 12:15",
            "buy_price": 1094.9,
            "qty": 9,
            "sl": 1018.26,
            "target": 1259.13
        }
    ],
    "closed_trades": [
        {
            "ticker": "REDINGTON.NS",
            "buy_date": "2026-07-10 10:00",
            "buy_price": 280.0,
            "qty": 50,
            "sell_date": "2026-07-14 12:20",
            "sell_price": 310.0,
            "pnl": 1500.0,
            "pnl_pct": 10.71
        }
    ]
}
```

---

## 🚀 5. Performance Optimization Suggestions

As a B.Tech graduate, if you want to optimize this project further, you can implement:
1.  **Asynchronous Data Fetching:** Right now, stock scanning in Tab 2 is sequential (single-threaded loop). You can implement Python's `asyncio` or `concurrent.futures.ThreadPoolExecutor` to scan 200 stocks concurrently, reducing execution time from **5 minutes to under 20 seconds**.
2.  **Persistent Storage Database:** Replace JSON flat files with `SQLite` database using `SQLAlchemy` ORM for faster CRUD operations and data indexing.
3.  **Real-Time WebSocket Integration:** Instead of on-demand yfinance REST HTTP requests, connect to a websocket data feed (like Zerodha Kite Connect API / Angel One API) to get ticks in milliseconds.

Bhai, is code ko customize aur refactor karte raho, isse aapki backend Python development aur trading algorithms par pakad behad majboot ho jayegi! 📈💻
