"""
=============================================================
  NSE Swing Trading Screener 📈
  Fundamentals + Technical Analysis combined
=============================================================
  Swing Trade = 3 din se 3 hafte hold karna

  Technical Filters:
    ✅ RSI          : 40–65  (oversold se recovery, not overbought)
    ✅ Price > EMA20 : Uptrend mein hai
    ✅ Price > EMA50 : Strong uptrend confirm
    ✅ MACD Bullish  : Momentum positive direction mein
    ✅ Volume Surge  : Aaj ka volume > 20-day avg volume (breakout confirm)
    ✅ Near Support  : Price 52W low se kam se kam 20% upar

  Fundamental Filters (relaxed for swing):
    ✅ PE < 50      : Bahut zyada mahnga nahi
    ✅ D/E < 2.0    : Company dub nahi rahi
    ✅ Market Cap   : > ₹1000 Cr (liquid stocks only)

  Run:
    python swing_screener.py --cap all
    python swing_screener.py --cap large
    python swing_screener.py --cap mid
    python swing_screener.py --cap small
=============================================================
"""

import yfinance as yf
import pandas as pd
import numpy as np
import time
import logging
import argparse
from datetime import datetime, timedelta

# ─── Logging ─────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════
#  SWING TRADING CRITERIA
# ═══════════════════════════════════════════════════════════════
SWING_CRITERIA = {
    # Technical
    "rsi_min": 40,          # Oversold se bahar aa raha
    "rsi_max": 65,          # Abhi overbought nahi
    "volume_surge": 1.2,    # Aaj ka volume > 1.2x avg (20%)
    "min_above_52w_low_pct": 20,  # 52W low se 20% upar

    # Fundamental (relaxed)
    "pe_max": 50,
    "de_max": 2.0,
    "min_mkt_cap_cr": 1_000,  # ₹1000 Cr minimum (liquidity)
}

# ─── Stock Universes ──────────────────────────────────────────
LARGE_CAP = [
    "ADANIENT.NS","ADANIPORTS.NS","APOLLOHOSP.NS","ASIANPAINT.NS","AXISBANK.NS",
    "BAJAJ-AUTO.NS","BAJFINANCE.NS","BAJAJFINSV.NS","BPCL.NS","BHARTIARTL.NS",
    "BRITANNIA.NS","CIPLA.NS","COALINDIA.NS","DIVISLAB.NS","DRREDDY.NS",
    "EICHERMOT.NS","GRASIM.NS","HCLTECH.NS","HDFCBANK.NS","HDFCLIFE.NS",
    "HEROMOTOCO.NS","HINDALCO.NS","HINDUNILVR.NS","ICICIBANK.NS","ITC.NS",
    "INDUSINDBK.NS","INFY.NS","JSWSTEEL.NS","KOTAKBANK.NS","LT.NS",
    "M&M.NS","MARUTI.NS","NESTLEIND.NS","NTPC.NS","ONGC.NS",
    "POWERGRID.NS","RELIANCE.NS","SBILIFE.NS","SBIN.NS","SUNPHARMA.NS",
    "TCS.NS","TATACONSUM.NS","TATAMOTORS.NS","TATASTEEL.NS","TECHM.NS",
    "TITAN.NS","ULTRACEMCO.NS","WIPRO.NS","ZOMATO.NS","SHRIRAMFIN.NS",
    "ABB.NS","AMBUJACEM.NS","BANKBARODA.NS","BEL.NS","BERGEPAINT.NS",
    "CHOLAFIN.NS","COLPAL.NS","DABUR.NS","DLF.NS","GAIL.NS",
    "HAVELLS.NS","IRCTC.NS","IRFC.NS","LUPIN.NS","MARICO.NS",
    "MUTHOOTFIN.NS","NAUKRI.NS","NMDC.NS","OFSS.NS","PAGEIND.NS",
    "PFC.NS","RECLTD.NS","SIEMENS.NS","SRF.NS","TATAPOWER.NS",
    "TORNTPHARM.NS","TRENT.NS","VEDL.NS","ZYDUSLIFE.NS","LLOYDSME.NS",
]

