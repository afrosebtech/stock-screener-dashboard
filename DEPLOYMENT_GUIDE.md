# 🚀 Deployment & Operations Guide — Laptop to Cloud

Bhai, is documentation mein aapko local machine, free Streamlit Cloud, aur paid Linux VPS (DigitalOcean/AWS) par is application ko run aur deploy karne ka step-by-step technical procedure milega.

---

## 💻 PHASE 1: Local Laptop Setup (Current & Future)

Agar aapko is project ko kisi naye Windows/macOS/Linux computer par scratch se setup karna hai, toh ye commands follow karein:

### Step 1: Python Install Karein
Ensure karein ki target machine par **Python 3.9 se Python 3.14** ke beech ka version installed ho aur "Add to PATH" option checked ho install karte waqt.

### Step 2: Codebase Clone ya Copy Karein
```bash
# Agar code GitHub par hai
git clone <your-repository-url>
cd StockScreener
```

### Step 3: Clean Virtual Environment (venv) Banayein
Virtual environment system-level dependencies ko conflict hone se bachata hai.
```bash
# 1. Create venv
python -m venv .venv

# 2. Activate venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Windows (CMD):
.venv\Scripts\activate.bat
# Linux / macOS:
source .venv/bin/activate
```

### Step 4: Dependencies Install Karein
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Run Dashboard App
```bash
streamlit run dashboard.py
```

---

## ☁️ PHASE 2: Streamlit Community Cloud (100% Free)

Streamlit Community Cloud hamare code ko GitHub se pull karke directly host karta hai. Aapka laptop band hone par bhi ye link chalega.

### Step 1: Code ko GitHub par Push Karein
Apne GitHub account par ek new repository banayein (e.g., `stock-hub`), fir local terminal par ye run karein:
```bash
git init
git add .
git commit -m "Initial commit for Streamlit app"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git push -u origin main
```
*Note: Make sure `.gitignore` file mein `.venv/` aur check-state logs excluded hon.*

### Step 2: Streamlit Cloud account connect karein
1.  [share.streamlit.io](https://share.streamlit.io) par jayein aur **Continue with GitHub** par click karke login karein.
2.  Dashboard par **New App** button par click karein.

### Step 3: Deployment Configuration Settings
*   **Repository:** `<your-username>/<your-repo-name>`
*   **Branch:** `main`
*   **Main file path:** `dashboard.py`
*   Click **Deploy!** 🚀

Iske baad 1-2 minutes mein aapka cloud link active ho jayega jise aap mobile aur tablet se 24/7 access kar sakte hain.

---

## 🐳 PHASE 3: DigitalOcean / Linux VPS Server (Paid Dedicated Hosting)

Jab aap DigitalOcean droplet, AWS EC2, ya Linode par server purchase karenge, toh wahan deploy karne ke do best software engineering methods hain:

---

### METHOD A: Docker Deployment (Best for Scaling & Clean Environments)

Apne project ke root directory mein do files create karein:

#### 1. `Dockerfile` (New File)
```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

ENTRYPOINT ["streamlit", "run", "dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### 2. `docker-compose.yml` (New File)
```yaml
version: '3.8'

services:
  stock-dashboard:
    build: .
    container_name: stock_screener
    ports:
      - "8501:8501"
    volumes:
      - ./paper_portfolio.json:/app/paper_portfolio.json
    restart: always
```

#### VPS Par Command Chalayein:
Apne DigitalOcean VPS par Docker install karein, code copy karein aur background mein container start karein:
```bash
# Docker compose background mein start karein
docker-compose up -d --build
```
Isse application background mein 24/7 chalti rahegi.

---

### METHOD B: Systemd Service + Nginx Reverse Proxy (Traditional Server Setup)

Agar aap bina Docker ke direct Ubuntu Linux server par deploy karna chahte hain:

#### Step 1: Systemd Service Create Karein (Background running ke liye)
Ubuntu server par service file open karein:
```bash
sudo nano /etc/systemd/system/stockapp.service
```
Niche diya configuration code paste karein:
```ini
[Unit]
Description=Streamlit Stock Dashboard
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/StockScreener
ExecStart=/home/ubuntu/StockScreener/.venv/bin/streamlit run dashboard.py --server.port=8501 --server.address=0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```
Save aur service start karein:
```bash
sudo systemctl daemon-reload
sudo systemctl start stockapp
sudo systemctl enable stockapp
```

#### Step 2: Nginx Web Server install karein (Port 80 to 8501 redirection)
Nginx install karein jo standard port 80/443 ko Streamlit ke internal port 8501 par reroute karega:
```bash
sudo apt update
sudo apt install nginx -y
```

Nginx configuration file edit karein:
```bash
sudo nano /etc/nginx/sites-available/default
```
`location /` block ke andar niche diya code paste karein:
```nginx
location / {
    proxy_pass http://127.0.0.1:8501;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_cache_bypass $http_upgrade;
}
```
Restart Nginx:
```bash
sudo systemctl restart nginx
```

#### Step 3: SSL (HTTPS) Certificate Setup (Certbot)
Domain name par free HTTPS green lock lagane ke liye:
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d yourdomain.com
```
Nginx proxy connection parameters ko certbot automatic secure kar dega aur automatic certificate renew setups configure ho jayenge.

---

Bhai, ye teenon steps complete technical roadmap hain. Future mein jab bhi aap production build ya hosting switch karoge, ye manual guides aapke bohot kaam aayengi! 📈⚙️
