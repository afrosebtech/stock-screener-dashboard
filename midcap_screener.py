"""
=============================================================
  NSE/BSE Mid-Cap Stock Screener — screener.in Style
  Uses: yfinance, pandas, requests
=============================================================

Criteria (similar to screener.in Quality + Growth filters):
  ✅ P/E Ratio       : 5  < PE  < 35
  ✅ Debt-to-Equity  : D/E < 1.0  (low leverage)
  ✅ ROE             : ROE > 12%  (good returns)
  ✅ Revenue Growth  : > 10% YoY  (growing sales)
  ✅ Market Cap      : ₹5,000 Cr – ₹50,000 Cr (mid-cap range)
  ✅ Current Ratio   : > 1.0  (liquid enough)

Output: top_midcap_stocks.csv
"""

import yfinance as yf
import pandas as pd
import time
import logging
from datetime import datetime

# ─── Logging Setup ───────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ─── Screening Criteria ──────────────────────────────────────
CRITERIA = {
    "pe_min": 5,
    "pe_max": 35,
    "de_max": 1.0,          # Debt-to-Equity < 1
    "roe_min": 12.0,        # ROE > 12%
    "revenue_growth_min": 10.0,  # YoY Revenue Growth > 10%
    "market_cap_min_cr": 5_000,   # ₹ 5,000 Crore
    "market_cap_max_cr": 50_000,  # ₹ 50,000 Crore
    "current_ratio_min": 1.0,
}