MID_CAP = [
    "ABCAPITAL.NS","AFFLE.NS","AJANTPHARM.NS","APOLLOTYRE.NS","ASTRAL.NS",
    "BALKRISIND.NS","BATAINDIA.NS","BHARATFORG.NS","BRIGADE.NS","CAMS.NS",
    "CEATLTD.NS","COFORGE.NS","CROMPTON.NS","CYIENT.NS","DALBHARAT.NS",
    "DIXON.NS","EMAMILTD.NS","ESCORTS.NS","EXIDEIND.NS","FEDERALBNK.NS",
    "FORTIS.NS","GRANULES.NS","HAPPSTMNDS.NS","HDFCAMC.NS","IEX.NS",
    "INDHOTEL.NS","INDIAMART.NS","IPCALAB.NS","JKCEMENT.NS","JSWENERGY.NS",
    "JUBLFOOD.NS","KAJARIACER.NS","KEI.NS","KPIL.NS","KPITTECH.NS",
    "LAURUSLABS.NS","LTTS.NS","MPHASIS.NS","NATCOPHARM.NS","NBCC.NS",
    "PATANJALI.NS","PERSISTENT.NS","POLYCAB.NS","PRESTIGE.NS","PVRINOX.NS",
    "RADICO.NS","RAMCOCEM.NS","RATNAMANI.NS","REDINGTON.NS","RITES.NS",
    "SAFARI.NS","SBICARD.NS","SONACOMS.NS","STARHEALTH.NS","SUPRIYA.NS",
    "PRICOLLTD.NS","TATAELXSI.NS","THERMAX.NS","TITAGARH.NS","VOLTAS.NS",
    "ZENSARTECH.NS","IDFCFIRSTB.NS","BANDHANBNK.NS","INDIGO.NS","STAR.NS",
]

SMALL_CAP = [
    "ANGELONE.NS","CDSL.NS","DEEPAKNTR.NS","FINEORG.NS","GALAXYSURF.NS",
    "GRINDWELL.NS","INTELLECT.NS","IONEXCHANG.NS","KFINTECH.NS","KNRCON.NS",
    "LATENTVIEW.NS","MANAPPURAM.NS","MEDPLUS.NS","MOIL.NS","NEWGEN.NS",
    "NIITMTS.NS","NOCIL.NS","NUVAMA.NS","PNCINFRA.NS","RAYMOND.NS",
    "SAREGAMA.NS","SBFC.NS","SHAREINDIA.NS","SKIPPER.NS","SPANDANA.NS",
    "SUBROS.NS","SUDARSCHEM.NS","SUMICHEM.NS","TANLA.NS","TATATECH.NS",
    "THOMASCOOK.NS","WONDERLA.NS","ZENTEC.NS","EIDPARRY.NS","ELECON.NS",
    "EPIGRAL.NS","AMBER.NS","CAMPUS.NS","CRAFTSMAN.NS","DODLA.NS",
    "GHCL.NS","HGINFRA.NS","JBMA.NS","JINDALSAW.NS","KOLTEPATIL.NS",
    "LEMONTREE.NS","MEDANTA.NS","NESCO.NS","SAPPHIRE.NS","WESTLIFE.NS",
]

# ═══════════════════════════════════════════════════════════════
#  TECHNICAL INDICATOR CALCULATIONS
# ═══════════════════════════════════════════════════════════════

