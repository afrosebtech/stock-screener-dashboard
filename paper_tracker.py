"""
=============================================================
  Real-Time Paper Trading Portfolio Tracker 📈
  Tracks active trades and saves performance history.
  Uses: yfinance, json
=============================================================
"""

import json
import os
import yfinance as yf
from datetime import datetime

PORTFOLIO_FILE = "paper_portfolio.json"

# ─── Load / Save Portfolio ──────────────────────────────────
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

# ─── 1. Enter New Trade (Buy) ───────────────────────────────
def add_trade():
    print("\n--- ENTER NEW PAPER TRADE ---")
    ticker = input(">> Stock Ticker (e.g. AFFLE.NS, REDINGTON.NS): ").strip().upper()
    if not ticker.endswith((".NS", ".BO")):
        ticker += ".NS"  # Default to NSE

    try:
        # Check if ticker is valid
        print(f"[i] Fetching current price for {ticker}...")
        stock = yf.Ticker(ticker)
        current_price = stock.info.get("currentPrice") or stock.info.get("regularMarketPrice")
        
        if not current_price:
            print("[-] Error: Stock data nahi mila. Symbol check karein.")
            return
            
        print(f"[i] Live Price: Rs. {current_price:.2f}")
        buy_price = float(input(f">> Entry Price (Default Rs. {current_price:.2f} ke liye Enter dabayein): ") or current_price)
        qty = int(input(">> Quantity (Kitne shares): "))
        sl = float(input(">> Stop Loss (SL) Price: "))
        target = float(input(">> Target Price: "))

        portfolio = load_portfolio()
        new_trade = {
            "id": len(portfolio["active_trades"]) + 1,
            "ticker": ticker,
            "buy_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "buy_price": buy_price,
            "qty": qty,
            "sl": sl,
            "target": target
        }
        portfolio["active_trades"].append(new_trade)
        save_portfolio(portfolio)
        print(f"[+] Success: {qty} shares of {ticker} added to active trades!")

    except Exception as e:
        print(f"[-] Error: Trade add nahi ho paya. Details: {e}")

# ─── 2. Track Active Trades (Live P&L) ──────────────────────
def track_active_trades():
    portfolio = load_portfolio()
    active = portfolio.get("active_trades", [])

    if not active:
        print("\n[i] Koi active trades nahi hain abhi watchlist/portfolio mein.")
        return

    print("\n" + "=" * 80)
    print("                      [+] ACTIVE PAPER TRADES PORTFOLIO")
    print("=" * 80)
    print(f"{'ID':<4}{'Ticker':<14}{'Qty':<6}{'Buy Price':<12}{'CMP':<10}{'Current P&L':<18}{'SL/Target':<16}")
    print("-" * 80)

    total_cost = 0
    total_value = 0

    for trade in active:
        ticker = trade["ticker"]
        qty = trade["qty"]
        buy_price = trade["buy_price"]
        sl = trade["sl"]
        target = trade["target"]

        # Fetch current price
        try:
            stock = yf.Ticker(ticker)
            cmp = stock.info.get("currentPrice") or stock.info.get("regularMarketPrice") or buy_price
        except Exception:
            cmp = buy_price

        cost = buy_price * qty
        value = cmp * qty
        pnl = value - cost
        pnl_pct = (pnl / cost) * 100 if cost > 0 else 0
        
        total_cost += cost
        total_value += value

        pnl_str = f"Rs. {pnl:+,.2f} ({pnl_pct:+.2f}%)"
        print(f"{trade['id']:<4}{ticker:<14}{qty:<6}{buy_price:<12.2f}{cmp:<10.2f}{pnl_str:<18}{sl:.1f}/{target:.1f}")

    total_pnl = total_value - total_cost
    total_pnl_pct = (total_pnl / total_cost) * 100 if total_cost > 0 else 0
    print("-" * 80)
    print(f"TOTAL PORTFOLIO COST  : Rs. {total_cost:,.2f}")
    print(f"TOTAL PORTFOLIO VALUE : Rs. {total_value:,.2f}")
    print(f"TOTAL REAL-TIME P&L   : Rs. {total_pnl:+,.2f} ({total_pnl_pct:+.2f}%)")
    print("=" * 80 + "\n")

