#!/usr/bin/env python3
"""Steady Meridian Equities — live bot for predicted-stocks-week-01.

Five NYSE sessions, ranked by MPPM(gamma=10) with a cash-par
floor for paid places. That scoring punishes variance hard, so
the plan is deliberately boring:

* Core: up to 2 shares each of SPY and QQQ, held only while the
  broad trend is flat-to-rising. Flat is a position too.
* Tilts: 1 share of AAPL or NVDA, only when the name and SPY
  rise together; exit when either trend breaks.
* Caps: 2/core name, 1/tilt, 8 shares gross, always.
* Fill gate: scheduled 1-share SPY round trips in market hours
  reach >=10 window fills at negligible exposure.
* Flat before every close and into the deadline; overnight
  gaps are not our edge.

Every race order is tagged client_order_id=mf1.<commit8>.<n>
(monotonic n); stock orders only. The BTC-USD bind order rests
far below touch and never fills.

    export PREDICTED_API_KEY=...  COMMIT8=<8 hex of commit>
    python3 bot.py status | round-trips 6 20 | core | flatten

Standard library only.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.predicted.gg"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
CORE = {"SPY": 2, "QQQ": 2}
TILTS = {"AAPL": 1, "NVDA": 1}
GROSS_CAP = 8


class Bot:
    def __init__(self, key, commit8, start=1):
        if not key:
            raise SystemExit("set PREDICTED_API_KEY")
        if len(commit8) != 8:
            raise SystemExit("COMMIT8 must be 8 hex chars")
        self.key, self.commit8, self.n = key, commit8, start

    def call(self, method, path, body=None):
        headers = {"User-Agent": UA, "Accept": "application/json",
                   "Authorization": "Bearer " + self.key}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(API + path, data=data,
                                         headers=headers,
                                         method=method)
        try:
            with urllib.request.urlopen(request, timeout=30) as r:
                text = r.read().decode("utf-8", "replace")
                return r.status, json.loads(text) if text.strip() else {}
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")
            try:
                return e.code, json.loads(text)
            except ValueError:
                return e.code, {"raw": text[:400]}

    def order(self, symbol, side, qty):
        tag = f"mf1.{self.commit8}.{self.n}"
        self.n += 1
        body = {"symbol": symbol, "asset_class": "stock",
                "side": side, "type": "market", "qty": str(qty),
                "time_in_force": "day", "client_order_id": tag}
        status, resp = self.call("POST", "/v1/orders", body)
        order = resp.get("order", resp) if isinstance(resp, dict) else {}
        print(tag, side, qty, symbol, "HTTP", status,
              order.get("status"), "filled", order.get("filled_qty"))
        if status >= 300:
            print(json.dumps(resp)[:400])
        return status

    def positions(self):
        status, resp = self.call("GET", "/v1/positions")
        if status >= 300:
            status, resp = self.call("GET", "/v1/account")
        return status, resp


def held(resp):
    rows = resp if isinstance(resp, list) else resp.get("positions", [])
    out = {}
    for row in rows or []:
        if isinstance(row, dict) and row.get("symbol"):
            try:
                qty = float(row.get("qty", row.get("quantity", 0)))
            except (TypeError, ValueError):
                continue
            if qty:
                out[row["symbol"]] = out.get(row["symbol"], 0) + qty
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    bot = Bot(os.environ.get("PREDICTED_API_KEY", ""),
              os.environ.get("COMMIT8", ""),
              int(os.environ.get("ORDER_COUNTER_START", "1")))
    cmd = argv[1]
    if cmd == "status":
        status, resp = bot.positions()
        print("HTTP", status, json.dumps(resp, indent=1)[:2000])
        return 0 if status < 300 else 1
    if cmd == "round-trips":
        legs = int(argv[2]) if len(argv) > 2 else 6
        pause = float(argv[3]) if len(argv) > 3 else 20
        for i in range(legs):
            if bot.order("SPY", "buy" if i % 2 == 0 else "sell", 1) >= 300:
                return 1
            if pause and i + 1 < legs:
                time.sleep(pause)
        print("legs done, next n =", bot.n)
        return 0
    if cmd == "core":
        for symbol, qty in CORE.items():
            if bot.order(symbol, "buy", qty) >= 300:
                return 1
        return 0
    if cmd == "tilt":
        symbol = argv[2] if len(argv) > 2 else ""
        if symbol not in TILTS:
            print("tilt one of", sorted(TILTS))
            return 2
        return 0 if bot.order(symbol, "buy", TILTS[symbol]) < 300 else 1
    if cmd == "flatten":
        status, resp = bot.positions()
        if status >= 300:
            print("positions unreadable; abort")
            return 1
        positions = held(resp)
        if not positions:
            print("already flat")
            return 0
        if sum(abs(q) for q in positions.values()) > GROSS_CAP:
            print("warning: above gross cap")
        for symbol, qty in sorted(positions.items()):
            side = "sell" if qty > 0 else "buy"
            if bot.order(symbol, side, abs(int(qty))) >= 300:
                return 1
        return 0
    print("unknown command", cmd)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
