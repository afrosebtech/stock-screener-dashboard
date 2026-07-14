"""
=============================================================
  NSE All-Cap Stock Screener — Large + Mid + Small Cap
  Covers: Nifty 50, Nifty Next 50, Midcap 150, Smallcap 250
=============================================================
  Run modes:
    python allcap_screener.py --cap all       (default, all caps)
    python allcap_screener.py --cap large
    python allcap_screener.py --cap mid
    python allcap_screener.py --cap small
=============================================================
"""

import yfinance as yf
import pandas as pd
import time
import logging
import argparse
from datetime import datetime

# ─── Logging ─────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ─── Market Cap Bands (₹ Crore) ──────────────────────────────
CAP_BANDS = {
    "large": {"min": 50_000,  "max": 99_999_999},   # > ₹50,000 Cr
    "mid":   {"min":  5_000,  "max":    50_000},    # ₹5K – ₹50K Cr
    "small": {"min":    500,  "max":     5_000},    # ₹500 – ₹5K Cr
}

# ─── Screening Criteria per Cap ──────────────────────────────
CRITERIA = {
    "large": {
        "pe_min": 5,   "pe_max": 40,
        "de_max": 1.5,
        "roe_min": 10.0,
        "revenue_growth_min": 8.0,
        "current_ratio_min": 0.8,
    },
    "mid": {
        "pe_min": 5,   "pe_max": 35,
        "de_max": 1.0,
        "roe_min": 12.0,
        "revenue_growth_min": 10.0,
        "current_ratio_min": 1.0,
    },
    "small": {
        "pe_min": 5,   "pe_max": 30,
        "de_max": 0.75,
        "roe_min": 15.0,
        "revenue_growth_min": 15.0,
        "current_ratio_min": 1.2,
    },
}

# ═══════════════════════════════════════════════════════════════
#  STOCK UNIVERSES
# ═══════════════════════════════════════════════════════════════

# ── LARGE CAP: Nifty 50 + Nifty Next 50 ─────────────────────
LARGE_CAP = [
    # Nifty 50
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
    # Nifty Next 50
    "ABB.NS","ADANIGREEN.NS","ADANITRANS.NS","ALKEM.NS","AMBUJACEM.NS",
    "AUROPHARMA.NS","BAJAJHLDNG.NS","BANKBARODA.NS","BEL.NS","BERGEPAINT.NS",
    "BIOCON.NS","BOSCHLTD.NS","CANFINFINANCE.NS","CHOLAFIN.NS","COLPAL.NS",
    "DABUR.NS","DLF.NS","GAIL.NS","GODREJCP.NS","GODREJPROP.NS",
    "HAVELLS.NS","ICICIPRULI.NS","INDUSTOWER.NS","IRCTC.NS","IRFC.NS",
    "JINDALSTEL.NS","LICHSGFIN.NS","LUPIN.NS","MARICO.NS","MAXHEALTH.NS",
    "MCDOWELL-N.NS","MUTHOOTFIN.NS","NAUKRI.NS","NMDC.NS","OBEROIRLTY.NS",
    "OFSS.NS","PAGEIND.NS","PEL.NS","PIDILITIND.NS","PFC.NS",
    "RECLTD.NS","SAIL.NS","SIEMENS.NS","SRF.NS","TATAPOWER.NS",
    "TORNTPHARM.NS","TRENT.NS","TVSHLTD.NS","UBL.NS","VEDL.NS",
]

