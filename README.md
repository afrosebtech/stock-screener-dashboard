# 📈 Indian Stock Market Hub — User Guide (Hinglish)

Bhai, is guide mein hum bilkul aasan bhasha mein samjhenge ki ye project kaise kaam karta hai, ise kab use karna hai, aur har ek tool ka kya matlab hai. Ek dam simple—jaise ek 10 saal ka bachha bhi samajh jaye! 👶

---

## 🛠️ App Ko Start Kaise Karein? (How to Run)

Aapko har baar alag-alag commands chalane ki zaroorat nahi hai. Humne sab kuch ek hi web dashboard mein jod diya hai. 

Ise chalane ke liye bas apne laptop terminal par ye commands daalo:
```powershell
# 1. Project folder mein jao
cd d:\StockScreener

# 2. Web Dashboard start karo
& "C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\Scripts\streamlit.exe" run dashboard.py
```
Iske baad aapke screen par ek link khulegi: [http://localhost:8501](http://localhost:8501). Bas wahan saara game shuru hota hai!

---

## ⏰ KAB CHECK KAREIN? (Indian Market Timetable)

Stock market mein sahi time par scan karna sabse bada secret hai. Ise follow karo:

| Time Slot | Kis Tab Ko Use Karein | Kyun? |
| :--- | :--- | :--- |
| 🔴 **9:15 AM — 3:15 PM** <br>(Live Market Hours) | **Kuch mat karo!** | Is samay market mein bohot "noise" aur swings hote hain. Live price upar-neeche hoti rehti hai, scan karne par fake signals mil sakte hain. |
| 🟢 **3:15 PM — 3:30 PM** <br>(Market Band Hone Se Pehle) | **⚡ Swing Screener** | Ye sabse BEST time hai swing stocks dhoodhne ka. Pure din ka volume aur trend confirm ho jata hai. Agar yahan koi breakout dikhe, toh aap band hone se pehle enter kar sakte ho. |
| 🔵 **4:00 PM ke baad / Raat mein** <br>(Post-Market / Weekends) | **🔍 Stock Analyzer** <br>**🧮 Risk Calculator** | Sukoon se baithkar kisi bhi stock ka X-Ray check karo, uski balance sheet analyze karo, aur agle din ke liye position sizing set karo. |
| 🗓️ **Weekends** (Sat / Sun) | **📊 Paper Tracker Review** | Hafte bhar ke trades ka report card dekho aur check karo ki aapka win-rate (success rate) kitna raha. |

---

## 🗂️ HAR EK TAB KA FUNCTION (Explain like a kid)

### 1. 🔍 Single Stock Analyzer (Stock Ka X-Ray)
> 👶 **Samjho aise:** Ye bilkul doctor ke stethoscope jaisa hai. Stock ka naam daalo, aur ye bata dega ki company healthy hai ya bimar.

*   **Ye kya karta hai?** Stock ko 20 marks ke exam par test karta hai.
    *   **10 Marks Technicals:** Chart aur trend kaisa hai (Price, RSI, Volume, MACD).
    *   **10 Marks Fundamentals:** Company ke financial records kaise hain (P/E Ratio, Loan/Debt, ROE, Sales growth).
*   **Result (Verdict) Kaise Samjhein?**
    *   **15-20 (🔥 STRONG BUY):** Sona stock! Sab parameters green hain. Low-risk entry.
    *   **10-14 (✅ BUY SETUP):** Achha stock hai, thoda thoda karke accumulate (buy) kiya ja sakta hai.
    *   **6-9 (👀 HOLD / WATCH):** Average. Chart kharab hai ya financials weak hain. Abhi dur raho.
    *   **0-5 (❌ AVOID):** Dangerous zone! Risk bohot high hai, capital dub sakta hai.

---

### 2. ⚡ Swing Screener (Breakout Detector)
> 👶 **Samjho aise:** Ye ek jaal (net) jaisa hai. Hum ise samundar (Nifty 500) mein dalte hain aur ye sirf wahi machhliyan (stocks) pakadta hai jo bohot tezi se bhaag rahi hain.

*   **Ye kya karta hai?** Saare 500+ top Indian stocks ko ek sath scan karke aapko top 15-20 breakout stocks ki table bana kar de deta hai.
*   **Aapko kya karna hai?**
    *   Apni category select karo (All Caps, Large, Mid, ya Small cap).
    *   **Run Swing Screener** button par click karo.
    *   Jo list aayegi use direct click karke **CSV/Excel** mein download kar lo.

---

### 3. 🧮 Risk & Position Sizer (Pocket Money Protector)
> 👶 **Samjho aise:** Ye aapka bodyguard hai. Ye aapko batata hai ki aapko kitni chocolate (shares) kharidni chahiye taaki agar chocolate kharab nikle toh aapke bohot paise waste na hon.

*   **Ye kya karta hai?** Hamesha yaad rakho, swing trading mein **1% Risk Rule** chalta hai. Agar aapka total capital ₹1,00,000 hai, toh ek single trade mein aapka nuksaan ₹1,000 se zyada nahi hona chahiye.
*   **Kaise use karein?**
    *   Apna total capital daalo (e.g. ₹50,000).
    *   Stock ki entry price aur stop-loss daalo.
    *   Ye calculator aapko **Exact Quantity** bata dega (e.g. "Buy exactly 12 shares").
    *   Ye ye bhi check karega ki aap ek hi stock mein 20% se zyada capital na laga rahe hon.

---

### 4. 📊 Paper Trading Portfolio (Virtual Bank)
> 👶 **Samjho aise:** Ye bilkul video game ke nakli coins jaisa hai. Price live market se aayegi, par paise nakli honge taaki bina dare aap practice kar sako.

*   **Ye kya karta hai?** Aapko real money ke nuksaan ke bina trading practice karne ka platform deta hai.
*   **Aise chalayein:**
    *   **Buy Trade:** Stock ka naam, quantity, aur levels daalkar paper trading shuru karo.
    *   **Live P&L Tracking:** Click karte hi live rate se aapke paper portfolio ka profit/loss updates show hoga.
    *   **Exit Trade:** Target ya SL aane par trade ko sell karke profit book karo.
    *   **History & Report Card:** Dashboard par aapka **Win Rate %** dikhega (Agar win rate 60% ke upar hai, tabhi real money se trade karne ka socho).

---

## 🚦 Golden Rules for Success

1.  **Stop Loss is God:** Agar trade fail ho toh stop loss par bina sharam ke nikal jao. Market se fight mat karo.
2.  **Over-trading mat karo:** Portfolio mein ek sath 5 se 8 stocks se zyada mat rakho.
3.  **Pehle Paper Trade:** Kam se kam 30 trades is dashboard par paper trade karo. Jab confidence aa jaye, tabhi real trading shuru karna.

Happy Trading, Bhai! 🚀📈