# ─── NSE Mid-Cap Universe ────────────────────────────────────
# Nifty Midcap 150 representative tickers + additional mid-caps
# Format: SYMBOL.NS for NSE, SYMBOL.BO for BSE
NSE_MIDCAP_UNIVERSE = [
    # Nifty Midcap 150 (representative sample)
    "ABCAPITAL.NS", "ABFRL.NS", "ABIRLANUVO.NS", "ACC.NS", "AFFLE.NS",
    "AJANTPHARM.NS", "ALKEM.NS", "APOLLOHOSP.NS", "APOLLOTYRE.NS", "AARTIIND.NS",
    "ASTRAL.NS", "AUROPHARMA.NS", "BALKRISIND.NS", "BANDHANBNK.NS", "BATAINDIA.NS",
    "BAYERCROP.NS", "BHARATFORG.NS", "BHEL.NS", "BIRLACORPN.NS", "BLUEDART.NS",
    "BRIGADE.NS", "CAMS.NS", "CANFINHOME.NS", "CARBORUNIV.NS", "CASTROLIND.NS",
    "CEATLTD.NS", "CENTRALBK.NS", "CHAMBLFERT.NS", "CHOLAFIN.NS", "CIPLA.NS",
    "COFORGE.NS", "CROMPTON.NS", "CYIENT.NS", "DALBHARAT.NS", "DELTACORP.NS",
    "DIVISLAB.NS", "DIXON.NS", "DMART.NS", "EDELWEISS.NS", "ELGIEQUIP.NS",
    "EMAMILTD.NS", "ENDURANCE.NS", "ENGINERSIN.NS", "EQUITASBNK.NS", "ESCORTS.NS",
    "EXIDEIND.NS", "FEDERALBNK.NS", "FINPIPE.NS", "FLUOROCHEM.NS", "FORTIS.NS",
    "GAIL.NS", "GALAXYSURF.NS", "GLENMARK.NS", "GOCOLORS.NS", "GODREJIND.NS",
    "GOODYEAR.NS", "GRANULES.NS", "GRAPHITE.NS", "GRASIM.NS", "GSFC.NS",
    "GUJGASLTD.NS", "HAPPSTMNDS.NS", "HATSUN.NS", "HAVELLS.NS", "HBLPOWER.NS",
    "HDFCAMC.NS", "HDFCLIFE.NS", "HEROMOTOCO.NS", "HEXAWARE.NS", "HINDALCO.NS",
    "HINDCOPPER.NS", "HINDPETRO.NS", "HONASA.NS", "IBREALEST.NS", "ICICIPRULI.NS",
    "IDBI.NS", "IDFCFIRSTB.NS", "IEX.NS", "IFBIND.NS", "IIFL.NS",
    "INDHOTEL.NS", "INDIAMART.NS", "INDIGO.NS", "INDUSINDBK.NS", "INOXWIND.NS",
    "IOB.NS", "IPCALAB.NS", "IRB.NS", "IRCTC.NS", "IRFC.NS",
    "JBCHEPHARM.NS", "JKCEMENT.NS", "JKLAKSHMI.NS", "JKPAPER.NS", "JMFINANCIL.NS",
    "JSL.NS", "JSWENERGY.NS", "JUBLFOOD.NS", "JUBLINGREA.NS", "JUSTDIAL.NS",
    "KAJARIACER.NS", "KALPATPOWR.NS", "KARURVYSYA.NS", "KEI.NS", "KPIL.NS",
    "KRBL.NS", "KSCL.NS", "L&TFH.NS", "LAURUSLABS.NS", "LAXMIMACH.NS",
    "LICHSGFIN.NS", "LINDEINDIA.NS", "LTTS.NS", "LUXIND.NS", "MAHINDCIE.NS",
    "MARICO.NS", "MFSL.NS", "MINDAIND.NS", "MPHASIS.NS", "MRF.NS",
    "MUTHOOTFIN.NS", "NATCOPHARM.NS", "NAVINFLUOR.NS", "NAUKRI.NS", "NBCC.NS",
    "NESTLEIND.NS", "NETWORK18.NS", "NHPC.NS", "NILKAMAL.NS", "NMDC.NS",
    "NUVOCO.NS", "OFSS.NS", "OIL.NS", "ORIENTCEM.NS", "PAGEIND.NS",
    "PATANJALI.NS", "PERSISTENT.NS", "PETRONET.NS", "PFC.NS", "PFIZER.NS",
    "PNB.NS", "POLYCAB.NS", "POLYMED.NS", "POONAWALLA.NS", "PRESTIGE.NS",
    "PRINCEPIPE.NS", "PVRINOX.NS", "RADICO.NS", "RAILVIKAS.NS", "RAIN.NS",
    "RAMCOCEM.NS", "RATNAMANI.NS", "RCF.NS", "RECLTD.NS", "REDINGTON.NS",
    "RELAXO.NS", "REXNORD.NS", "RITES.NS", "ROUTE.NS", "SAFARI.NS",
    "SAIL.NS", "SANOFI.NS", "SBICARD.NS", "SBILIFE.NS", "SCHAEFFLER.NS",
    "SHREECEM.NS", "SHYAMMETL.NS", "SIEMENS.NS", "SJVN.NS", "SKFINDIA.NS",
    "SOBHA.NS", "SONACOMS.NS", "SRF.NS", "STARHEALTH.NS", "STLTECH.NS",
    "SUNDARAM.NS", "SUNPHARMA.NS", "SUPREMEIND.NS", "SUVENPHAR.NS", "SYMPHONY.NS",
    "TANLA.NS", "TATACOMM.NS", "TATAELXSI.NS", "TATAMTRDVR.NS", "TATAPOWER.NS",
    "TATASTLBSL.NS", "TCNSBRANDS.NS", "TEAMLEASE.NS", "THERMAX.NS", "TIMKEN.NS",
    "TITAGARH.NS", "TORNTPHARM.NS", "TRENT.NS", "TRITURBINE.NS", "TUBE.NS",
    "TVSHLTD.NS", "TVSMOTOR.NS", "UBL.NS", "UJJIVANSFB.NS", "UNIONBANK.NS",
    "UCOBANK.NS", "UTIAMC.NS", "VAIBHAVGBL.NS", "VGUARD.NS", "VINATIORGA.NS",
    "VOLTAS.NS", "VSTIND.NS", "WELSPUNLIV.NS", "WHIRLPOOL.NS", "WIPRO.NS",
    "ZEEL.NS", "ZENSARTECH.NS", "ZOMATO.NS", "ZYDUSLIFE.NS",
]

# ─── Helper: INR Conversion ──────────────────────────────────
def to_crore(value):
    """Convert raw value (in INR) to Crores."""
    if value is None:
        return None
    return value / 1e7   # 1 Crore = 10^7