# ── MID CAP: Nifty Midcap 150 ────────────────────────────────
MID_CAP = [
    "ABCAPITAL.NS","ABFRL.NS","ACC.NS","AFFLE.NS","AJANTPHARM.NS",
    "APOLLOTYRE.NS","AARTIIND.NS","ASTRAL.NS","BALKRISIND.NS","BANDHANBNK.NS",
    "BATAINDIA.NS","BAYERCROP.NS","BHARATFORG.NS","BHEL.NS","BRIGADE.NS",
    "CAMS.NS","CANFINHOME.NS","CARBORUNIV.NS","CASTROLIND.NS","CEATLTD.NS",
    "CENTRALBK.NS","CHAMBLFERT.NS","COFORGE.NS","CROMPTON.NS","CYIENT.NS",
    "DALBHARAT.NS","DIXON.NS","DMART.NS","EDELWEISS.NS","ELGIEQUIP.NS",
    "EMAMILTD.NS","ENDURANCE.NS","ESCORTS.NS","EXIDEIND.NS","FEDERALBNK.NS",
    "FLUOROCHEM.NS","FORTIS.NS","GALAXYSURF.NS","GLENMARK.NS","GODREJIND.NS",
    "GRANULES.NS","GRAPHITE.NS","GSFC.NS","GUJGASLTD.NS","HAPPSTMNDS.NS",
    "HATSUN.NS","HDFCAMC.NS","HEXAWARE.NS","HINDCOPPER.NS","HINDPETRO.NS",
    "IBREALEST.NS","IDBI.NS","IDFCFIRSTB.NS","IEX.NS","IIFL.NS",
    "INDHOTEL.NS","INDIAMART.NS","INDIGO.NS","INOXWIND.NS","IOB.NS",
    "IPCALAB.NS","IRB.NS","JBCHEPHARM.NS","JKCEMENT.NS","JKLAKSHMI.NS",
    "JKPAPER.NS","JMFINANCIL.NS","JSL.NS","JSWENERGY.NS","JUBLFOOD.NS",
    "JUBLINGREA.NS","JUSTDIAL.NS","KAJARIACER.NS","KALPATPOWR.NS",
    "KARURVYSYA.NS","KEI.NS","KPIL.NS","KRBL.NS","LAURUSLABS.NS",
    "LAXMIMACH.NS","LINDEINDIA.NS","LTTS.NS","LUXIND.NS","MAHINDCIE.NS",
    "MFSL.NS","MINDAIND.NS","MPHASIS.NS","MRF.NS","NATCOPHARM.NS",
    "NAVINFLUOR.NS","NBCC.NS","NETWORK18.NS","NHPC.NS","NILKAMAL.NS",
    "NUVOCO.NS","OIL.NS","ORIENTCEM.NS","PATANJALI.NS","PERSISTENT.NS",
    "PETRONET.NS","PFIZER.NS","PNB.NS","POLYCAB.NS","POLYMED.NS",
    "POONAWALLA.NS","PRESTIGE.NS","PRINCEPIPE.NS","PVRINOX.NS","RADICO.NS",
    "RAILVIKAS.NS","RAIN.NS","RAMCOCEM.NS","RATNAMANI.NS","RCF.NS",
    "REDINGTON.NS","RELAXO.NS","RITES.NS","ROUTE.NS","SAFARI.NS",
    "SANOFI.NS","SBICARD.NS","SCHAEFFLER.NS","SHREECEM.NS","SHYAMMETL.NS",
    "SJVN.NS","SKFINDIA.NS","SOBHA.NS","SONACOMS.NS","STARHEALTH.NS",
    "STLTECH.NS","SUPREMEIND.NS","SYMPHONY.NS","TANLA.NS","TATACOMM.NS",
    "TATAELXSI.NS","TCNSBRANDS.NS","TEAMLEASE.NS","THERMAX.NS","TIMKEN.NS",
    "TITAGARH.NS","TRITURBINE.NS","TVSHLTD.NS","UJJIVANSFB.NS","UNIONBANK.NS",
    "UCOBANK.NS","UTIAMC.NS","VGUARD.NS","VINATIORGA.NS","VOLTAS.NS",
    "WELSPUNLIV.NS","WHIRLPOOL.NS","ZEEL.NS","ZENSARTECH.NS","ZYDUSLIFE.NS",
]

