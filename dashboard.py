"""
=============================================================
  NSE Swing Trading Web Dashboard 📈 (Streamlit UI)
  Combines: Analyzer, Screener, Risk Calculator, Paper Portfolio
=============================================================
"""

import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime, timedelta

# Page config
st.set_page_config(
    page_title="Indian Stock Screener & Tracker",
    page_icon="📈",
    layout="wide"
)

PORTFOLIO_FILE = "paper_portfolio.json"

# ═══════════════════════════════════════════════════════════════
#  COMMON FUNCTIONS (TECHNICALS & Dbs)
# ═══════════════════════════════════════════════════════════════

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

def load_portfolio():
    if not os.path.exists(PORTFOLIO_FILE):
        return {"active_trades": [], "closed_trades": []}
    try:
        with open(PORTFOLIO_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {"active_trades": [], "closed_trades": []}

def save_portfolio(portfolio):
    with open(PORTFOLIO_FILE, "w") as f:
        json.dump(portfolio, f, indent=4)

# Universes for the screener
LARGE_CAP = ["ADANIENT.NS","ADANIPORTS.NS","APOLLOHOSP.NS","ASIANPAINT.NS","AXISBANK.NS","BAJAJ-AUTO.NS","BAJFINANCE.NS","BAJAJFINSV.NS","BPCL.NS","BHARTIARTL.NS","BRITANNIA.NS","CIPLA.NS","COALINDIA.NS","DIVISLAB.NS","DRREDDY.NS","EICHERMOT.NS","GRASIM.NS","HCLTECH.NS","HDFCBANK.NS","HDFCLIFE.NS","HEROMOTOCO.NS","HINDALCO.NS","HINDUNILVR.NS","ICICIBANK.NS","ITC.NS","INDUSINDBK.NS","INFY.NS","JSWSTEEL.NS","KOTAKBANK.NS","LT.NS","M&M.NS","MARUTI.NS","NESTLEIND.NS","NTPC.NS","ONGC.NS","POWERGRID.NS","RELIANCE.NS","SBILIFE.NS","SBIN.NS","SUNPHARMA.NS","TCS.NS","TATACONSUM.NS","TATAMOTORS.NS","TATASTEEL.NS","TECHM.NS","TITAN.NS","ULTRACEMCO.NS","WIPRO.NS","ZOMATO.NS","SHRIRAMFIN.NS"]
MID_CAP = ["ABCAPITAL.NS","AFFLE.NS","AJANTPHARM.NS","APOLLOTYRE.NS","ASTRAL.NS","BALKRISIND.NS","BATAINDIA.NS","BHARATFORG.NS","BRIGADE.NS","CAMS.NS","CEATLTD.NS","COFORGE.NS","CROMPTON.NS","CYIENT.NS","DALBHARAT.NS","DIXON.NS","EMAMILTD.NS","ESCORTS.NS","EXIDEIND.NS","FEDERALBNK.NS","FORTIS.NS","GRANULES.NS","HAPPSTMNDS.NS","HDFCAMC.NS","IEX.NS","INDHOTEL.NS","INDIAMART.NS","IPCALAB.NS","JKCEMENT.NS","JSWENERGY.NS","JUBLFOOD.NS","KAJARIACER.NS","KEI.NS","KPIL.NS","KPITTECH.NS","LAURUSLABS.NS","LTTS.NS","MPHASIS.NS","NATCOPHARM.NS","NBCC.NS","PATANJALI.NS","PERSISTENT.NS","POLYCAB.NS","PRESTIGE.NS","PVRINOX.NS","RADICO.NS","RAMCOCEM.NS","RATNAMANI.NS","REDINGTON.NS","RITES.NS","SAFARI.NS","SBICARD.NS","SONACOMS.NS","STARHEALTH.NS","SUPRIYA.NS","PRICOLLTD.NS","TATAELXSI.NS","THERMAX.NS","TITAGARH.NS","VOLTAS.NS","ZENSARTECH.NS","IDFCFIRSTB.NS","BANDHANBNK.NS"]
SMALL_CAP = ["ANGELONE.NS","CDSL.NS","DEEPAKNTR.NS","FINEORG.NS","GALAXYSURF.NS","GRINDWELL.NS","INTELLECT.NS","IONEXCHANG.NS","KFINTECH.NS","KNRCON.NS","LATENTVIEW.NS","MANAPPURAM.NS","MEDPLUS.NS","MOIL.NS","NEWGEN.NS","NIITMTS.NS","NOCIL.NS","NUVAMA.NS","PNCINFRA.NS","RAYMOND.NS","SAREGAMA.NS","SBFC.NS","SHAREINDIA.NS","SKIPPER.NS","SPANDANA.NS","SUBROS.NS"]

# ═══════════════════════════════════════════════════════════════
#  UI STRUCTURE
# ═══════════════════════════════════════════════════════════════

st.title("🇮🇳 Indian Stock Market Hub")
st.markdown("Your **All-in-One Dashboard** for Technical & Fundamental Stock Analysis, Swing Screening, and Paper Trading Tracker.")
st.write("---")

tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Single Stock Analyzer",
    "⚡ Swing Screener",
    "🧮 Risk & Position Sizer",
    "📊 Paper Trading Portfolio"
])

