# Deploying BankAuction.AI Backend on Oracle Cloud (Mumbai / Hyderabad)

This setup runs **Django + Gunicorn**, **FlareSolverr**, and **Caddy (automatic free HTTPS)** in Docker with a **persistent `db.sqlite3`** on your Oracle VM, while keeping your frontend at `https://kp-auction-realty.vercel.app`.

---

## Step 1: Get a Free Domain (DuckDNS)
1. Go to https://www.duckdns.org/ and sign in.
2. Create a subdomain (e.g., `kp-auction-api.duckdns.org`) and point it to your **Oracle VM Public IP**.

---

## Step 2: Open Ports 80 & 443 on Oracle Cloud
1. **Oracle Cloud Console**: Networking → Virtual Cloud Networks → your VCN → Security Lists → **Add Ingress Rules**:
   * Source CIDR: `0.0.0.0/0`, Protocol: `TCP`, Destination Port: `80`
   * Source CIDR: `0.0.0.0/0`, Protocol: `TCP`, Destination Port: `443`
2. **Inside the Oracle VM (SSH)**, open OS firewall ports:
   ```bash
   sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 80 -j ACCEPT
   sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 443 -j ACCEPT
   sudo netfilter-persistent save
   ```

---

## Step 3: Clone Repo & Configure `backend/.env`
On your Oracle VM:
```bash
git clone https://github.com/nirmalpopatpre-coder/KP-Auction-Realty.git
cd KP-Auction-Realty
```

Create `backend/.env`:
```env
ORACLE_DOMAIN=kp-auction-api.duckdns.org
DEBUG=False
SECRET_KEY=replace-with-a-strong-random-secret
EMAIL_HOST_USER=your-gmail@gmail.com
EMAIL_HOST_PASSWORD=your-gmail-app-password
BANK_AUCTION_AUTO_META_TOKEN=your-meta-token
META_APP_ID=your-meta-app-id
META_APP_SECRET=your-meta-app-secret
```

---

## Step 4: Start Docker Stack
```bash
docker compose up -d --build
```

Verify HTTPS is live:
```bash
curl -I https://kp-auction-api.duckdns.org/
```

---

## Step 5: Set Up Daily Cron Jobs on Oracle (0 GitHub Actions Minutes)
Open crontab on the Oracle VM (`crontab -e`) and add (in IST if VM TZ is Asia/Kolkata, or adjust UTC):
```cron
# Daily 11-portal scrape + missing photos + integrity gate (06:00 IST)
0 6 * * * cd /home/ubuntu/KP-Auction-Realty && docker compose exec -T web python manage.py run_daily_scraping_job >> /var/log/kp_scrape.log 2>&1 && docker compose exec -T web python manage.py enrich_missing_photos --limit 50 >> /var/log/kp_scrape.log 2>&1 && docker compose exec -T web python manage.py verify_post_scrape_integrity >> /var/log/kp_scrape.log 2>&1

# Mark completed auction posts (19:05 IST)
5 19 * * * cd /home/ubuntu/KP-Auction-Realty && docker compose exec -T web python manage.py update_completed_auctions >> /var/log/kp_ig.log 2>&1

# Daily Instagram posts (08:30, 12:30, 16:30, 20:30 IST)
30 8,12,16,20 * * * cd /home/ubuntu/KP-Auction-Realty && docker compose exec -T web python manage.py post_daily_instagram --limit 1 --category 3day-cycle >> /var/log/kp_ig.log 2>&1
```

---

## Step 6: Point Vercel Frontend to Oracle Backend
Once `https://kp-auction-api.duckdns.org` is live, update `vercel.json` routes:
```json
{ "src": "/api/(.*)", "dest": "https://kp-auction-api.duckdns.org/api/$1" },
{ "src": "/admin/(.*)", "dest": "https://kp-auction-api.duckdns.org/admin/$1" }
```
Then deploy Vercel (`deploy-vercel.yml`). All user signups, OTP logins, saved properties, and daily scrapes will now persist permanently on Oracle!