# ── SMALL CAP: Nifty Smallcap 250 (representative sample) ───
SMALL_CAP = [
    "AAKASH.NS","AARTIDRUGS.NS","AARTIPHARM.NS","ACCELYA.NS","ACE.NS",
    "AGROPHOS.NS","AJMERA.NS","AKZOINDIA.NS","AMARAJABAT.NS","AMBER.NS",
    "AMBIKCO.NS","ANANTRAJ.NS","ANGELONE.NS","ANURAS.NS","APARINDS.NS",
    "APTUS.NS","ARVINDFASN.NS","ASAHIINDIA.NS","ASTRAZEN.NS","AVANTIFEED.NS",
    "BALAMINES.NS","BALMLAWRIE.NS","BATA.NS","BECTORFOOD.NS","BEML.NS",
    "BIKAJI.NS","BIRLATYRES.NS","BLUESTARCO.NS","BORORENEW.NS","CAMS.NS",
    "CAMPUS.NS","CARTRADE.NS","CDSL.NS","CENTURYPLY.NS","CENTURYTEX.NS",
    "CHALET.NS","CLEAN.NS","CLEANSCI.NS","CLNINDIA.NS","COCHINSHIP.NS",
    "CONCORDBIO.NS","CONFIPET.NS","CPSEETF.NS","CRAFTSMAN.NS","CRISIL.NS",
    "DATAMATICS.NS","DBREALTY.NS","DCB.NS","DEEPAKFERT.NS","DEEPAKNTR.NS",
    "DFMFOODS.NS","DHANI.NS","DIAMONDYD.NS","DODLA.NS","DREDGECORP.NS",
    "EIDPARRY.NS","ELDEHSG.NS","ELECON.NS","ELGIEQUIP.NS","EPIGRAL.NS",
    "EQUITASBNK.NS","ERIS.NS","ESABINDIA.NS","ESTER.NS","ETHOS.NS",
    "EUREKAFORBE.NS","FINEORG.NS","FINOFINANCE.NS","FLAIR.NS","GALAXYSURF.NS",
    "GARFIBRES.NS","GATEWAY.NS","GHCL.NS","GMRINFRA.NS","GNFC.NS",
    "GOCOLORS.NS","GODREJAGRO.NS","GREENPANEL.NS","GRINDWELL.NS","GRMOVER.NS",
    "GTPL.NS","HARDWYN.NS","HERITGFOOD.NS","HGINFRA.NS","HIMATSEIDE.NS",
    "HINDCOPPER.NS","HLEGLAS.NS","HMVL.NS","HONAUT.NS","IGPL.NS",
    "IITL.NS","INDOCO.NS","INDOSTAR.NS","INFIBEAM.NS","INNOVACAP.NS",
    "INTELLECT.NS","IONEXCHANG.NS","ITDCEM.NS","JASH.NS","JAYNECOIND.NS",
    "JBL.NS","JBMA.NS","JETFREIGHT.NS","JHS.NS","JINDALSAW.NS",
    "JMT.NS","JNKINDIA.NS","JOHNSONCONT.NS","JPOLYINVST.NS","JSWHL.NS",
    "JUGSHIL.NS","KALPATPOWR.NS","KANSAINER.NS","KARDA.NS","KDDL.NS",
    "KENNAMET.NS","KESORAMIND.NS","KFINTECH.NS","KHADIM.NS","KHAITANELE.NS",
    "KIRIIND.NS","KITEX.NS","KMB.NS","KNRCON.NS","KOLTEPATIL.NS",
    "KPITTECH.NS","KRSNAA.NS","KSENGINE.NS","LANCER.NS","LATENTVIEW.NS",
    "LCCINFOTEC.NS","LEMONTREE.NS","LGBBROSLTD.NS","LINC.NS","LLOYDSME.NS",
    "LOKESHM.NS","LSIL.NS","LUXIND.NS","MANAPPURAM.NS","MARATHON.NS",
    "MASKINVEST.NS","MEDANTA.NS","MEDICAMEN.NS","MEDPLUS.NS","MEGH.NS",
    "METROBRAND.NS","MHRIL.NS","MIDHANI.NS","MINDA.NS","MITCON.NS",
    "MKCL.NS","MNFL.NS","MOIL.NS","MOLDTKPAC.NS","MOTOGENFIN.NS",
    "MPSLTD.NS","MRPL.NS","MSTCLTD.NS","MUKTAARTS.NS","NAVA.NS",
    "NAVNETEDUL.NS","NDGL.NS","NDTV.NS","NELCO.NS","NETWORK18.NS",
    "NEWGEN.NS","NESCO.NS","NIITLTD.NS","NIITMTS.NS","NOCIL.NS",
    "NRBBEARING.NS","NSLNISP.NS","NUVAMA.NS","OMINFRAL.NS","OPTIEMUS.NS",
    "ORIENTBELL.NS","ORIENT.NS","PATELENG.NS","PAYTM.NS","PBAINFRA.NS",
    "PNCINFRA.NS","POWERINDIA.NS","PPAP.NS","PRECAM.NS","PRICOLLTD.NS",
    "PRINCEPIPE.NS","PRSMJOHNSN.NS","PSB.NS","PSPPROJECT.NS","PTCIL.NS",
    "QUICKHEAL.NS","RADIANTCMS.NS","RAJESHEXPO.NS","RAJRATAN.NS","RANEHOLDIN.NS",
    "RAYMOND.NS","RPGLIFE.NS","RRKABEL.NS","RSYSTEMS.NS","RUBYMILLS.NS",
    "RUSHIL.NS","SAGCEM.NS","SANDESH.NS","SANGHIIND.NS","SANGINITA.NS",
    "SANSTAR.NS","SAPPHIRE.NS","SAREGAMA.NS","SBFC.NS","SBICARD.NS",
    "SEPC.NS","SEQUENT.NS","SHARDACROP.NS","SHARDAMOTR.NS","SHAREINDIA.NS",
    "SHREEPUSHK.NS","SHRIRAMPPS.NS","SHYAMCENT.NS","SIGACHI.NS","SIRCA.NS",
    "SKIPPER.NS","SMARTLINK.NS","SMLISUZU.NS","SNOWMAN.NS","SOLARA.NS",
    "SORILINFRA.NS","SOTL.NS","SPANDANA.NS","SPICEJET.NS","SPORTKING.NS",
    "SSWL.NS","STAR.NS","STCINDIA.NS","STEELXIND.NS","SUBEXLTD.NS",
    "SUBROS.NS","SUDARSCHEM.NS","SUMICHEM.NS","SUPRIYA.NS","SUVENPHAR.NS",
    "SWELECTES.NS","SWSOLAR.NS","SYMPHONY.NS","TAJGVK.NS","TALBROAUTO.NS",
    "TANLA.NS","TASTYBITE.NS","TATACHEM.NS","TATATECH.NS","THANGAMAYL.NS",
    "THOMASCOOK.NS","TIINDIA.NS","TIMKEN.NS","TIPSINDLTD.NS","TITAN.NS",
    "TPWML.NS","TRIL.NS","UGARSUGAR.NS","UNIVASTU.NS","USHAMART.NS",
    "UTIAMC.NS","V2RETAIL.NS","VAIBHAVGBL.NS","VAKRANGEE.NS","VALIANTORG.NS",
    "VARDHACRLC.NS","VARROC.NS","VASAN.NS","VGUARD.NS","VIDHI.NS",
    "VIKASECO.NS","VINATIORGA.NS","VIPCLOTHNG.NS","VIPIND.NS","VISHNU.NS",
    "VMART.NS","VSTTILLERS.NS","WABAG.NS","WELCORP.NS","WESTLIFE.NS",
    "WIPL.NS","WONDERLA.NS","XCHANGING.NS","XPROINDIA.NS","YASHO.NS",
    "YATHARTH.NS","ZAGGLE.NS","ZEEL.NS","ZENTEC.NS","ZFCVINDIA.NS",
]