# ═══════════════════════════════════════════════════════════════
#  TAB 1: SINGLE STOCK ANALYZER
# ═══════════════════════════════════════════════════════════════
with tab1:
    st.header("Stock X-Ray Report")
    symbol = st.text_input("Enter NSE/BSE Stock Symbol (e.g. TCS, RELIANCE, REDINGTON):", "REDINGTON").strip().upper()
    
    if symbol:
        ticker = symbol if symbol.endswith((".NS", ".BO")) else f"{symbol}.NS"
        
        if st.button("Analyze Stock", key="btn_analyze"):
            with st.spinner(f"Fetching real-time data for {ticker}..."):
                try:
                    stock = yf.Ticker(ticker)
                    info = stock.info
                    
                    cmp = info.get("currentPrice") or info.get("regularMarketPrice")
                    if not cmp:
                        st.error("Error: Could not retrieve stock price. Please verify the symbol.")
                    else:
                        name = info.get("longName", ticker)
                        sector = info.get("sector", "N/A")
                        industry = info.get("industry", "N/A")
                        mkt_cap_cr = (info.get("marketCap", 0)) / 1e7
                        
                        # Hist data for technicals
                        end_date = datetime.now()
                        start_date = end_date - timedelta(days=180)
                        hist = stock.history(start=start_date.strftime("%Y-%m-%d"),
                                              end=end_date.strftime("%Y-%m-%d"),
                                              interval="1d")
                        if hist.empty or len(hist) < 40:
                            st.error("Error: Stock ka data fetch nahi ho paya. Ticker check karein ya market holiday/delisting issues check karein.")
                            st.stop()
                            
                        close = hist["Close"]
                        volume = hist["Volume"]
                        
                        # Technical indicators
                        rsi = calc_rsi(close)
                        ema20 = calc_ema(close, 20)
                        ema50 = calc_ema(close, 50)
                        macd_val, macd_sig, macd_hist = calc_macd(close)
                        avg_vol = float(volume.tail(20).mean())
                        vol_ratio = round(float(volume.iloc[-1]) / avg_vol, 2) if avg_vol > 0 else 0
                        
                        # Score technicals
                        t_score = 0
                        if 40 <= rsi <= 65: t_score += 2
                        if cmp > ema20: t_score += 2
                        if cmp > ema50: t_score += 2
                        if macd_val > macd_sig: t_score += 2
                        if vol_ratio > 1.2: t_score += 2
                        
                        # Fundamentals
                        pe = info.get("trailingPE")
                        de = info.get("debtToEquity")
                        if de and de > 20: de = de / 100.0
                        roe = info.get("returnOnEquity")
                        roe_pct = roe * 100 if roe is not None else None
                        rev_growth = info.get("revenueGrowth")
                        rev_growth_pct = rev_growth * 100 if rev_growth is not None else None
                        npm = info.get("profitMargins")
                        npm_pct = npm * 100 if npm is not None else None
                        
                        # Score fundamentals
                        f_score = 0
                        if pe and pe < 40: f_score += 2
                        if de is not None and de < 1.0: f_score += 2.5
                        if roe_pct and roe_pct > 12: f_score += 2.5
                        if rev_growth_pct and rev_growth_pct > 10: f_score += 3
                        
                        total_score = t_score + f_score
                        
                        # Verdict
                        if total_score >= 15:
                            verdict, color = "🔥 STRONG BUY (Perfect Alignment)", "green"
                        elif total_score >= 10:
                            verdict, color = "✅ ACCUMULATE / BUY (Good Setup)", "green"
                        elif total_score >= 6:
                            verdict, color = "👀 HOLD / WATCH (Wait for momentum)", "orange"
                        else:
                            verdict, color = "⚠️ AVOID (Weak Setup / Downtrend)", "red"
                            
                        # Buy plan levels
                        stop_loss = round(cmp * 0.93, 2)
                        target1 = round(cmp * 1.08, 2)
                        target2 = round(cmp * 1.15, 2)
                        
                        # Columns layout for metrics
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.subheader("Profile & Fundamentals")
                            st.write(f"**Company Name:** {name}")
                            st.write(f"**Sector:** {sector} | **Industry:** {industry}")
                            st.write(f"**Market Cap:** ₹ {mkt_cap_cr:,.0f} Cr")
                            st.write(f"**Current Price (CMP):** ₹ {cmp:,.2f}")
                            
                            st.write("---")
                            st.write(f"**P/E Ratio:** {f'{pe:.2f}' if pe else 'N/A'}")
                            st.write(f"**Debt/Equity:** {f'{de:.2f}' if de is not None else 'N/A'}")
                            st.write(f"**Return on Equity (ROE):** {f'{roe_pct:.2f}%' if roe_pct else 'N/A'}")
                            st.write(f"**Revenue Growth YoY:** {f'{rev_growth_pct:.2f}%' if rev_growth_pct else 'N/A'}")
                            st.write(f"**Net Profit Margin:** {f'{npm_pct:.2f}%' if npm_pct else 'N/A'}")
                            
                        with col2:
                            st.subheader("Technical Analysis")
                            st.write(f"**RSI (14-Day):** {rsi}")
                            st.write(f"**Price > EMA20:** {'Yes' if cmp > ema20 else 'No'} (EMA20: ₹ {ema20:.2f})")
                            st.write(f"**Price > EMA50:** {'Yes' if cmp > ema50 else 'No'} (EMA50: ₹ {ema50:.2f})")
                            st.write(f"**MACD Signal:** {'Bullish Crossover' if macd_val > macd_sig else 'Neutral/Bearish'}")
                            st.write(f"**Volume Activity:** {vol_ratio}x of 20-day average")
                            
                            st.write("---")
                            st.markdown(f"### Verdict: :{color}[{verdict}]")
                            st.write(f"**Total Health Score:** **{total_score}/20**")
                            st.success(f"📍 **Entry Range:** Around ₹ {cmp:.2f} \n\n"
                                       f"🛑 **Stop Loss (SL):** ₹ {stop_loss:.2f} (7% Risk) \n\n"
                                       f"🎯 **Target 1 (8%):** ₹ {target1:.2f} \n\n"
                                       f"🎯 **Target 2 (15%):** ₹ {target2:.2f}")

                except Exception as e:
                    st.error(f"Failed to fetch data: {e}")

