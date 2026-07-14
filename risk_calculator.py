"""
=============================================================
  Interactive Risk & Position Sizing Calculator 🧮
  Run this script whenever you get a swing signal!
=============================================================
"""

import sys

def clear_console():
    # Console clean karne ke liye helper
    print("\n" * 2)

def run_calculator():
    clear_console()
    print("=" * 60)
    print("      [+] SWING TRADING POSITION SIZER & RISK CALCULATOR")
    print("=" * 60)

    try:
        # 1. Total Capital Input
        total_capital_input = input(">> Apna Total Trading Capital daalo (e.g. 50000, 100000): ")
        total_capital = float(total_capital_input.replace(",", "").strip())
        
        # 2. Risk Percentage (Default: 1%)
        risk_pct_input = input(">> Ek trade mein kitna % risk lena hai? (Default 1% ke liye Enter dabayein): ")
        if not risk_pct_input.strip():
            risk_pct = 1.0
        else:
            risk_pct = float(risk_pct_input.strip())
            
        max_loss_allowed = total_capital * (risk_pct / 100.0)
        
        print(f"\n[i] Aapka Total Capital: Rs. {total_capital:,.2f}")
        print(f"[i] Is trade mein maximum nuksaan allowed (Risk): Rs. {max_loss_allowed:,.2f} ({risk_pct}%)")
        print("-" * 60)

        # 3. Stock Details Input
        stock_name = input(">> Stock ka naam (e.g. AFFLE, REDINGTON): ").strip().upper()
        entry_price = float(input(f">> {stock_name} ka Entry Price (CMP) daalo: "))
        stop_loss = float(input(f">> {stock_name} ka Stop Loss Price daalo: "))

        if stop_loss >= entry_price:
            print("\n[-] Error: Stop Loss hamesha Entry Price se kam hona chahiye!")
            return

        # 4. Calculations
        per_share_risk = entry_price - stop_loss
        per_share_risk_pct = (per_share_risk / entry_price) * 100
        
        # Quantity calculation
        quantity = int(max_loss_allowed // per_share_risk)
        
        # Safe limit check (Max 20% of capital per stock)
        total_investment_needed = quantity * entry_price
        max_investment_allowed = total_capital * 0.20 # 20% limit

        # Target levels
        target1 = entry_price * 1.08  # 8% target
        target2 = entry_price * 1.15  # 15% target
        
        potential_profit_t1 = quantity * (target1 - entry_price)
        potential_profit_t2 = quantity * (target2 - entry_price)
        actual_risk = quantity * per_share_risk

        # 5. Output Results Table
        print("\n" + "=" * 60)
        print(f"[#] {stock_name} TRADE REPORT & PLAN:")
        print("=" * 60)
        print(f"  Current Market Price (CMP) : Rs. {entry_price:,.2f}")
        print(f"  Stop Loss (SL)             : Rs. {stop_loss:,.2f}")
        print(f"  Per Share Risk             : Rs. {per_share_risk:,.2f} ({per_share_risk_pct:.2f}%)")
        print("-" * 60)
        
        if quantity == 0:
            print("[!] WARNING: Aapka capital ya risk limit bohot kam hai, aap 1 share bhi nahi kharid sakte bina limit cross kiye!")
            return
            
        print(f"  Kitne Shares Kharidein (Qty) : {quantity} Shares")
        print(f"  Total Capital Needed        : Rs. {total_investment_needed:,.2f}")
        print(f"  Actual Risk if SL Hits     : Rs. {actual_risk:,.2f}")
        print("-" * 60)
        print(f"  Target 1 (8% Profit)       : Rs. {target1:,.2f}  (Expected Profit: Rs. {potential_profit_t1:,.2f})")
        print(f"  Target 2 (15% Profit)      : Rs. {target2:,.2f}  (Expected Profit: Rs. {potential_profit_t2:,.2f})")
        print("=" * 60)

        # 6. Safety Allocation Warning
        if total_investment_needed > max_investment_allowed:
            print("\n[!] WARNING (Safety Check):")
            print(f"  Ye trade aapke total budget ka {(total_investment_needed/total_capital)*100:.1f}% use kar raha hai!")
            print(f"  Rule ke hisab se ek stock mein max 20% (Rs. {max_investment_allowed:,.2f}) hi lagana chahiye.")
            print("  Mashwara: Quantity thodi kam kar do, ya fir ise ignore karo.")
        else:
            print("\n[+] SAFE TO GO (Safety Check passed!):")
            print(f"  Ye trade aapke budget ka sirf {(total_investment_needed/total_capital)*100:.1f}% use kar raha hai. Perfect allocation!")

    except ValueError:
        print("\n[-] Error: Please sirf numbers daalein!")
    except Exception as e:
        print(f"\n[-] Kuch gadbad hui: {e}")

    print("=" * 60 + "\n")

if __name__ == "__main__":
    run_calculator()
