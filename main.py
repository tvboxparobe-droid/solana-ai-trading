import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

DB_PATH = Path("/srv/data/market.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
PRODUCTS = ["BTC-USD", "ETH-USD", "SOL-USD"]
BASE_URL = "https://api.exchange.coinbase.com"

app = FastAPI(title="Solana AI Paper Trader", version="0.1.0")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS ticks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product TEXT NOT NULL,
        price REAL NOT NULL,
        observed_at TEXT NOT NULL
    )""")
    conn.commit()
    return conn

def fetch_price(product: str):
    response = requests.get(
        f"{BASE_URL}/products/{product}/ticker",
        headers={"User-Agent": "paper-trading-monitor/0.1"},
        timeout=10,
    )
    response.raise_for_status()
    return float(response.json()["price"])

def record_prices():
    rows = []
    for product in PRODUCTS:
        try:
            price = fetch_price(product)
            stamp = datetime.now(timezone.utc).isoformat()
            with db() as conn:
                conn.execute(
                    "INSERT INTO ticks(product, price, observed_at) VALUES (?, ?, ?)",
                    (product, price, stamp),
                )
            rows.append({"product": product, "price": price, "observed_at": stamp, "status": "ok"})
        except Exception as exc:
            rows.append({"product": product, "status": "error", "detail": str(exc)[:180]})
    return rows

def latest():
    result = []
    with db() as conn:
        for product in PRODUCTS:
            row = conn.execute(
                "SELECT price, observed_at FROM ticks WHERE product=? ORDER BY id DESC LIMIT 1",
                (product,),
            ).fetchone()
            history = conn.execute(
                "SELECT price FROM ticks WHERE product=? ORDER BY id DESC LIMIT 20",
                (product,),
            ).fetchall()
            prices = [x[0] for x in history]
            signal = "AGUARDAR"
            # Sinal didático simples; não é recomendação nem estratégia validada.
            if len(prices) >= 10:
                short = sum(prices[:3]) / 3
                long = sum(prices[:10]) / 10
                signal = "TENDÊNCIA POSITIVA (simulada)" if short > long else "SEM SINAL DE COMPRA"
            result.append({
                "product": product,
                "price": row[0] if row else None,
                "observed_at": row[1] if row else None,
                "observations": len(prices),
                "signal": signal,
            })
    return result

@app.get("/health")
def health():
    return {"status": "ok", "mode": "paper-trading-only"}

@app.get("/api/market")
def market():
    return {"mode": "paper-trading-only", "assets": latest()}

@app.post("/api/poll")
def poll():
    return {"results": record_prices(), "assets": latest()}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    assets = latest()
    cards = "".join(
        f"<tr><td>{a['product']}</td><td>{('$' + format(a['price'], ',.6f')) if a['price'] is not None else '—'}</td>"
        f"<td>{a['signal']}</td><td>{a['observations']}</td></tr>" for a in assets
    )
    return f"""<!doctype html><html lang="pt-br"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Solana AI — Paper Trading</title>
    <style>
    body{{font:16px system-ui;max-width:900px;margin:40px auto;padding:0 16px;background:#101827;color:#edf2f7}}
    .box{{background:#1d293b;padding:20px;border-radius:14px}}
    table{{width:100%;border-collapse:collapse}}td,th{{padding:12px;border-bottom:1px solid #40506a;text-align:left}}
    .warn{{color:#ffd166}}button{{padding:10px 16px;border:0;border-radius:8px;cursor:pointer}}
    </style><h1>Solana AI — Monitor</h1><div class="box">
    <p class="warn"><b>Modo simulação:</b> nenhuma ordem é enviada e nenhum saldo é movimentado.</p>
    <button onclick="fetch('/api/poll',{{method:'POST'}}).then(()=>location.reload())">Atualizar cotações</button>
    <table><thead><tr><th>Ativo</th><th>Último preço</th><th>Sinal ilustrativo</th><th>Amostras</th></tr></thead>
    <tbody>{cards}</tbody></table></div>
    <p>Os sinais são didáticos, baseados em médias simples e não representam aconselhamento financeiro.</p>
    <p>API: <a href="/docs" style="color:#9bd1ff">/docs</a> · Estado: <a href="/health" style="color:#9bd1ff">/health</a></p>
    </html>"""