# ═══════════════════════════════════════════════════════════════
#  TAB 2: SWING SCREENER
# ═══════════════════════════════════════════════════════════════
with tab2:
    st.header("Daily Momentum Breakout Screener")
    st.markdown("Scans the stock universe for low-risk, high-probability daily breakouts.")
    
    cap_option = st.selectbox("Select Capitalization Category:", ["All Caps", "Large Cap Only", "Mid Cap Only", "Small Cap Only"])
    
    if st.button("Run Swing Screener", key="btn_run_screener"):
        universe_list = []
        if cap_option == "All Caps":
            universe_list = LARGE_CAP + MID_CAP + SMALL_CAP
        elif cap_option == "Large Cap Only":
            universe_list = LARGE_CAP
        elif cap_option == "Mid Cap Only":
            universe_list = MID_CAP
        else:
            universe_list = SMALL_CAP
            
        # Remove duplicates
        universe_list = list(set(universe_list))
        
        passed_stocks = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for idx, t in enumerate(universe_list):
            status_text.text(f"Scanning stock {idx+1}/{len(universe_list)}: {t}...")
            progress_bar.progress((idx + 1) / len(universe_list))
            
            try:
                stock = yf.Ticker(t)
                info = stock.info
                cmp = info.get("currentPrice") or info.get("regularMarketPrice")
                if not cmp: continue
                
                # Check metrics (Debt and PE)
                de = info.get("debtToEquity")
                if de and de > 20: de = de / 100.0
                pe = info.get("trailingPE")
                
                # Basic fundamental safety filters
                if (pe and pe > 50) or (de and de > 2.0): continue
                
                # Fetch OHLCV history (6 months)
                end_date = datetime.now()
                start_date = end_date - timedelta(days=180)
                hist = stock.history(start=start_date.strftime("%Y-%m-%d"),
                                      end=end_date.strftime("%Y-%m-%d"),
                                      interval="1d")
                if hist.empty or len(hist) < 40: continue
                close = hist["Close"]
                volume = hist["Volume"]
                
                rsi = calc_rsi(close)
                ema20 = calc_ema(close, 20)
                ema50 = calc_ema(close, 50)
                macd_val, macd_sig, macd_hist = calc_macd(close)
                avg_vol = float(volume.tail(20).mean())
                vol_ratio = round(float(volume.iloc[-1]) / avg_vol, 2) if avg_vol > 0 else 0
                
                # Strict swing setup criteria
                if 40 <= rsi <= 65 and vol_ratio >= 1.2:
                    # Decide cap category
                    mkt_cap_cr = info.get("marketCap", 0) / 1e7
                    cap_label = "Large Cap" if mkt_cap_cr >= 50000 else ("Mid Cap" if mkt_cap_cr >= 5000 else "Small Cap")
                    
                    score = (
                        0.35 * max(0.0, 1.0 - (abs(rsi - 52.5) / 12.5)) + # RSI score (max 1.0)
                        0.30 * min(vol_ratio / 3.0, 1.0) +                # Volume score
                        0.15 * (1.0 if macd_val > macd_sig else 0.0) +     # MACD score
                        0.10 * (1.0 if cmp > ema20 else 0.0) +             # Trend EMA20
                        0.10 * (1.0 if cmp > ema50 else 0.0)               # Trend EMA50
                    ) * 100
                    
                    stop_loss = round(cmp * 0.93, 2)
                    target1 = round(cmp * 1.08, 2)
                    
                    passed_stocks.append({
                        "Ticker": t,
                        "Name": info.get("longName", t),
                        "Cap Type": cap_label,
                        "Score": round(score, 2),
                        "CMP (₹)": cmp,
                        "RSI": rsi,
                        "Volume Ratio": vol_ratio,
                        "Stop Loss (₹)": stop_loss,
                        "Target 1 (₹)": target1
                    })
            except Exception:
                continue
                
        status_text.text("Scan complete!")
        progress_bar.empty()
        
        if passed_stocks:
            df = pd.DataFrame(passed_stocks)
            df = df.sort_values(by="Score", ascending=False)
            st.write(f"### Found {len(df)} Breakout Stocks:")
            st.dataframe(df, use_container_width=True)
            
            # Download CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Results as CSV",
                data=csv,
                file_name=f"swing_setups_{cap_option.lower().replace(' ', '_')}.csv",
                mime="text/csv"
            )
        else:
            st.warning("No breakout setups found under current market conditions. Try a different cap.")