# ─── 3. Exit Trade (Sell) ───────────────────────────────────
def exit_trade():
    portfolio = load_portfolio()
    active = portfolio.get("active_trades", [])

    if not active:
        print("\n[i] Close karne ke liye koi active trade nahi hai.")
        return

    track_active_trades()
    try:
        trade_id = int(input(">> Jis trade ko close karna hai uski ID daalo: "))
        selected_trade = None
        for t in active:
            if t["id"] == trade_id:
                selected_trade = t
                break

        if not selected_trade:
            print("[-] Error: Galat Trade ID!")
            return

        ticker = selected_trade["ticker"]
        buy_price = selected_trade["buy_price"]
        qty = selected_trade["qty"]

        # Fetch live price for suggestion
        stock = yf.Ticker(ticker)
        cmp = stock.info.get("currentPrice") or stock.info.get("regularMarketPrice") or buy_price

        sell_price = float(input(f">> Exit Price (Default Rs. {cmp:.2f} ke liye Enter dabayein): ") or cmp)

        cost = buy_price * qty
        revenue = sell_price * qty
        pnl = revenue - cost
        pnl_pct = (pnl / cost) * 100

        # Log to closed trades
        closed_trade = {
            "ticker": ticker,
            "buy_date": selected_trade["buy_date"],
            "buy_price": buy_price,
            "qty": qty,
            "sell_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "sell_price": sell_price,
            "pnl": pnl,
            "pnl_pct": pnl_pct
        }

        portfolio["closed_trades"].append(closed_trade)
        portfolio["active_trades"].remove(selected_trade)
        
        # Reset IDs
        for i, t in enumerate(portfolio["active_trades"]):
            t["id"] = i + 1

        save_portfolio(portfolio)
        print(f"[+] Success: Trade Closed! P&L: Rs. {pnl:+,.2f} ({pnl_pct:+.2f}%)")

    except Exception as e:
        print(f"[-] Error: Trade close nahi ho paya. Details: {e}")

# ─── 4. View History / Report ──────────────────────────────
def view_history():
    portfolio = load_portfolio()
    closed = portfolio.get("closed_trades", [])

    if not closed:
        print("\n[i] Abhi tak koi trade close nahi hua hai (No history).")
        return

    print("\n" + "=" * 80)
    print("                      [+] PERFORMANCE HISTORY & REPORT CARD")
    print("=" * 80)
    print(f"{'Ticker':<14}{'Qty':<6}{'Buy Price':<12}{'Sell Price':<12}{'P&L Realized':<18}{'Buy Date':<12}")
    print("-" * 80)

    total_pnl = 0
    wins = 0

    for trade in closed:
        ticker = trade["ticker"]
        pnl = trade["pnl"]
        total_pnl += pnl
        if pnl > 0:
            wins += 1

        pnl_str = f"Rs. {pnl:+,.2f} ({trade['pnl_pct']:+.2f}%)"
        print(f"{ticker:<14}{trade['qty']:<6}{trade['buy_price']:<12.2f}{trade['sell_price']:<12.2f}{pnl_str:<18}{trade['buy_date'][:10]:<12}")

    win_rate = (wins / len(closed)) * 100
    print("-" * 80)
    print(f"Total Closed Trades : {len(closed)}")
    print(f"Winning Trades      : {wins} (Win Rate: {win_rate:.1f}%)")
    print(f"Net Realized P&L    : Rs. {total_pnl:+,.2f}")
    print("=" * 80 + "\n")

# ─── Menu CLI ───────────────────────────────────────────────
def main():
    while True:
        print("*" * 50)
        print("          === PAPER TRADING PORTFOLIO MENU ===")
        print("*" * 50)
        print("  1. Enter New Trade (Buy)")
        print("  2. Track Active Portfolio (Live P&L)")
        print("  3. Exit / Close Trade (Sell)")
        print("  4. View Performance History & Win-Rate")
        print("  5. Exit Menu")
        print("*" * 50)
        
        choice = input(">> Choice daalo (1-5): ").strip()
        
        if choice == "1":
            add_trade()
        elif choice == "2":
            track_active_trades()
        elif choice == "3":
            exit_trade()
        elif choice == "4":
            view_history()
        elif choice == "5":
            print("\n[+] Happy Paper Trading! Good Night!")
            break
        else:
            print("[-] Invalid Choice! Please enter 1-5 only.")
        print("\n")

if __name__ == "__main__":
    main()