# ─── Helper ──────────────────────────────────────────────────
def to_crore(val):
    return val / 1e7 if val else None

def detect_cap(mkt_cap_cr):
    if mkt_cap_cr >= CAP_BANDS["large"]["min"]:
        return "Large Cap"
    elif mkt_cap_cr >= CAP_BANDS["mid"]["min"]:
        return "Mid Cap"
    elif mkt_cap_cr >= CAP_BANDS["small"]["min"]:
        return "Small Cap"
    else:
        return "Micro Cap"

# ─── Fetch Single Stock ───────────────────────────────────────
def fetch_stock_data(ticker: str) -> dict | None:
    try:
        info = yf.Ticker(ticker).info
        mkt_cap_cr = to_crore(info.get("marketCap"))
        if not mkt_cap_cr or mkt_cap_cr < 500:
            return None

        roe        = info.get("returnOnEquity")
        de         = info.get("debtToEquity")
        rev_growth = info.get("revenueGrowth")
        pe         = info.get("trailingPE")
        cr         = info.get("currentRatio")
        pm         = info.get("profitMargins")
        gm         = info.get("grossMargins")
        pb         = info.get("priceToBook")
        eps        = info.get("trailingEps")
        price      = info.get("currentPrice") or info.get("regularMarketPrice")
        beta       = info.get("beta")
        div        = info.get("dividendYield")
        bv         = info.get("bookValue")
        hi52       = info.get("fiftyTwoWeekHigh")
        lo52       = info.get("fiftyTwoWeekLow")

        if de and de > 20:
            de = de / 100

        def pct(v): return round(v * 100, 2) if v is not None else None
        def r(v, n=2): return round(v, n) if v is not None else None

        return {
            "Ticker":             ticker,
            "Name":               info.get("longName", ticker),
            "Cap Type":           detect_cap(mkt_cap_cr),
            "Sector":             info.get("sector", "N/A"),
            "Industry":           info.get("industry", "N/A"),
            "Price (₹)":          r(price),
            "Market Cap (₹ Cr)":  r(mkt_cap_cr, 0),
            "P/E Ratio":          r(pe),
            "P/B Ratio":          r(pb),
            "Debt/Equity":        r(de),
            "ROE (%)":            pct(roe),
            "Revenue Growth (%)": pct(rev_growth),
            "Profit Margin (%)":  pct(pm),
            "Gross Margin (%)":   pct(gm),
            "Current Ratio":      r(cr),
            "EPS (₹)":            r(eps),
            "Book Value (₹)":     r(bv),
            "Beta":               r(beta),
            "Dividend Yield (%)": pct(div),
            "52W High (₹)":       r(hi52),
            "52W Low (₹)":        r(lo52),
        }
    except Exception as e:
        log.debug(f"  ⚠ {ticker}: {e}")
        return None