# ═══════════════════════════════════════════════════════════════
#  TAB 3: RISK CALCULATOR
# ═══════════════════════════════════════════════════════════════
with tab3:
    st.header("Position Sizer & Risk Management Tool")
    
    col1, col2 = st.columns(2)
    with col1:
        capital = st.number_input("Enter Total Trading Capital (₹):", min_value=1000.0, value=100000.0, step=5000.0)
        risk_pct = st.slider("Risk Per Trade (% of Capital):", 0.5, 5.0, 1.0, 0.5)
        stock_n = st.text_input("Stock Name / Symbol:", "REDINGTON")
        
    with col2:
        entry_p = st.number_input("Entry Price / CMP (₹):", min_value=1.0, value=280.0, step=5.0)
        sl_p = st.number_input("Stop Loss Price (₹):", min_value=0.5, value=260.0, step=5.0)

    if st.button("Calculate Position Size", key="btn_calc"):
        if sl_p >= entry_p:
            st.error("Error: Stop Loss must be lower than the Entry Price!")
        else:
            max_allowed_loss = capital * (risk_pct / 100.0)
            risk_per_share = entry_p - sl_p
            risk_pct_on_trade = (risk_per_share / entry_p) * 100
            
            # Position sizing
            qty = int(max_allowed_loss // risk_per_share)
            total_invested = qty * entry_p
            pct_of_capital = (total_invested / capital) * 100
            
            # Targets
            t1 = round(entry_p * 1.08, 2)
            t2 = round(entry_p * 1.15, 2)
            profit_t1 = qty * (t1 - entry_p)
            profit_t2 = qty * (t2 - entry_p)
            
            st.write("---")
            st.subheader(f"🛡️ Risk Report for {stock_n.upper()}")
            
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Allowed Loss (Risk Limit)", f"₹ {max_allowed_loss:,.2f}")
            col_b.metric("Recommended Quantity", f"{qty} Shares")
            col_c.metric("Total Investment Required", f"₹ {total_invested:,.2f}")
            
            st.write(f"**Trade Stats:** Per Share Risk is **₹ {risk_per_share:.2f} ({risk_pct_on_trade:.2f}%)**")
            st.write(f"**Capital Exposure:** This trade uses **{pct_of_capital:.2f}%** of your total capital.")
            
            st.write("---")
            st.markdown(f"🎯 **Target 1 (8%):** ₹ {t1} | **Potential Profit:** ₹ {profit_t1:,.2f}")
            st.markdown(f"🎯 **Target 2 (15%):** ₹ {t2} | **Potential Profit:** ₹ {profit_t2:,.2f}")
            
            if total_invested > (capital * 0.20):
                st.warning("⚠️ Warning: This trade exceeds the 20% allocation rule for a single stock. Consider scaling down quantity.")
            else:
                st.success("✅ Safe to Go: Trade matches good portfolio allocation standards (<20% of capital).")

# ═══════════════════════════════════════════════════════════════
#  TAB 4: PAPER PORTFOLIO
# ═══════════════════════════════════════════════════════════════
with tab4:
    st.header("Paper Trading Tracker")
    portfolio = load_portfolio()
    
    # ── Active Trades Dashboard
    st.subheader("Active Trades Portfolio")
    active = portfolio.get("active_trades", [])
    
    if active:
        # Load prices live
        active_list = []
        for t in active:
            try:
                stock_data = yf.Ticker(t["ticker"])
                cmp = stock_data.info.get("currentPrice") or stock_data.info.get("regularMarketPrice") or t["buy_price"]
            except Exception:
                cmp = t["buy_price"]
                
            cost = t["buy_price"] * t["qty"]
            current_value = cmp * t["qty"]
            pnl = current_value - cost
            pnl_pct = (pnl / cost) * 100 if cost > 0 else 0
            
            active_list.append({
                "ID": t["id"],
                "Ticker": t["ticker"],
                "Buy Date": t["buy_date"],
                "Qty": t["qty"],
                "Buy Price (₹)": t["buy_price"],
                "CMP (₹)": round(cmp, 2),
                "P&L (₹)": round(pnl, 2),
                "P&L (%)": round(pnl_pct, 2),
                "SL (₹)": t["sl"],
                "Target (₹)": t["target"]
            })
            
        df_active = pd.DataFrame(active_list)
        st.dataframe(df_active, use_container_width=True)
    else:
        st.info("No active trades in portfolio. Add one below!")

    st.write("---")
    
    # ── Form: Add & Exit Trades
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("➕ Buy / Enter New Trade")
        with st.form("form_add_trade"):
            add_ticker = st.text_input("Stock Ticker (e.g. INFY.NS):").strip().upper()
            add_buy_p = st.number_input("Buy Price (₹):", min_value=1.0, value=100.0)
            add_qty = st.number_input("Quantity:", min_value=1, value=10)
            add_sl = st.number_input("Stop Loss (SL) (₹):", min_value=0.5, value=93.0)
            add_target = st.number_input("Target Price (₹):", min_value=1.0, value=115.0)
            
            submitted_add = st.form_submit_button("Enter Trade")
            if submitted_add and add_ticker:
                ticker_formatted = add_ticker if add_ticker.endswith((".NS", ".BO")) else f"{add_ticker}.NS"
                new_trade = {
                    "id": len(portfolio["active_trades"]) + 1,
                    "ticker": ticker_formatted,
                    "buy_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "buy_price": add_buy_p,
                    "qty": add_qty,
                    "sl": add_sl,
                    "target": add_target
                }
                portfolio["active_trades"].append(new_trade)
                save_portfolio(portfolio)
                st.success(f"Added {add_qty} shares of {ticker_formatted}!")
                st.rerun()

    with col2:
        st.subheader("❌ Sell / Exit Active Trade")
        with st.form("form_exit_trade"):
            exit_ids = [t["id"] for t in active]
            exit_id = st.selectbox("Select Trade ID to Close:", ["Select"] + exit_ids)
            exit_price = st.number_input("Exit Price (₹):", min_value=1.0, value=100.0)
            
            submitted_exit = st.form_submit_button("Exit Trade")
            if submitted_exit and exit_id != "Select":
                selected_t = None
                for t in active:
                    if t["id"] == exit_id:
                        selected_t = t
                        break
                        
                if selected_t:
                    cost = selected_t["buy_price"] * selected_t["qty"]
                    revenue = exit_price * selected_t["qty"]
                    pnl = revenue - cost
                    pnl_pct = (pnl / cost) * 100
                    
                    closed_t = {
                        "ticker": selected_t["ticker"],
                        "buy_date": selected_t["buy_date"],
                        "buy_price": selected_t["buy_price"],
                        "qty": selected_t["qty"],
                        "sell_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "sell_price": exit_price,
                        "pnl": pnl,
                        "pnl_pct": pnl_pct
                    }
                    
                    portfolio["closed_trades"].append(closed_t)
                    portfolio["active_trades"].remove(selected_t)
                    
                    # Reset active IDs
                    for i, t in enumerate(portfolio["active_trades"]):
                        t["id"] = i + 1
                        
                    save_portfolio(portfolio)
                    st.success(f"Closed Trade {exit_id}! Realized P&L: ₹ {pnl:.2f}")
                    st.rerun()

    st.write("---")
    
    # ── Closed Trades History
    st.subheader("🏆 Closed Trades Performance History")
    closed = portfolio.get("closed_trades", [])
    
    if closed:
        df_closed = pd.DataFrame(closed)
        st.dataframe(df_closed, use_container_width=True)
        
        # Calculate stats
        total_pnl = df_closed["pnl"].sum()
        wins = len(df_closed[df_closed["pnl"] > 0])
        win_rate = (wins / len(df_closed)) * 100
        
        st.markdown(f"**Win Rate:** `{win_rate:.1f}%` ({wins} Wins / {len(df_closed)} Trades)")
        st.markdown(f"**Net Realized Profit/Loss:** `₹ {total_pnl:+,.2f}`")
    else:
        st.info("No closed trades yet. Follow targets and exit active positions!")