def calc_rsi(series: pd.Series, period: int = 14) -> float:
    """RSI calculate karo — 0 to 100 range"""
    delta = series.diff()
    gain  = delta.clip(lower=0)
    loss  = (-delta).clip(lower=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    rs  = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return round(float(rsi.iloc[-1]), 2)

def calc_ema(series: pd.Series, period: int) -> float:
    """EMA — Exponential Moving Average"""
    ema = series.ewm(span=period, adjust=False).mean()
    return round(float(ema.iloc[-1]), 2)

def calc_macd(series: pd.Series):
    """
    MACD = EMA12 - EMA26
    Signal = EMA9 of MACD
    Histogram = MACD - Signal
    """
    ema12    = series.ewm(span=12, adjust=False).mean()
    ema26    = series.ewm(span=26, adjust=False).mean()
    macd     = ema12 - ema26
    signal   = macd.ewm(span=9, adjust=False).mean()
    hist     = macd - signal
    return round(float(macd.iloc[-1]), 4), \
           round(float(signal.iloc[-1]), 4), \
           round(float(hist.iloc[-1]), 4)

def calc_avg_volume(vol_series: pd.Series, days: int = 20) -> float:
    """20-day average volume"""
    return float(vol_series.tail(days).mean())

# ═══════════════════════════════════════════════════════════════
#  SWING SIGNAL GENERATOR
# ═══════════════════════════════════════════════════════════════

def get_swing_signal(rsi, price, ema20, ema50, macd_val, macd_sig, macd_hist, vol_ratio) -> str:
    """
    Swing setup quality decide karo based on technicals.
    Returns: STRONG BUY / BUY / WATCH / WEAK
    """
    score = 0

    # RSI sweet spot (40-55 = best entry zone)
    if 40 <= rsi <= 55:   score += 3   # Perfect entry zone
    elif 55 < rsi <= 65:  score += 1   # Okay but getting hot

    # Price vs EMAs
    if price > ema20:  score += 2
    if price > ema50:  score += 2

    # MACD
    if macd_val > macd_sig:  score += 2   # Bullish crossover
    if macd_hist > 0:        score += 1   # Momentum positive

    # Volume surge
    if vol_ratio >= 1.5:     score += 3   # Strong volume breakout
    elif vol_ratio >= 1.2:   score += 1   # Mild volume increase

    # Classify
    if score >= 12:  return "🔥 STRONG BUY"
    elif score >= 8: return "✅ BUY SETUP"
    elif score >= 5: return "👀 WATCH"
    else:            return "⚠️ WEAK"

# ═══════════════════════════════════════════════════════════════
#  FETCH + ANALYSE SINGLE STOCK
# ═══════════════════════════════════════════════════════════════

def fetch_swing_data(ticker: str) -> dict | None:
    try:
        stock = yf.Ticker(ticker)
        info  = stock.info

        # ── Basic checks ──────────────────────────────────────
        mkt_cap = info.get("marketCap", 0)
        mkt_cap_cr = mkt_cap / 1e7
        if mkt_cap_cr < SWING_CRITERIA["min_mkt_cap_cr"]:
            return None

        price   = info.get("currentPrice") or info.get("regularMarketPrice")
        pe      = info.get("trailingPE")
        de      = info.get("debtToEquity")
        hi52    = info.get("fiftyTwoWeekHigh")
        lo52    = info.get("fiftyTwoWeekLow")
        name    = info.get("longName", ticker)
        sector  = info.get("sector", "N/A")

        if not price:
            return None

        if de and de > 20:
            de = de / 100

        # ── Fundamental filter (quick) ────────────────────────
        if pe and pe > SWING_CRITERIA["pe_max"]:
            return None
        if de and de > SWING_CRITERIA["de_max"]:
            return None

        # ── 52W check ─────────────────────────────────────────
        if lo52 and hi52:
            pct_above_low = ((price - lo52) / lo52) * 100
            if pct_above_low < SWING_CRITERIA["min_above_52w_low_pct"]:
                return None  # Too close to 52W low = falling knife
        else:
            pct_above_low = None

        # ── Fetch OHLCV history (6 months) ───────────────────
        end   = datetime.now()
        start = end - timedelta(days=180)
        hist  = stock.history(start=start.strftime("%Y-%m-%d"),
                              end=end.strftime("%Y-%m-%d"),
                              interval="1d")

        if len(hist) < 60:  # minimum 60 days data chahiye
            return None

        close  = hist["Close"]
        volume = hist["Volume"]

        # ── Technical Indicators ─────────────────────────────
        rsi      = calc_rsi(close)
        ema20    = calc_ema(close, 20)
        ema50    = calc_ema(close, 50)
        macd_val, macd_sig, macd_hist = calc_macd(close)
        avg_vol  = calc_avg_volume(volume, 20)
        today_vol = float(volume.iloc[-1])
        vol_ratio = round(today_vol / avg_vol, 2) if avg_vol > 0 else 0

        # ── RSI & Volume filter ───────────────────────────────
        if not (SWING_CRITERIA["rsi_min"] <= rsi <= SWING_CRITERIA["rsi_max"]):
            return None
        if vol_ratio < SWING_CRITERIA["volume_surge"]:
            return None

        # ── Swing Signal ──────────────────────────────────────
        signal = get_swing_signal(rsi, price, ema20, ema50,
                                  macd_val, macd_sig, macd_hist, vol_ratio)

        # ── Cap type ──────────────────────────────────────────
        if mkt_cap_cr >= 50_000:   cap = "Large Cap"
        elif mkt_cap_cr >= 5_000:  cap = "Mid Cap"
        else:                      cap = "Small Cap"

        # ── Stop Loss & Target (simple % based) ──────────────
        stop_loss  = round(price * 0.93, 2)   # 7% below CMP
        target1    = round(price * 1.08, 2)   # 8% target
        target2    = round(price * 1.15, 2)   # 15% target

        return {
            "Ticker":              ticker,
            "Name":                name,
            "Cap Type":            cap,
            "Sector":              sector,
            "Swing Signal":        signal,
            # Price
            "CMP (₹)":             round(price, 2),
            "Market Cap (₹ Cr)":   round(mkt_cap_cr, 0),
            # Technical
            "RSI (14)":            rsi,
            "EMA 20":              round(ema20, 2),
            "EMA 50":              round(ema50, 2),
            "Price > EMA20":       "✅" if price > ema20 else "❌",
            "Price > EMA50":       "✅" if price > ema50 else "❌",
            "MACD":                macd_val,
            "MACD Signal":         macd_sig,
            "MACD Histogram":      macd_hist,
            "MACD Bullish":        "✅" if macd_val > macd_sig else "❌",
            "Volume Ratio (x avg)":vol_ratio,
            # Fundamental
            "P/E Ratio":           round(pe, 2) if pe else None,
            "Debt/Equity":         round(de, 2) if de else None,
            # Levels
            "52W High (₹)":        round(hi52, 2) if hi52 else None,
            "52W Low (₹)":         round(lo52, 2) if lo52 else None,
            "% Above 52W Low":     round(pct_above_low, 1) if pct_above_low else None,
            # Trade Plan
            "Stop Loss (₹)":       stop_loss,
            "Target 1 (₹)":        target1,
            "Target 2 (₹)":        target2,
            "Risk:Reward":         "1:2",
        }

    except Exception as e:
        log.debug(f"  ⚠ {ticker}: {e}")
        return None

# ─── Score for Ranking ────────────────────────────────────────
def swing_score(row: dict) -> float:
    rsi       = row.get("RSI (14)") or 50
    vol       = row.get("Volume Ratio (x avg)") or 1
    macd_bull = 1 if row.get("MACD Bullish") == "✅" else 0
    ema20_ok  = 1 if row.get("Price > EMA20") == "✅" else 0
    ema50_ok  = 1 if row.get("Price > EMA50") == "✅" else 0

    rsi_score = max(0.0, 1.0 - (abs(rsi - 52.5) / 12.5))  # sweet spot = 52.5 (gives 1.0), boundaries 40/65 (gives 0.0)
    vol_score = min(vol / 3.0, 1.0)

    score = (
        0.35 * rsi_score +
        0.30 * vol_score +
        0.15 * macd_bull +
        0.10 * ema20_ok  +
        0.10 * ema50_ok
    )
    return round(score * 100, 2)

# ═══════════════════════════════════════════════════════════════
#  MAIN RUNNER
# ═══════════════════════════════════════════════════════════════
def run_swing_screener(cap_filter: str = "all"):
    universe = []
    if cap_filter in ("all", "large"): universe += LARGE_CAP
    if cap_filter in ("all", "mid"):   universe += MID_CAP
    if cap_filter in ("all", "small"): universe += SMALL_CAP

    # Deduplicate
    seen, unique = set(), []
    for t in universe:
        if t not in seen:
            seen.add(t)
            unique.append(t)

    log.info("=" * 65)
    log.info("  📈 NSE Swing Trading Screener")
    log.info("=" * 65)
    log.info(f"  Cap Filter : {cap_filter.upper()}")
    log.info(f"  Universe   : {len(unique)} tickers")
    log.info(f"  RSI Range  : {SWING_CRITERIA['rsi_min']}–{SWING_CRITERIA['rsi_max']}")
    log.info(f"  Volume     : > {SWING_CRITERIA['volume_surge']}x avg")
    log.info("-" * 65)

    passed = []

    for i, ticker in enumerate(unique, 1):
        log.info(f"  [{i:03d}/{len(unique)}] {ticker} ...")
        data = fetch_swing_data(ticker)

        if data is None:
            log.info(f"         ↳ Filtered / No data")
            time.sleep(0.3)
            continue

        data["Swing Score"] = swing_score(data)
        passed.append(data)
        log.info(f"         {data['Swing Signal']} | "
                 f"RSI={data['RSI (14)']} | Vol={data['Volume Ratio (x avg)']}x | "
                 f"MACD={data['MACD Bullish']} | Score={data['Swing Score']}")
        time.sleep(0.4)

    # Sort & Top 30
    passed.sort(key=lambda x: x.get("Swing Score", 0), reverse=True)
    top = passed[:30]

    log.info("\n" + "=" * 65)
    log.info(f"  📊 Swing Setups Found: {len(passed)}  |  Top {len(top)} shown")
    log.info("=" * 65)

    if not top:
        log.warning("  ⚠ Koi swing setup nahi mila. Market sideways ya overbought hai!")
        return

    df = pd.DataFrame(top)
    col_order = [
        "Ticker","Name","Cap Type","Sector","Swing Signal","Swing Score",
        "CMP (₹)","Market Cap (₹ Cr)",
        "RSI (14)","EMA 20","EMA 50","Price > EMA20","Price > EMA50",
        "MACD","MACD Signal","MACD Histogram","MACD Bullish",
        "Volume Ratio (x avg)",
        "P/E Ratio","Debt/Equity",
        "52W High (₹)","52W Low (₹)","% Above 52W Low",
        "Stop Loss (₹)","Target 1 (₹)","Target 2 (₹)","Risk:Reward",
    ]
    df = df[[c for c in col_order if c in df.columns]]

    ts  = datetime.now().strftime("%Y%m%d_%H%M")
    out = f"swing_setups_{cap_filter}_{ts}.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")

    log.info(f"\n  💾 Saved → {out}")
    log.info("\n  🏅 Top Swing Setups:")
    log.info("-" * 65)
    preview = ["Ticker","Cap Type","Swing Signal","Swing Score",
               "RSI (14)","Volume Ratio (x avg)","Stop Loss (₹)","Target 1 (₹)"]
    # Clean preview headers and text for terminal print to avoid encoding errors on Windows
    df_clean = df.copy()
    df_clean = df_clean.rename(columns={
        "Stop Loss (₹)": "Stop Loss (Rs.)",
        "Target 1 (₹)": "Target 1 (Rs.)",
        "CMP (₹)": "CMP (Rs.)"
    })
    
    # Remove emojis from Swing Signal column in terminal print
    if "Swing Signal" in df_clean.columns:
        df_clean["Swing Signal"] = df_clean["Swing Signal"].str.replace("🔥 ", "").str.replace("✅ ", "").str.replace("👀 ", "").str.replace("⚠️ ", "")
        
    preview_clean = ["Ticker","Cap Type","Swing Signal","Swing Score",
                     "RSI (14)","Volume Ratio (x avg)","Stop Loss (Rs.)","Target 1 (Rs.)"]
    print(df_clean[[c for c in preview_clean if c in df_clean.columns]].head(15).to_string(index=False))
    log.info("\n  ✅ Swing Screener Done!")

# ─── CLI ──────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NSE Swing Trading Screener")
    parser.add_argument("--cap", choices=["all","large","mid","small"],
                        default="all", help="Cap filter (default: all)")
    args = parser.parse_args()
    run_swing_screener(args.cap)