# ─── Apply Criteria per Cap Type ─────────────────────────────
def passes_filter(row: dict) -> bool:
    cap_type = row.get("Cap Type", "")
    if   "Large" in cap_type: c = CRITERIA["large"]
    elif "Mid"   in cap_type: c = CRITERIA["mid"]
    elif "Small" in cap_type: c = CRITERIA["small"]
    else: return False

    pe  = row.get("P/E Ratio")
    de  = row.get("Debt/Equity")
    roe = row.get("ROE (%)")
    rg  = row.get("Revenue Growth (%)")
    cr  = row.get("Current Ratio")

    if pe  is None or not (c["pe_min"] < pe < c["pe_max"]): return False
    if de  is None or de > c["de_max"]:                      return False
    if roe is None or roe < c["roe_min"]:                    return False
    if rg  is None or rg < c["revenue_growth_min"]:          return False
    if cr  is None or cr < c["current_ratio_min"]:           return False
    return True

# ─── Composite Score ──────────────────────────────────────────
def compute_score(row: dict) -> float:
    roe = row.get("ROE (%)") or 0
    rg  = row.get("Revenue Growth (%)") or 0
    de  = row.get("Debt/Equity") or 1
    pe  = row.get("P/E Ratio") or 35
    pm  = row.get("Profit Margin (%)") or 0

    score = (
        0.30 * min(roe / 40, 1)  +
        0.25 * min(rg  / 50, 1)  +
        0.20 * max(0, (1 - de))  +
        0.15 * max(0, (40 - pe) / 35) +
        0.10 * min(pm  / 30, 1)
    )
    return round(score * 100, 2)

