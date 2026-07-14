"""
=============================================================
  NSE Single Stock Analyzer - Fundamentals + Technicals 🔍
  Input any stock symbol to get instant entry, SL, target
  and health rating report.
=============================================================
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def calc_rsi(series: pd.Series, period: int = 14) -> float:
    delta = series.diff()
    gain  = delta.clip(lower=0)
    loss  = (-delta).clip(lower=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    rs  = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return round(float(rsi.iloc[-1]), 2)

def calc_ema(series: pd.Series, period: int) -> float:
    ema = series.ewm(span=period, adjust=False).mean()
    return round(float(ema.iloc[-1]), 2)

def calc_macd(series: pd.Series):
    ema12    = series.ewm(span=12, adjust=False).mean()
    ema26    = series.ewm(span=26, adjust=False).mean()
    macd     = ema12 - ema26
    signal   = macd.ewm(span=9, adjust=False).mean()
    hist     = macd - signal
    return round(float(macd.iloc[-1]), 4), \
           round(float(signal.iloc[-1]), 4), \
           round(float(hist.iloc[-1]), 4)

def run_analyzer():
    print("\n" + "=" * 65)
    print("      [+] NSE SINGLE STOCK ANALYZER (X-RAY REPORT)")
    print("=" * 65)

    symbol = input(">> Stock ka naam daalein (e.g. INFY, REDINGTON, RELIANCE): ").strip().upper()
    if not symbol:
        print("[-] Invalid input!")
        return

    # NSE default extension append
    ticker = symbol if symbol.endswith((".NS", ".BO")) else f"{symbol}.NS"

    print(f"\n[i] Fetching live data for {ticker} from Yahoo Finance...")
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        cmp = info.get("currentPrice") or info.get("regularMarketPrice")
        if not cmp:
            print("[-] Error: Stock data nahi mila. Symbol check karein.")
            return

        name = info.get("longName", ticker)
        sector = info.get("sector", "N/A")
        mkt_cap_cr = (info.get("marketCap", 0)) / 1e7

        # ─── 1. Technical Analysis (6 Months History) ───────────────
        end = datetime.now()
        start = end - timedelta(days=180)
        hist = stock.history(start=start.strftime("%Y-%m-%d"),
                              end=end.strftime("%Y-%m-%d"),
                              interval="1d")

        if len(hist) < 40:
            print("[-] Error: Technical indicators ke liye sufficient history nahi mili.")
            return

        close = hist["Close"]
        volume = hist["Volume"]

        rsi = calc_rsi(close)
        ema20 = calc_ema(close, 20)
        ema50 = calc_ema(close, 50)
        macd_val, macd_sig, macd_hist = calc_macd(close)
        
        # Avg volume (20 days)
        avg_vol = float(volume.tail(20).mean())
        today_vol = float(volume.iloc[-1])
        vol_ratio = round(today_vol / avg_vol, 2) if avg_vol > 0 else 0

        # Technical Score
        tech_score = 0
        if 40 <= rsi <= 65: tech_score += 2
        if cmp > ema20: tech_score += 2
        if cmp > ema50: tech_score += 2
        if macd_val > macd_sig: tech_score += 2
        if vol_ratio > 1.2: tech_score += 2

        # ─── 2. Fundamental Analysis ────────────────────────────────
        pe = info.get("trailingPE")
        de = info.get("debtToEquity")
        roe = info.get("returnOnEquity")
        rev_growth = info.get("revenueGrowth")
        net_margin = info.get("profitMargins")

        if de and de > 20: 
            de = de / 100.0  # Normalized

        roe_pct = roe * 100 if roe is not None else None
        rev_growth_pct = rev_growth * 100 if rev_growth is not None else None
        net_margin_pct = net_margin * 100 if net_margin is not None else None

        # Fundamental Score
        fund_score = 0
        if pe and pe < 40: fund_score += 2
        if de is not None and de < 1.0: fund_score += 2.5
        if roe_pct and roe_pct > 12: fund_score += 2.5
        if rev_growth_pct and rev_growth_pct > 10: fund_score += 3

        # ─── 3. Final Rating & Verdict ──────────────────────────────
        total_score = tech_score + fund_score
        
        if total_score >= 15:
            verdict = "STRONG BUY (Perfect Alignment)"
        elif total_score >= 10:
            verdict = "ACCUMULATE / BUY (Good Setup)"
        elif total_score >= 6:
            verdict = "HOLD / WATCH (Wait for momentum)"
        else:
            verdict = "AVOID (Weak fundamentals or Downtrend)"

        # ─── 4. Trade Setup Levels ──────────────────────────────────
        stop_loss = round(cmp * 0.93, 2)     # 7% SL
        target1 = round(cmp * 1.08, 2)       # 8% Target 1
        target2 = round(cmp * 1.15, 2)       # 15% Target 2

        # ─── PRINT REPORT (Clean text to avoid console crashes) ──────
        print("\n" + "=" * 65)
        print(f"[+] STOCK ANALYSIS REPORT: {name} ({ticker})")
        print("=" * 65)
        print(f"Sector                 : {sector}")
        print(f"Market Cap             : Rs. {mkt_cap_cr:,.0f} Cr")
        print(f"Current Market Price   : Rs. {cmp:.2f}")
        print("-" * 65)

        # Technicals Table
        print("[*] TECHNICAL ANALYSIS:")
        print(f"  - RSI (14-Day)       : {rsi} ({'Neutral/Recovery' if rsi < 60 else 'Strong Momentum'})")
        print(f"  - Trend Status       : Price > EMA20 ({'YES' if cmp > ema20 else 'NO'}), Price > EMA50 ({'YES' if cmp > ema50 else 'NO'})")
        print(f"  - MACD Signal        : {'BULLISH Crossover' if macd_val > macd_sig else 'BEARISH / Weak'}")
        print(f"  - Volume Activity    : {vol_ratio}x of 20-day average volume")
        print("-" * 65)

        # Fundamentals Table
        print("[*] FUNDAMENTAL METRICS:")
        print(f"  - P/E Ratio          : {f'{pe:.2f}' if pe else 'N/A'}")
        print(f"  - Debt/Equity        : {f'{de:.2f}' if de is not None else 'N/A'}")
        print(f"  - Return on Equity   : {f'{roe_pct:.2f}%' if roe_pct else 'N/A'}")
        print(f"  - Revenue Growth YoY : {f'{rev_growth_pct:.2f}%' if rev_growth_pct else 'N/A'}")
        print(f"  - Net Profit Margin  : {f'{net_margin_pct:.2f}%' if net_margin_pct else 'N/A'}")
        print("-" * 65)

        # Verdict and Levels
        print("[#] VERDICT & TRADE PLAN:")
        print(f"  - Final Rating       : {verdict} (Score: {total_score}/20)")
        print(f"  - Recommendation     : Buy near Rs. {cmp:.2f}")
        print(f"  - Stop Loss (SL)     : Rs. {stop_loss:.2f} (7% risk)")
        print(f"  - Target 1 (Short)   : Rs. {target1:.2f} (8% profit)")
        print(f"  - Target 2 (Swing)   : Rs. {target2:.2f} (15% profit)")
        print("=" * 65 + "\n")

    except Exception as e:
        print(f"[-] Analysis fail ho gaya: {e}")

if __name__ == "__main__":
    run_analyzer()