# ─── Fetch & Parse Single Stock ──────────────────────────────
def fetch_stock_data(ticker: str) -> dict | None:
    """
    Fetch fundamental data for a single ticker.
    Returns a dict with screened metrics, or None on failure.
    """
    try:
        stock = yf.Ticker(ticker)
        info  = stock.info

        # ── Market Cap ────────────────────────────────────────
        mkt_cap_raw = info.get("marketCap")
        if not mkt_cap_raw:
            return None
        mkt_cap_cr = to_crore(mkt_cap_raw)

        # Mid-cap filter: ₹5,000 Cr – ₹50,000 Cr
        if not (CRITERIA["market_cap_min_cr"] <= mkt_cap_cr <= CRITERIA["market_cap_max_cr"]):
            return None

        # ── Core Fundamentals ─────────────────────────────────
        pe            = info.get("trailingPE")
        de            = info.get("debtToEquity")
        roe           = info.get("returnOnEquity")
        current_ratio = info.get("currentRatio")
        rev_growth    = info.get("revenueGrowth")   # decimal (e.g. 0.15 = 15%)
        eps           = info.get("trailingEps")
        price         = info.get("currentPrice") or info.get("regularMarketPrice")
        sector        = info.get("sector", "N/A")
        industry      = info.get("industry", "N/A")
        name          = info.get("longName", ticker)
        beta          = info.get("beta")
        div_yield     = info.get("dividendYield")
        gross_margin  = info.get("grossMargins")
        profit_margin = info.get("profitMargins")
        book_value    = info.get("bookValue")
        pb_ratio      = info.get("priceToBook")
        fifty_two_wk_high = info.get("fiftyTwoWeekHigh")
        fifty_two_wk_low  = info.get("fiftyTwoWeekLow")

        # ── D/E normalisation (yfinance gives D/E * 100 sometimes) ──
        if de is not None and de > 20:
            de = de / 100

        # ── ROE as % ──────────────────────────────────────────
        roe_pct        = roe * 100  if roe        is not None else None
        rev_growth_pct = rev_growth * 100 if rev_growth is not None else None
        gross_margin_pct  = gross_margin * 100  if gross_margin  is not None else None
        profit_margin_pct = profit_margin * 100 if profit_margin is not None else None
        div_yield_pct     = div_yield * 100     if div_yield     is not None else None

        return {
            "Ticker":             ticker,
            "Name":               name,
            "Sector":             sector,
            "Industry":           industry,
            "Price (₹)":          round(price, 2)         if price        else None,
            "Market Cap (₹ Cr)":  round(mkt_cap_cr, 0)   if mkt_cap_cr   else None,
            "P/E Ratio":          round(pe, 2)             if pe           else None,
            "P/B Ratio":          round(pb_ratio, 2)       if pb_ratio     else None,
            "Debt/Equity":        round(de, 2)             if de           else None,
            "ROE (%)":            round(roe_pct, 2)        if roe_pct      else None,
            "Revenue Growth (%)": round(rev_growth_pct, 2) if rev_growth_pct else None,
            "Gross Margin (%)":   round(gross_margin_pct, 2) if gross_margin_pct else None,
            "Profit Margin (%)":  round(profit_margin_pct, 2) if profit_margin_pct else None,
            "Current Ratio":      round(current_ratio, 2)  if current_ratio else None,
            "EPS (₹)":            round(eps, 2)            if eps          else None,
            "Book Value (₹)":     round(book_value, 2)     if book_value   else None,
            "Beta":               round(beta, 2)           if beta         else None,
            "Dividend Yield (%)": round(div_yield_pct, 2)  if div_yield_pct else None,
            "52W High (₹)":       round(fifty_two_wk_high, 2) if fifty_two_wk_high else None,
            "52W Low (₹)":        round(fifty_two_wk_low, 2)  if fifty_two_wk_low  else None,
        }

    except Exception as e:
        log.debug(f"  ⚠  {ticker}: {e}")
        return None


# ─── Apply Screener Filters ──────────────────────────────────
def passes_filter(row: dict) -> bool:
    """
    Returns True only if the stock passes ALL screener criteria.
    Missing values = auto-disqualify for that criterion.
    """
    pe  = row.get("P/E Ratio")
    de  = row.get("Debt/Equity")
    roe = row.get("ROE (%)")
    rg  = row.get("Revenue Growth (%)")
    cr  = row.get("Current Ratio")

    # P/E must be valid and in range
    if pe is None or not (CRITERIA["pe_min"] < pe < CRITERIA["pe_max"]):
        return False

    # Debt/Equity must be low
    if de is None or de > CRITERIA["de_max"]:
        return False

    # ROE must be strong
    if roe is None or roe < CRITERIA["roe_min"]:
        return False

    # Revenue growth must be positive
    if rg is None or rg < CRITERIA["revenue_growth_min"]:
        return False

    # Liquidity check
    if cr is None or cr < CRITERIA["current_ratio_min"]:
        return False

    return True