# ─── Main ─────────────────────────────────────────────────────
def run_screener(cap_filter: str = "all"):
    # Build universe
    universes = []
    if cap_filter in ("all", "large"): universes += [(t, "large") for t in LARGE_CAP]
    if cap_filter in ("all", "mid"):   universes += [(t, "mid")   for t in MID_CAP]
    if cap_filter in ("all", "small"): universes += [(t, "small") for t in SMALL_CAP]

    # Deduplicate
    seen = set()
    unique = []
    for item in universes:
        if item[0] not in seen:
            seen.add(item[0])
            unique.append(item)

    log.info("=" * 65)
    log.info("  🔍 NSE All-Cap Stock Screener")
    log.info("=" * 65)
    log.info(f"  Filter: {cap_filter.upper()} CAP")
    log.info(f"  Universe: {len(unique)} unique tickers")
    log.info("  Criteria:")
    for cap, c in CRITERIA.items():
        if cap_filter in ("all", cap):
            log.info(f"    [{cap.upper()}] PE {c['pe_min']}–{c['pe_max']} | "
                     f"D/E<{c['de_max']} | ROE>{c['roe_min']}% | "
                     f"RevG>{c['revenue_growth_min']}%")
    log.info("-" * 65)

    passed = []
    errors = 0

    for i, (ticker, _) in enumerate(unique, 1):
        log.info(f"  [{i:03d}/{len(unique)}] {ticker} ...")
        data = fetch_stock_data(ticker)

        if data is None:
            log.info(f"         ↳ No data / Micro-cap skip")
            errors += 1
            time.sleep(0.3)
            continue

        cap_label = data["Cap Type"]

        if passes_filter(data):
            data["Score"] = compute_score(data)
            passed.append(data)
            log.info(f"         ✅ PASS [{cap_label}] | "
                     f"PE={data['P/E Ratio']} | D/E={data['Debt/Equity']} | "
                     f"ROE={data['ROE (%)']}% | RevG={data['Revenue Growth (%)']}%")
        else:
            log.info(f"         ❌ Filtered [{cap_label}]")

        time.sleep(0.4)

    # Sort & top 30
    passed.sort(key=lambda x: x.get("Score", 0), reverse=True)
    top = passed[:30]

    log.info("\n" + "=" * 65)
    log.info(f"  📊 Total passed: {len(passed)}  |  Showing top {len(top)}")
    log.info("=" * 65)

    if not top:
        log.warning("  ⚠  No stocks passed. Try relaxing criteria.")
        return

    df = pd.DataFrame(top)
    col_order = [
        "Ticker","Name","Cap Type","Sector","Industry","Score",
        "Price (₹)","Market Cap (₹ Cr)",
        "P/E Ratio","P/B Ratio","Debt/Equity","ROE (%)","Revenue Growth (%)",
        "Profit Margin (%)","Gross Margin (%)","Current Ratio",
        "EPS (₹)","Book Value (₹)","Beta","Dividend Yield (%)",
        "52W High (₹)","52W Low (₹)",
    ]
    df = df[[c for c in col_order if c in df.columns]]

    ts  = datetime.now().strftime("%Y%m%d_%H%M")
    out = f"screener_{cap_filter}cap_{ts}.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")

    log.info(f"\n  💾 Saved → {out}")
    log.info("\n  🏅 Top 15 Preview:")
    log.info("-" * 65)
    preview = ["Ticker","Cap Type","Score","P/E Ratio","ROE (%)","Revenue Growth (%)"]
    print(df[[c for c in preview if c in df.columns]].head(15).to_string(index=False))
    log.info("\n  ✅ Done!")

# ─── CLI ──────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NSE All-Cap Screener")
    parser.add_argument(
        "--cap",
        choices=["all", "large", "mid", "small"],
        default="all",
        help="Which cap to screen (default: all)",
    )
    args = parser.parse_args()
    run_screener(args.cap)