# ─── Scoring: Rank Passed Stocks ─────────────────────────────
def compute_score(row: dict) -> float:
    """
    Composite score for ranking (higher = better).
    Weights:  ROE 35% | Revenue Growth 25% | Low D/E 20% | Low P/E 20%
    """
    roe = row.get("ROE (%)") or 0
    rg  = row.get("Revenue Growth (%)") or 0
    de  = row.get("Debt/Equity") or 1
    pe  = row.get("P/E Ratio") or 35

    # Normalise P/E and D/E inversely (lower is better)
    pe_score = max(0, (35 - pe) / 30)   # 0-1 range
    de_score = max(0, (1 - de))          # 0-1 range

    score = (
        0.35 * min(roe / 40, 1)   +   # ROE cap at 40%
        0.25 * min(rg / 50, 1)    +   # Growth cap at 50%
        0.20 * de_score           +
        0.20 * pe_score
    )
    return round(score * 100, 2)


# ─── Main Runner ─────────────────────────────────────────────
def run_screener():
    log.info("=" * 60)
    log.info("  🔍 NSE/BSE Mid-Cap Stock Screener Starting...")
    log.info("=" * 60)
    log.info(f"  Universe size : {len(NSE_MIDCAP_UNIVERSE)} tickers")
    log.info(f"  Criteria      : PE {CRITERIA['pe_min']}–{CRITERIA['pe_max']} | "
             f"D/E < {CRITERIA['de_max']} | ROE > {CRITERIA['roe_min']}% | "
             f"Rev Growth > {CRITERIA['revenue_growth_min']}%")
    log.info("-" * 60)

    all_data    = []
    passed      = []
    failed_data = []

    for i, ticker in enumerate(NSE_MIDCAP_UNIVERSE, 1):
        log.info(f"  [{i:03d}/{len(NSE_MIDCAP_UNIVERSE)}] Fetching {ticker} ...")
        data = fetch_stock_data(ticker)

        if data is None:
            log.info(f"          ↳ Skipped (outside mid-cap range or no data)")
            time.sleep(0.3)   # polite delay
            continue

        all_data.append(data)

        if passes_filter(data):
            data["Score"] = compute_score(data)
            passed.append(data)
            log.info(f"          ✅ PASSED  | PE={data['P/E Ratio']} | "
                     f"D/E={data['Debt/Equity']} | ROE={data['ROE (%)']}% | "
                     f"RevG={data['Revenue Growth (%)']}%")
        else:
            failed_data.append(data)
            log.info(f"          ❌ Filtered out")

        time.sleep(0.4)   # avoid rate limiting

    # ── Sort by Score ─────────────────────────────────────────
    passed.sort(key=lambda x: x.get("Score", 0), reverse=True)
    top_stocks = passed[:30]

    log.info("\n" + "=" * 60)
    log.info(f"  📊 Results: {len(passed)} stocks passed filters")
    log.info(f"  🏆 Showing top {len(top_stocks)} by composite score")
    log.info("=" * 60)

    if not top_stocks:
        log.warning("  ⚠  No stocks passed all filters. Try relaxing criteria.")
        return

    # ── Save to CSV ───────────────────────────────────────────
    df = pd.DataFrame(top_stocks)

    # Reorder columns nicely
    col_order = [
        "Ticker", "Name", "Sector", "Industry",
        "Score",
        "Price (₹)", "Market Cap (₹ Cr)",
        "P/E Ratio", "P/B Ratio",
        "Debt/Equity", "ROE (%)", "Revenue Growth (%)",
        "Gross Margin (%)", "Profit Margin (%)",
        "Current Ratio", "EPS (₹)", "Book Value (₹)",
        "Beta", "Dividend Yield (%)",
        "52W High (₹)", "52W Low (₹)",
    ]
    # Only keep columns that exist
    col_order = [c for c in col_order if c in df.columns]
    df = df[col_order]

    timestamp  = datetime.now().strftime("%Y%m%d_%H%M")
    csv_file   = f"top_midcap_stocks_{timestamp}.csv"
    df.to_csv(csv_file, index=False, encoding="utf-8-sig")

    log.info(f"\n  💾 Saved → {csv_file}")
    log.info("\n  🏅 Top 10 Stocks Preview:")
    log.info("-" * 60)

    preview_cols = ["Ticker", "Score", "P/E Ratio", "Debt/Equity",
                    "ROE (%)", "Revenue Growth (%)"]
    preview_cols = [c for c in preview_cols if c in df.columns]
    print(df[preview_cols].head(10).to_string(index=False))

    log.info("\n" + "=" * 60)
    log.info("  ✅ Screener complete!")
    log.info("=" * 60)


# ─── Entry Point ─────────────────────────────────────────────
if __name__ == "__main__":
    run_screener()
