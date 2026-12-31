#!/usr/bin/env python3
"""
Test des ganzen Bots gegen ein FAKE-Alpaca (kein Internet, keine Orders). Prueft: Stops, Kauf mit Signal (v4: rsi2_tag),
Regel-Ausstieg, Ende des Lern-Experiments, max. 6 Positionen, Notbremse, Nicht-Paper-Konto.
  python3 test_bot.py
"""
import json
import math
import os
import random
import tempfile
import urllib.parse
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ["BOT_TEST"] = "1"
os.environ.setdefault("APCA_API_KEY_ID", "test")
os.environ.setdefault("APCA_API_SECRET_KEY", "test")
import bot  # noqa: E402

JETZT = [datetime(2026, 11, 30, 18, 10, tzinfo=timezone.utc)]  # Mo 19:10 Wien, US-Boerse offen


class FakeZeit(datetime):
    @classmethod
    def now(cls, tz=None):
        return JETZT[0]


class FakeAlpaca:
    def __init__(self, konto="PA123", equity=500.0, trend=0.0015):
        self.konto, self.cash, self.start_eq = konto, equity, equity
        self.pos, self.orders, self.n = {}, {}, 0
        self.trend = trend
        self.kurse = {}
        self.boerse_offen = True
        self.storno_haengt = False  # True = Alpaca storniert erst spaeter (Boerse zu) -> "pending_cancel"
        self.qty_sperre = False  # True = neuer Aktien-Stop wird abgelehnt, solange ein alter das Stueck festhaelt
        self.serien = {}  # v4: feste Tageskerzen fuer einzelne Werte (sym -> Liste von Kerzen), statt Zufall
        self.dips = set()  # v4: Werte mit Ruecksetzer am Ende (RSI2 tief, aber ueber SMA200) statt Ausbruch
        self.anfragen = []  # v4: welche Pfade wurden gefragt (Test: Assets in EINER Anfrage)
        self.kein_fill = False  # v4: Kauf-Limit wird nicht erreicht (Order bleibt offen)
        self.verkauf_haengt = False  # v4: Verkauf wird nicht sofort ausgefuehrt
        self.assets_kaputt = False  # v4: Asset-Liste liefert Fehler
        self.ablehnen = set()  # v4: Kauf-Orders fuer diese Werte lehnt Alpaca ab (z. B. 403)

    def kerzen(self, sym, stunden, start, ende):
        if stunden == 24 and sym in self.serien:
            out = self.serien[sym]
            self.kurse.setdefault(sym, out[-1]["c"])
            return [b for b in out if start <= b["t"] <= ende]
        rnd = random.Random(zlib.crc32(f"{sym}{stunden}".encode()))
        n = int(400 * 24 / stunden) if stunden < 24 else 420
        t_end = JETZT[0].replace(minute=0, second=0, microsecond=0)
        if stunden == 24:
            t_end = t_end.replace(hour=0)
        basis = 100.0 if "/" not in sym else (60000.0 if sym.startswith("BTC") else 50.0)
        c = basis
        out = []
        for i in range(n):
            t = t_end - timedelta(hours=stunden * (n - 1 - i))
            o = c
            c = o * math.exp(rnd.gauss(self.trend * stunden / 24, 0.01 * math.sqrt(stunden / 4)))
            if sym in self.dips and stunden == 24 and i >= n - 4:  # v4: 3 Tage Ruecksetzer (RSI2 tief)
                c = o * 0.975
            elif i == n - 2:  # vorletzte (fertige) Kerze: kraeftiger Ausbruch
                c = max(x["h"] for x in out[-80:]) * 1.03
            out.append({"t": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "o": o, "h": max(o, c) * 1.003,
                        "l": min(o, c) * 0.997, "c": c, "v": 1000})
        self.kurse[sym] = out[-1]["c"]
        return [b for b in out if start <= b["t"] <= ende]

    def preis(self, sym):
        if sym not in self.kurse:
            self.kerzen(sym, 1 if "/" in sym else 24, "", "z")
        return self.kurse[sym]

    def equity(self):
        return self.cash + sum(p["qty"] * self.preis(s) for s, p in self.pos.items())

    def neue_order(self, b):
        if self.qty_sperre and b["side"] == "sell" and "/" not in b["symbol"]:
            fest = sum(float(o["qty"]) for o in self.orders.values() if o["symbol"] == b["symbol"]
                       and o["side"] == "sell" and o["status"] in ("new", "held", "accepted", "pending_cancel"))
            if fest + float(b["qty"]) > self.pos.get(b["symbol"], {}).get("qty", 0) + 1e-9:
                raise RuntimeError("POST /v2/orders -> 403: insufficient qty available for order")
        self.n += 1
        o = dict(b, id=f"o{self.n}", status="new", filled_qty="0", filled_avg_price=None,
                 created_at=JETZT[0].isoformat(), legs=[])
        sym = b["symbol"]
        if b["side"] == "buy" and sym in self.ablehnen:
            raise RuntimeError("POST /v2/orders -> 403: insufficient buying power")
        if b["side"] == "buy" and self.kein_fill:
            self.orders[o["id"]] = o
            return o
        if b["side"] == "buy":
            p = self.preis(sym)
            q = float(b["qty"])
            self.cash -= q * p
            ps = sym.replace("/", "")
            alt = self.pos.get(ps, {"qty": 0.0, "avg": p, "sym": sym})
            alt["avg"] = (alt["avg"] * alt["qty"] + p * q) / (alt["qty"] + q)
            alt["qty"] += q * (0.9975 if "/" in sym else 1)
            self.pos[ps] = alt
            o.update(status="filled", filled_qty=str(q), filled_avg_price=str(p))
            if b.get("order_class") == "bracket":
                for typ, extra in (("limit", {"limit_price": b["take_profit"]["limit_price"]}),
                                   ("stop", {"stop_price": b["stop_loss"]["stop_price"]})):
                    self.n += 1
                    leg = dict(symbol=sym, side="sell", type=typ, qty=b["qty"], id=f"o{self.n}", status="held", **extra)
                    self.orders[leg["id"]] = leg
                    o["legs"].append(leg)
        self.orders[o["id"]] = o
        return o

    def __call__(self, methode, url, body=None, ok404=False):
        u = urllib.parse.urlparse(url)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        p = u.path
        self.anfragen.append(p)
        if p == "/v2/account":
            eq = self.equity()
            return {"account_number": self.konto, "equity": str(eq), "cash": str(self.cash),
                    "last_equity": str(self.start_eq), "daytrade_count": 0}
        if p == "/v2/clock":
            return {"is_open": self.boerse_offen, "next_close": (JETZT[0] + timedelta(hours=2)).isoformat()}
        if p == "/v2/assets" and q.get("asset_class") == "us_equity" and self.assets_kaputt:
            raise RuntimeError("GET /v2/assets -> 500: kaputt")
        if p == "/v2/assets" and q.get("asset_class") == "us_equity":  # v4: alle US-Aktien in EINER Antwort
            c = ECHT_CONFIG()
            alle = set(c["sp500"]) | set(c["aktien"]) | set(c["neutral"]) | set(c["invers_aktien"]) \
                | set(c["invers_krypto"]) | set(c.get("index_etfs", [])) | set(c["kern"]["werte"])
            return [{"symbol": s, "tradable": True, "status": "active", "fractionable": True} for s in alle] + \
                [{"symbol": f"FUELL{i}", "tradable": True, "status": "active", "fractionable": True} for i in range(1000)]
        if p == "/v2/assets":
            return [{"symbol": s, "tradable": True, "min_order_size": "0.0001", "min_trade_increment": "0.000001",
                     "price_increment": "0.01"} for s in ["BTC/USD", "ETH/USD", "SOL/USD", "XRP/USD", "DOGE/USD",
                                                           "LINK/USD", "AVAX/USD"]]
        if p.startswith("/v2/assets/"):
            return {"symbol": p.split("/")[-1], "tradable": True, "status": "active", "fractionable": True}
        if p == "/v2/positions" and methode == "GET":
            return [{"symbol": s, "qty": str(v["qty"]), "avg_entry_price": str(v["avg"]),
                     "market_value": str(v["qty"] * self.preis(v["sym"])), "current_price": str(self.preis(v["sym"])),
                     "asset_class": "crypto" if "/" in v["sym"] else "us_equity"} for s, v in self.pos.items()]
        if p.startswith("/v2/positions/") and methode == "DELETE" and self.verkauf_haengt:
            ps = urllib.parse.unquote(p.split("/")[-1])
            self.n += 1
            o = {"id": f"o{self.n}", "symbol": self.pos[ps]["sym"], "side": "sell", "type": "market", "status": "new",
                 "filled_qty": "0", "filled_avg_price": None}
            self.orders[o["id"]] = o
            return o
        if p.startswith("/v2/positions/") and methode == "DELETE":
            ps = urllib.parse.unquote(p.split("/")[-1])
            v = self.pos.pop(ps, None)
            if not v:
                return None
            pr = self.preis(v["sym"])
            self.cash += v["qty"] * pr
            self.n += 1
            o = {"id": f"o{self.n}", "symbol": v["sym"], "side": "sell", "type": "market", "status": "filled",
                 "filled_qty": str(v["qty"]), "filled_avg_price": str(pr)}
            self.orders[o["id"]] = o
            return o
        if p == "/v2/orders" and methode == "POST":
            return self.neue_order(body)
        if p == "/v2/orders" and methode == "GET":
            st = q.get("status")
            alle = list(self.orders.values())
            if st == "open":
                return [o for o in alle if o["status"] in ("new", "held", "accepted", "pending_cancel")]
            return [o for o in alle if o["status"] == "filled" and o["symbol"] == q.get("symbols")][::-1]
        if p.startswith("/v2/orders/"):
            o = self.orders.get(p.split("/")[-1])
            if methode == "DELETE" and o:
                if o["status"] == "pending_cancel":  # so wie echtes Alpaca (BITI 12.12.)
                    raise RuntimeError(f"DELETE {p} -> 422: {{'code':42210000,'message':'order pending cancel'}}")
                o["status"] = "pending_cancel" if self.storno_haengt else "canceled"
            if methode == "PATCH" and o:
                o.update(body)
            return o
        if p.endswith("/bars"):
            stunden = {"1Hour": 1, "4Hour": 4, "1Day": 24}[q["timeframe"]]
            return {"bars": {s: self.kerzen(s, stunden, q["start"], q.get("end", "z"))
                             for s in q["symbols"].split(",")}, "next_page_token": None}
        if "latest/trades" in p or "trades/latest" in p:
            return {"trades": {s: {"p": self.preis(s), "t": JETZT[0].isoformat()} for s in q["symbols"].split(",")}}
        if p.endswith("/news"):
            return {"news": []}
        if p.endswith("/snapshots"):  # v4: heutige Eroeffnung (Tageskerze) fuer den Vergleich Fill vs. Eroeffnung
            return {x: {"dailyBar": {"t": JETZT[0].strftime("%Y-%m-%dT05:00:00Z"), "o": self.preis(x) * 0.99}}
                    for x in q["symbols"].split(",")}
        raise AssertionError(f"unbekannt: {methode} {url}")


ECHT_CONFIG = bot.lade_config


def klein_config():
    """Echte config.json, aber nur 25 S&P-500-Werte (sonst dauern die Tests mit Fake-Kursen zu lange)."""
    c = ECHT_CONFIG()
    c["sp500"] = c["sp500"][:25]
    # v5: rsi2_tag laeuft echt nur noch als Schatten. Diese Tests pruefen weiter die Technik fuer einzelne Trades
    # (Stops, Kauf, Ausstieg), darum hier wie in v4. Das Kern-Depot testet test_kern.py.
    c["kern"]["aktiv"] = False
    c["max_einstiege_tag"], c["max_anteil_pro_position"] = 6, 0.5
    c["strategien"]["rsi2_tag"].update(markt_20t=True, ohne_markt_filter=False, trotz_veto=False)
    c["freigegeben"] = ["rsi2_tag"]
    c["nur_schatten"] = [x for x in c["nur_schatten"] if x != "rsi2_tag"]
    return c


def neu_aufsetzen(fake):
    bot.lade_config = klein_config
    tmp = Path(tempfile.mkdtemp())
    for name in ("ZUSTAND", "TRADES", "SCHATTEN", "PROTOKOLL", "LEBEN", "AMPEL", "NACHRICHT", "BT_ERGEBNIS"):
        setattr(bot, name, tmp / getattr(bot, name).name)
    bot.JOURNAL, bot.BERICHT = tmp / "JOURNAL.md", tmp / "BERICHT.md"
    bot.DATEN = tmp
    bot.api = fake
    bot.datetime = FakeZeit
    bot.time.sleep = lambda s: None
    bot.LOG.clear()
    return tmp


def test_ablauf():
    """v4: Ruecksetzer-Signale (rsi2_tag) werden gekauft (mit Stop, 0,5 % Risiko), max. 6 Positionen, alte Strategien
    und Krypto nur Schatten, kein Start-Trade. Danach: Stop loest aus -> Trade wird geschrieben, Abend-Meldung."""
    fake = FakeAlpaca(trend=0.004)  # klarer Aufwaertstrend: alle Werte ueber dem 200-Tage-Schnitt
    fake.dips = set(klein_config()["sp500"][:12])  # 12 Ruecksetzer, aber nur 6 Plaetze
    tmp = neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 29, 15, 10, tzinfo=timezone.utc)  # Di 16:10 Wien, US-Boerse offen
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}}))
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    pos = z["positionen"]
    print("  Meldungen Lauf 1:", bot.LOG[:8])
    assert pos, ("kein Kauf trotz Ruecksetzer-Signal", bot.LOG)
    assert not z.get("start_trade") and "BTC/USD" not in pos  # v4: kein Start-Trade, kein Krypto
    assert len(pos) == 6, list(pos)  # 12 Signale, aber max. 6 Positionen (HART)
    assert all(t["strategie"] == "rsi2_tag" and t["ausstieg"] == "regel" and t["regel_sma"] == 5
               and math.isinf(t["ziel"]) and t["zeit_kerzen"] == 10 for t in pos.values()), pos
    assert set(pos) <= fake.dips
    offen = [o for o in fake.orders.values() if o["status"] in ("new", "held")]
    for sym, t in pos.items():
        assert any(o["symbol"] == sym and o["side"] == "sell" and o["type"] == "stop" for o in offen), sym
        assert abs(t["eroeffnung_ein"] - fake.preis(sym) * 0.99) < 1e-6  # Fill vs. Eroeffnung wird gemessen
        risiko = (t["einstieg"] - t["stop_start"]) * t["menge"]
        assert 0 < risiko <= 500 * 0.005 * 1.02, (sym, risiko)  # 0,5 % Risiko pro Trade
    sch = bot.lies_csv(bot.SCHATTEN)
    assert any(x["warum_nicht"].startswith("nur Schatten") for x in sch)
    assert not any(x["strategie"] == "rsi2_tag" and x["warum_nicht"] == "Markt-Filter" for x in sch)
    gruende = " ".join(x["warum_nicht"] for x in sch if x["strategie"] == "rsi2_tag")
    assert "max. 6 Positionen" in gruende, gruende  # die zu vielen sind Schatten (lernen ohne Geld)
    # Stop ausgeloest: Position bei Alpaca verschwindet -> Bot schreibt Trade
    sym = next(iter(pos))
    v = fake.pos.pop(sym)
    stop_o = next(o for o in fake.orders.values() if o["symbol"] == sym and o.get("type") == "stop"
                  and o["status"] in ("new", "held"))
    stop_o.update(status="filled", filled_avg_price=str(pos[sym]["stop"]))
    fake.cash += v["qty"] * pos[sym]["stop"]
    bot.LOG.clear()
    JETZT[0] += timedelta(minutes=30)
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert sym not in z["positionen"]
    assert any(x.startswith("🔴 Verkauf") and "Stop" in x for x in bot.LOG), bot.LOG
    assert sym in z.get("sperre_wert", {})
    tr = bot.lies_csv(bot.TRADES)[-1]
    assert tr["strategie"] == "rsi2_tag" and abs(float(tr["r"]) + 1) < 0.05, tr
    assert len(bot.seit_v4()) == 1 and "1/30 Trades seit v4" in bot.echtgeld_stand()
    # Abend-Meldung nach 21:00 Wien mit Stand seit v4
    bot.LOG.clear()
    JETZT[0] = datetime(2026, 12, 29, 20, 40, tzinfo=timezone.utc)
    bot.lauf()
    assert any(x.startswith("📊") and "seit v4: 1 Trades" in x for x in bot.LOG), bot.LOG
    assert "Echtgeld-Regel" in (tmp / "BERICHT.md").read_text()
    print("  Bericht:", (tmp / "BERICHT.md").read_text()[:300].replace("\n", " | "))


def _tageskerzen(schluesse, ende):
    """Feste Tageskerzen (wie Alpaca: 05:00 UTC), letzte Kerze = ende."""
    out = []
    for i, c in enumerate(schluesse):
        t = ende - timedelta(days=len(schluesse) - 1 - i)
        o = schluesse[i - 1] if i else c
        out.append({"t": t.strftime("%Y-%m-%dT05:00:00Z"), "o": o, "h": max(o, c) * 1.002, "l": min(o, c) * 0.998,
                    "c": c, "v": 1000})
    return out


def _regel_position(fake, sym, e, stop, kauf):
    fake.pos[sym] = {"qty": 0.5, "avg": e, "sym": sym}
    fake.neue_order({"symbol": sym, "qty": "0.5", "side": "sell", "type": "stop", "time_in_force": "day",
                     "stop_price": str(stop)})
    pos = _position(sym, "tag", "rsi2_tag", e, stop, 0, ausstieg="regel", regel="schluss_ueber_sma", regel_sma=5,
                    zeit_kerzen=10, bruchteil=True, menge=0.5)
    pos["zeit"] = kauf.isoformat()
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "positionen": {sym: pos}}))


def test_regel_ausstieg():
    """v4: Ausstieg, sobald eine FERTIGE Tageskerze ab dem Kauftag ueber dem 5-Tage-Schnitt schliesst. Verkauf nur bei
    offener Boerse (sonst naechster Lauf). Nie am Kauftag selbst. Zeitstop nach 10 Kerzen. Gleich wie im Backtest."""
    sym = klein_config()["sp500"][1]
    kauf = datetime(2026, 12, 28, 15, 0, tzinfo=timezone.utc)  # Kauf Mo 28.12. 16:00 Wien
    basis = [100 * 1.001 ** i for i in range(300)]
    # Kerzen bis Fr 25.12. steigend, 26./27./28.12. runter (28. = Kauftag), 29.12. Schluss klar ueber dem 5-Tage-Schnitt
    schl = basis + [basis[-1] * 0.98, basis[-1] * 0.96, basis[-1] * 0.95, basis[-1] * 0.99, basis[-1] * 0.99]
    e = basis[-1] * 0.955
    fake = FakeAlpaca()
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 30, 15, 10, tzinfo=timezone.utc)  # Mi 16:10 Wien
    fake.serien[sym] = _tageskerzen(schl, JETZT[0].replace(hour=0, minute=0))  # letzte Kerze = heute (nicht fertig)
    fake.kurse[sym] = schl[-1]
    _regel_position(fake, sym, e, e * 0.9, kauf)
    fake.boerse_offen = False  # Boerse zu -> noch nicht verkaufen
    bot.lauf()
    assert sym in json.loads(bot.ZUSTAND.read_text())["positionen"]
    fake.boerse_offen = True
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert sym not in z["positionen"], z["positionen"]
    tr = bot.lies_csv(bot.TRADES)[-1]
    assert tr["grund"] == "Regel" and float(tr["r"]) > 0, tr
    # Gleich wie der Backtest: Regel an der Kerze vom 29.12. erfuellt, am Kauftag (28.12.) nicht
    k = [dict(x, t=bot.zeit(x["t"])) for x in fake.serien[sym]][:-1]  # nur fertige Kerzen
    ind = bot.st.vorberechnen(k)
    j0 = next(i for i, x in enumerate(k) if x["t"].astimezone(bot.NY).date() >= kauf.astimezone(bot.NY).date())
    assert bot.st.regel_erfuellt(ind, len(k) - 1, {"regel_sma": 5}) and not bot.st.regel_erfuellt(ind, j0, {"regel_sma": 5})
    v = bot.st.ausstieg_verlauf(ind, j0, e, e * 0.9, float("inf"), 10, {"ausstieg": "regel", "regel_sma": 5})
    assert v is None  # Verkauf erst zur Eroeffnung der naechsten Kerze (heute) -> im Backtest noch "offen"
    # Kauftag selbst: die Kerze vom Kauftag ist noch nicht fertig -> kein Verkauf am selben Tag (kein Daytrade)
    fake2 = FakeAlpaca()
    neu_aufsetzen(fake2)
    JETZT[0] = datetime(2026, 12, 28, 20, 0, tzinfo=timezone.utc)
    fake2.serien[sym] = _tageskerzen(basis + [basis[-1] * 1.05], JETZT[0].replace(hour=0, minute=0))
    fake2.kurse[sym] = basis[-1] * 1.05
    _regel_position(fake2, sym, e, e * 0.9, kauf)
    bot.lauf()
    assert sym in json.loads(bot.ZUSTAND.read_text())["positionen"]
    # Zeitstop: 10 fertige Kerzen ab Kauftag ohne Regel -> Verkauf "Zeit"
    fake3 = FakeAlpaca()
    neu_aufsetzen(fake3)
    JETZT[0] = datetime(2027, 1, 13, 15, 10, tzinfo=timezone.utc)
    fallend = basis + [basis[-1] * (0.995 ** (i + 1)) for i in range(16)]
    fake3.serien[sym] = _tageskerzen(fallend, JETZT[0].replace(hour=0, minute=0))
    fake3.kurse[sym] = fallend[-1]
    _regel_position(fake3, sym, e, fallend[-1] * 0.5, datetime(2026, 12, 30, 15, 0, tzinfo=timezone.utc))
    bot.lauf()
    tr = bot.lies_csv(bot.TRADES)[-1]
    assert tr["grund"] == "Zeit", tr


def test_experiment_beendet():
    """v4 (Jonas 28.12.): alte Lern-Positionen werden verkauft, sobald die Boerse offen ist. Keine neuen Lern-Trades."""
    fake = FakeAlpaca(trend=-0.002)  # fallender Markt: frueher gab es dann Lern-Trades
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 29, 19, 10, tzinfo=timezone.utc)  # 20:10 Wien
    pos = {}
    for sym in ("MA", "V"):
        p = fake.preis(sym)
        fake.pos[sym] = {"qty": 0.1, "avg": p * 0.95, "sym": sym}
        fake.neue_order({"symbol": sym, "qty": "0.1", "side": "sell", "type": "stop", "time_in_force": "day",
                         "stop_price": str(p * 0.9)})
        pos[sym] = _position(sym, "tag", "trend_tag", p * 0.95, p * 0.9, 5, lern=True, bruchteil=True, menge=0.1)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "positionen": pos}))
    fake.boerse_offen = False
    bot.lauf()
    assert set(json.loads(bot.ZUSTAND.read_text())["positionen"]) == {"MA", "V"}  # Boerse zu -> warten
    fake.boerse_offen = True
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert not z["positionen"], z["positionen"]
    assert all(x["grund"] == "Experiment beendet (v4)" for x in bot.lies_csv(bot.TRADES)), bot.lies_csv(bot.TRADES)
    assert not z["tag"].get("lern") and "LERN" not in bot.PROTOKOLL.read_text()
    assert not bot.seit_v4()  # Lern-Trades zaehlen nicht fuer die 30 Trades


def test_v4_universum_veto_assets():
    """v4: rsi2_tag bewertet S&P 500 + Index-ETFs, alte Strategien nur die alte Liste. Backtest-Veto. Assets in
    EINER Anfrage (Alpaca erlaubt nur 200 Anfragen pro Minute)."""
    cfg = klein_config()
    ok = set(cfg["sp500"]) | set(cfg["aktien"]) | {"DIA", "GLD"}
    gross = bot.werte_fuer(cfg["strategien"]["rsi2_tag"], cfg, [], ok)
    assert set(cfg["sp500"]) <= set(gross) and {"SPY", "QQQ", "IWM", "DIA"} <= set(gross) and "GLD" not in gross
    alt = bot.werte_fuer(cfg["strategien"]["breakout_tag"], cfg, [], ok)
    assert "GLD" in alt and not (set(cfg["sp500"]) - set(cfg["aktien"])) & set(alt)
    assert bot.werte_fuer(dict(cfg["strategien"]["breakout_4h"], _gruppe="krypto"), cfg, ["BTC/USD"], ok) == ["BTC/USD"]
    assert bot.backtest_veto(None) is None and bot.backtest_veto({"grund": "keine Daten"}) is None
    gut = {"versteckt": {"n": 500, "schnitt_r": 0.03}, "zwillinge": {"geschlagen": 9}}
    assert bot.backtest_veto(gut) is None
    assert "Schnitt" in bot.backtest_veto(dict(gut, versteckt={"n": 500, "schnitt_r": -0.01}))
    assert "Zufall" in bot.backtest_veto(dict(gut, zwillinge={"geschlagen": 4}))
    assert bot.backtest_veto(dict(gut, versteckt={"n": 10, "schnitt_r": -0.5})) is None  # zu wenig Trades
    # Assets: grosse Liste in EINER Anfrage
    gross_liste = [{"symbol": f"X{i}", "tradable": True, "status": "active", "fractionable": True} for i in range(1500)]
    gross_liste += [{"symbol": s, "tradable": True, "status": "active", "fractionable": s != "BITI"}
                    for s in set(bot.gross_werte(cfg)) | set(cfg["aktien"]) | set(cfg["neutral"])
                    | set(cfg["invers_aktien"]) | set(cfg["invers_krypto"])]

    class FakeGross(FakeAlpaca):
        def __call__(self, methode, url, body=None, ok404=False):
            if "asset_class=us_equity" in url:
                self.anfragen.append("/v2/assets?us_equity")
                return gross_liste
            return super().__call__(methode, url, body, ok404)

    fake = FakeGross()
    neu_aufsetzen(fake)
    a = bot.assets_laden({}, cfg, JETZT[0])
    einzel = [x for x in fake.anfragen if x.startswith("/v2/assets/")]
    assert not einzel, einzel[:5]
    assert a["AAPL"]["ok"] and a["AAPL"]["bruchteil"] and a["BITI"]["ok"] and not a["BITI"]["bruchteil"]


def test_notbremse_und_paper():
    fake = FakeAlpaca(equity=400.0)
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 19, 10, tzinfo=timezone.utc)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}, "start_trade": "fertig"}))
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert not z["positionen"], z["positionen"]
    assert any("Notbremse" in x for x in bot.LOG), bot.LOG
    fake2 = FakeAlpaca(konto="123LIVE")
    neu_aufsetzen(fake2)
    try:
        bot.lauf()
        raise AssertionError("haette stoppen muessen")
    except SystemExit:
        pass
    assert not fake2.orders and any("kein Paper-Konto" in x for x in bot.LOG)


def _position(sym, art, strategie, einstieg, stop, tage, **extra):
    return dict({"symbol": sym, "strategie": strategie, "lern": False, "art": art, "einstieg": einstieg, "stop": stop,
                 "stop_start": stop, "ziel": float("inf"), "menge": 0.5, "zeit_kerzen": 60, "ausstieg": "nachziehen",
                 "nachzieh_atr": 3.0, "signal": "ja", "filter": "ja", "bruchteil": False, "bracket": False,
                 "zeit": (JETZT[0] - timedelta(days=tage)).isoformat()}, **extra)


def test_nachzieh_stop_live():
    """Steigender Kurs: Bot zieht den Stop nach, ersetzt die Stop-Order bei Alpaca, R bleibt am ersten Stop."""
    fake = FakeAlpaca(trend=0.004)
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 19, 10, tzinfo=timezone.utc)
    fake.kerzen("ETH/USD", 24, "", "z")  # Tageskurse -> aktueller Preis
    preis = fake.kurse["ETH/USD"]
    stop0 = preis * 0.6
    fake.pos["ETHUSD"] = {"qty": 0.5, "avg": preis * 0.7, "sym": "ETH/USD"}
    alt = fake.neue_order({"symbol": "ETH/USD", "qty": "0.498", "side": "sell", "type": "stop_limit",
                           "time_in_force": "gtc", "stop_price": str(stop0), "limit_price": str(stop0 * 0.995)})
    z = {"version": 3, "gesehen": {}, "start_trade": "fertig",
         "positionen": {"ETH/USD": _position("ETH/USD", "ktag", "trend_ktag", preis * 0.7, stop0, 20)}}
    bot.ZUSTAND.write_text(json.dumps(z))
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    t = z["positionen"]["ETH/USD"]
    assert stop0 < t["stop"] < preis, (stop0, t["stop"], preis)
    assert t["stop_start"] == stop0
    assert fake.orders[alt["id"]]["status"] == "canceled"
    offen = [o for o in fake.orders.values() if o["status"] == "new" and o["symbol"] == "ETH/USD"]
    assert len(offen) == 1 and abs(float(offen[0]["stop_price"]) - t["stop"]) / t["stop"] < 0.001, offen
    assert "Nachzieh-Stop" in bot.PROTOKOLL.read_text()
    assert any(x.startswith("🔒 ETH") for x in bot.LOG), bot.LOG  # Stop jetzt ueber dem Einstieg
    # Stop wird ausgeloest -> Gewinn, R vom ERSTEN Stop gerechnet, Grund "Nachzieh-Stop"
    v = fake.pos.pop("ETHUSD")
    offen[0].update(status="filled", filled_avg_price=str(t["stop"]))
    fake.cash += v["qty"] * t["stop"]
    JETZT[0] += timedelta(minutes=30)
    bot.LOG.clear()
    bot.lauf()
    tr = [x for x in bot.lies_csv(bot.TRADES) if x["symbol"] == "ETH/USD"][-1]
    assert tr["grund"] == "Nachzieh-Stop" and float(tr["r"]) > 0.5, tr
    assert float(tr["stop"]) == stop0 and float(tr["stop_ende"]) > stop0
    assert bot.nt.urteil(tr).startswith("Können"), bot.nt.urteil(tr)


def test_aktien_stop_wird_vorgemerkt():
    """Boerse zu: Tages-Stop fuer Bruchteil-Aktien wird fuer den naechsten Handelstag vorgemerkt (keine Luecke)."""
    fake = FakeAlpaca()
    fake.boerse_offen = False
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 22, 30, tzinfo=timezone.utc)  # 23:30 Wien, Boerse zu
    preis = fake.preis("PG")
    fake.pos["PG"] = {"qty": 0.522, "avg": preis, "sym": "PG"}
    pos = _position("PG", "tag", "breakout_tag", preis, preis * 0.97, 1, bruchteil=True, ziel=preis * 1.06,
                    ausstieg="fest", zeit_kerzen=5)
    pos["menge"] = 0.522
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig", "positionen": {"PG": pos}}))
    bot.lauf()
    stops = [o for o in fake.orders.values() if o["symbol"] == "PG" and o["side"] == "sell" and o["status"] == "new"]
    assert len(stops) == 1 and stops[0]["time_in_force"] == "day" and stops[0]["type"] == "stop", stops
    assert "vorgemerkt" in bot.PROTOKOLL.read_text()
    bot.lauf()  # zweiter Lauf: kein doppelter Stop
    stops = [o for o in fake.orders.values() if o["symbol"] == "PG" and o["side"] == "sell" and o["status"] == "new"]
    assert len(stops) == 1, stops


def test_max_lern_positionen():
    """Schon 2 Lern-Trades offen -> kein dritter (1 Platz bleibt fuer gepruefte, normale Trades)."""
    fake = FakeAlpaca(trend=-0.002)
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 19, 10, tzinfo=timezone.utc)
    pos = {}
    for sym in ("GLD", "TLT"):
        p = fake.preis(sym)
        fake.pos[sym] = {"qty": 0.2, "avg": p, "sym": sym}
        fake.neue_order({"symbol": sym, "qty": "0.2", "side": "sell", "type": "stop", "time_in_force": "day",
                         "stop_price": str(p * 0.9)})
        pos[sym] = _position(sym, "tag", "breakout_tag", p, p * 0.9, 1, bruchteil=True, ziel=p * 1.2,
                             ausstieg="fest", zeit_kerzen=5, menge=0.2, lern=True)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig", "positionen": pos}))
    echt = bot.lade_config
    # Alte Lern-Mechanik (v3.5) per Einstellung noch testbar; v4 hat Lern-Trades aus (lern_zeiten_wien = [])
    bot.lade_config = lambda: dict(echt(), max_lern_positionen=2, lern_zeiten_wien=[10, 14, 18, 21],
                                   lern_positionen_schliessen=False, lern_ohne_markt_filter=True)
    try:
        bot.lauf()
    finally:
        bot.lade_config = echt
    z = json.loads(bot.ZUSTAND.read_text())
    assert set(z["positionen"]) == {"GLD", "TLT"}, list(z["positionen"])
    assert "schon 2 Lern-Trades offen" in bot.PROTOKOLL.read_text()


def test_max_krypto_positionen():
    """2 Krypto-Positionen offen -> keine dritte Krypto (faellt meist gemeinsam). Boerse zu -> keine Aktie dazwischen."""
    fake = FakeAlpaca(trend=0.003)
    fake.boerse_offen = False
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 15, 10, tzinfo=timezone.utc)
    (bot.BT_ERGEBNIS).write_text(json.dumps({"strategien": {
        n: {"bestanden": True} for n in json.loads(bot.CONFIG.read_text())["strategien"]}}))
    pos = {}
    for sym in ("ETH/USD", "SOL/USD"):
        fake.kerzen(sym, 24, "", "z")
        p = fake.kurse[sym]
        fake.pos[sym.replace("/", "")] = {"qty": 0.2, "avg": p, "sym": sym}
        fake.neue_order({"symbol": sym, "qty": "0.199", "side": "sell", "type": "stop_limit", "time_in_force": "gtc",
                         "stop_price": str(p * 0.8), "limit_price": str(p * 0.79)})
        pos[sym] = _position(sym, "ktag", "trend_ktag", p, p * 0.8, 1, menge=0.2, lern=False)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig", "positionen": pos}))
    echt = bot.lade_config
    bot.lade_config = lambda: dict(echt(), nur_schatten=[], max_krypto_positionen=2)  # v4: Krypto sonst nur Schatten
    try:
        bot.lauf()
    finally:
        bot.lade_config = echt
    z = json.loads(bot.ZUSTAND.read_text())
    krypto = [s for s in z["positionen"] if "/" in s]
    assert sorted(krypto) == ["ETH/USD", "SOL/USD"], list(z["positionen"])
    assert "max. Krypto-Positionen" in bot.SCHATTEN.read_text()


def test_max_pro_branche():
    """v3.6: V offen -> kein MA (gleiche Wette). Andere Branche oder leere Liste -> frei. Alle Branchen-Werte sind bekannt."""
    cfg = json.loads(bot.CONFIG.read_text())
    assert bot.branche_voll("MA", {"V": {}}, cfg) == "zahlung"
    assert bot.branche_voll("PSQ", {"SH": {}, "BTC/USD": {}}, cfg) == "index_invers"
    assert bot.branche_voll("JPM", {"V": {}}, cfg) is None
    assert bot.branche_voll("MA", {}, cfg) is None
    assert bot.branche_voll("GLD", {"V": {}, "MA": {}}, cfg) is None
    bekannt = set(cfg["aktien"]) | set(cfg["invers_aktien"]) | set(cfg["invers_krypto"]) | set(cfg["neutral"]) \
        | set(cfg.get("sp500", [])) | set(cfg.get("index_etfs", []))
    assert bot.branche_voll("GOOG", {"GOOGL": {}}, cfg) is not None  # v4: zwei Aktien-Klassen = eine Firma
    for name, werte in cfg["branchen"].items():
        assert set(werte) <= bekannt, (name, set(werte) - bekannt)


def test_ganzes_stueck_ohne_bruchteile():
    """v3.3: BITI hat keine Bruchteile -> 1 ganzes Stueck, solange das Risiko unter HART risiko_max bleibt."""
    fake = FakeAlpaca()
    neu_aufsetzen(fake)
    cfg = bot.lade_config()
    fake.kurse["BITI"] = 58.0
    assets = {"BITI": {"ok": True, "bruchteil": False}}
    konto = {"equity": "483", "cash": "483"}
    z = {"positionen": {}, "tag": {"einstiege": 0}}
    k = {"symbol": "BITI", "preis": 58.0, "stop": 54.5, "ziel": 65.0, "strategie": "breakout_tag", "art": "tag",
         "zeit_kerzen": 5, "info": "test"}
    ok, warum = bot.kaufen(z, cfg, JETZT[0], k, 0.005, True, konto, assets, 0)
    assert ok, warum
    assert z["positionen"]["BITI"]["menge"] == 1 and z["positionen"]["BITI"]["bracket"]
    # Stop viel zu weit weg (Risiko 18 $ > 2 % von 483 $) -> kein Kauf
    z2 = {"positionen": {}, "tag": {"einstiege": 0}}
    ok, warum = bot.kaufen(z2, cfg, JETZT[0], dict(k, stop=40.0), 0.005, True, konto, assets, 0)
    assert not ok and warum == "keine Bruchteile moeglich", warum


def test_gewinn_sichern():
    """v3.3: Kurs war +1R im Plus -> Stop wandert auf Einstieg + Gebuehren (auch bei festem Ziel)."""
    fake = FakeAlpaca(trend=0.004)
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 19, 10, tzinfo=timezone.utc)
    fake.kerzen("ETH/USD", 24, "", "z")
    preis = fake.kurse["ETH/USD"]
    e, stop0 = preis * 0.95, preis * 0.92  # 1R = 0,03 * preis, Kurs schon > +1R
    fake.pos["ETHUSD"] = {"qty": 0.5, "avg": e, "sym": "ETH/USD"}
    fake.neue_order({"symbol": "ETH/USD", "qty": "0.498", "side": "sell", "type": "stop_limit",
                     "time_in_force": "gtc", "stop_price": str(stop0), "limit_price": str(stop0 * 0.995)})
    pos = _position("ETH/USD", "4h", "ruecksetzer_4h", e, stop0, 0.2, ziel=preis * 1.5, ausstieg="fest",
                    zeit_kerzen=99)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig",
                                       "positionen": {"ETH/USD": pos}}))
    bot.lauf()
    t = json.loads(bot.ZUSTAND.read_text())["positionen"]["ETH/USD"]
    assert t["stop"] >= e * 1.005 - 1e-6 and t["stop_start"] == stop0, (t["stop"], e)


def test_schatten_nicht_doppelt():
    """v3.3: pro Wert + Strategie nur 1 offener Schatten-Trade."""
    neu_aufsetzen(FakeAlpaca())
    k = {"schluessel": "PG|trend_tag|1", "symbol": "PG", "strategie": "trend_tag", "kerze_t": JETZT[0].isoformat(),
         "preis": 170.0, "stop": 165.0, "ziel": float("inf"), "zeit_kerzen": 60, "filter": False}
    bot.schatten_neu({}, k, JETZT[0], "Markt-Filter")
    bot.schatten_neu({}, dict(k, schluessel="PG|trend_tag|2"), JETZT[0], "Markt-Filter")
    bot.schatten_neu({}, dict(k, schluessel="PG|breakout_tag|2", strategie="breakout_tag"), JETZT[0], "Markt-Filter")
    assert len(bot.lies_csv(bot.SCHATTEN)) == 2


def test_aktien_stop_tausch_stuerzt_nicht_ab():
    """v3.4 (BITI 12.-14.12.): Stop nachziehen bei Boerse zu / haengendem Storno -> kein Absturz, alter Stop bleibt,
    sobald das Storno fertig ist und die Boerse offen hat, kommt der hoehere Stop."""
    fake = FakeAlpaca(trend=0.004)
    fake.qty_sperre = True
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 12, 6, 56, tzinfo=timezone.utc)  # Sa 07:56 Wien, Boerse zu
    fake.boerse_offen = False
    preis = fake.preis("BITI")
    stop0 = preis * 0.6
    fake.pos["BITI"] = {"qty": 1.0, "avg": preis * 0.7, "sym": "BITI"}
    alt = fake.neue_order({"symbol": "BITI", "qty": "1", "side": "sell", "type": "stop", "time_in_force": "gtc",
                           "stop_price": str(stop0)})
    pos = _position("BITI", "tag", "breakout_tag_lauf", preis * 0.7, stop0, 20)
    pos["menge"] = 1.0
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig",
                                       "positionen": {"BITI": pos}}))

    def biti():
        return json.loads(bot.ZUSTAND.read_text())["positionen"]["BITI"]

    def biti_stops():
        return [o for o in fake.orders.values() if o["symbol"] == "BITI" and o["side"] == "sell"
                and o["status"] in ("new", "pending_cancel")]

    bot.lauf()  # 1) Boerse zu -> nichts anfassen
    assert fake.orders[alt["id"]]["status"] == "new" and biti()["stop"] == stop0
    # 2) Storno haengt noch (pending_cancel), Boerse offen -> kein zweites Loeschen, kein Absturz
    fake.orders[alt["id"]]["status"] = "pending_cancel"
    fake.boerse_offen = True
    JETZT[0] = datetime(2026, 12, 14, 15, 10, tzinfo=timezone.utc)  # Mo 16:10 Wien
    bot.lauf()
    assert biti()["stop"] == stop0 and biti_stops() == [fake.orders[alt["id"]]]
    assert "FEHLER" not in bot.PROTOKOLL.read_text()
    # 3) Storno fertig -> neuer, hoeherer Stop (genau 1 Stop-Order)
    fake.orders[alt["id"]]["status"] = "canceled"
    JETZT[0] += timedelta(minutes=30)
    bot.lauf()
    t, offen = biti(), biti_stops()
    assert t["stop"] > stop0 and len(offen) == 1, (t["stop"], offen)
    assert abs(float(offen[0]["stop_price"]) - t["stop"]) / t["stop"] < 0.001
    # 4) Boerse offen, Alpaca storniert aber langsam -> alter Stop bleibt gemerkt, kein Absturz
    fake.storno_haengt = True
    fake.kurse["BITI"] *= 1.0  # gleicher Kurs
    s1 = t["stop"]
    t2 = dict(t, stop=s1 * 0.9)  # so tun, als waere der Stop noch tief -> Bot will nachziehen
    offen[0]["stop_price"] = str(s1 * 0.9)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig",
                                       "positionen": {"BITI": t2}}))
    JETZT[0] += timedelta(minutes=30)
    bot.lauf()
    assert abs(biti()["stop"] - s1 * 0.9) < 1e-6 and "FEHLER" not in bot.PROTOKOLL.read_text()
    bot.lauf()  # naechster Lauf: Storno haengt noch -> wieder kein Absturz
    assert "FEHLER" not in bot.PROTOKOLL.read_text()


def test_fehler_bei_einem_wert_stoppt_nicht_alles():
    """v3.4: Fehler bei einer Position -> wird gemeldet, die anderen Positionen laufen normal weiter."""
    fake = FakeAlpaca(trend=0.004)
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 19, 10, tzinfo=timezone.utc)
    fake.kerzen("ETH/USD", 24, "", "z")
    preis = fake.kurse["ETH/USD"]
    stop0 = preis * 0.6
    fake.pos["ETHUSD"] = {"qty": 0.5, "avg": preis * 0.7, "sym": "ETH/USD"}
    fake.neue_order({"symbol": "ETH/USD", "qty": "0.498", "side": "sell", "type": "stop_limit",
                     "time_in_force": "gtc", "stop_price": str(stop0), "limit_price": str(stop0 * 0.995)})
    kaputt = _position("PG", "tag", "breakout_tag", 170.0, 160.0, 3)  # PG ist bei Alpaca weg -> schluss_info
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig", "positionen": {
        "PG": kaputt, "ETH/USD": _position("ETH/USD", "ktag", "trend_ktag", preis * 0.7, stop0, 20)}}))
    echt = bot.schluss_info

    def kaputte_info(sym, seit):
        if sym == "PG":
            raise RuntimeError("GET /v2/orders -> 500: kaputt")
        return echt(sym, seit)

    bot.schluss_info = kaputte_info
    try:
        bot.lauf()  # darf nicht abstuerzen
    finally:
        bot.schluss_info = echt
    z = json.loads(bot.ZUSTAND.read_text())
    assert z["positionen"]["ETH/USD"]["stop"] > stop0  # ETH wurde trotzdem nachgezogen
    assert "PG" in z["positionen"]  # PG nicht vergessen, naechster Lauf probiert es wieder
    assert "FEHLER" in bot.PROTOKOLL.read_text() and "PG:" in bot.PROTOKOLL.read_text()


def _regel_kerzen_mit_erholung(sym, fake, ende):
    """Aufwaertstrend, Ruecksetzer, letzte fertige Kerze klar ueber dem 5-Tage-Schnitt (Regel-Verkauf faellig)."""
    basis = [100 * 1.002 ** i for i in range(300)]
    schl = basis + [basis[-1] * 0.97, basis[-1] * 0.95, basis[-1] * 1.02, basis[-1] * 1.02]
    fake.serien[sym] = _tageskerzen(schl, ende)
    fake.kurse[sym] = schl[-1]
    return basis[-1] * 0.95


def test_vor_boersenstart_nichts_wegwerfen():
    """Zweite Meinung (CRITICAL): Lauf VOR Boersenstart mit 6 Positionen darf die Signale des Tages nicht
    wegwerfen. Erster Lauf mit offener Boerse: zuerst Regel-Verkaeufe, dann Kaeufe in die frei gewordenen Plaetze."""
    fake = FakeAlpaca(trend=0.004)
    cfg = klein_config()
    gehalten = cfg["sp500"][12:18]
    fake.dips = set(cfg["sp500"][:8])
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 30, 13, 5, tzinfo=timezone.utc)  # 14:05 Wien, Boerse noch zu
    pos = {}
    for sym in gehalten:
        e = _regel_kerzen_mit_erholung(sym, fake, JETZT[0].replace(hour=0, minute=0))
        fake.pos[sym] = {"qty": 0.2, "avg": e, "sym": sym}
        fake.neue_order({"symbol": sym, "qty": "0.2", "side": "sell", "type": "stop", "time_in_force": "day",
                         "stop_price": str(e * 0.9)})
        pos[sym] = _position(sym, "tag", "rsi2_tag", e, e * 0.9, 0, ausstieg="regel", regel="schluss_ueber_sma",
                             regel_sma=5, zeit_kerzen=10, bruchteil=True, menge=0.2,
                             zeit=datetime(2026, 12, 28, 15, 0, tzinfo=timezone.utc).isoformat())
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "positionen": pos}))
    fake.boerse_offen = False
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert set(z["positionen"]) == set(gehalten)
    assert not [k for k in z["gesehen"] if "|rsi2_tag|" in k], z["gesehen"]  # nichts verbraucht
    assert not [x for x in bot.lies_csv(bot.SCHATTEN) if x["strategie"] == "rsi2_tag"]
    fake.boerse_offen = True
    JETZT[0] = datetime(2026, 12, 30, 15, 10, tzinfo=timezone.utc)
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    verkauft = [x for x in bot.lies_csv(bot.TRADES) if x["grund"] == "Regel"]
    assert len(verkauft) == 6, bot.lies_csv(bot.TRADES)
    assert z["positionen"] and set(z["positionen"]) <= fake.dips, z["positionen"]


def test_kauf_ohne_fill_und_verkauf_haengt():
    """Zweite Meinung: Kauf-Limit nicht erreicht -> Signal bleibt (naechster Lauf kauft). Verkauf nicht sofort
    ausgefuehrt -> Order wird NICHT storniert, Position bleibt im Bot, kein falscher Trade."""
    fake = FakeAlpaca(trend=0.004)
    fake.dips = set(klein_config()["sp500"][:3])
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 29, 15, 10, tzinfo=timezone.utc)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}}))
    fake.kein_fill = True
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert not z["positionen"] and not [k for k in z["gesehen"] if "|rsi2_tag|" in k], z["gesehen"]
    assert "naechster Lauf probiert es wieder" in bot.PROTOKOLL.read_text()
    fake.kein_fill = False
    JETZT[0] += timedelta(minutes=30)
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert z["positionen"], bot.LOG
    # Verkauf haengt: Regel-Verkauf faellig, Alpaca fuehrt nicht sofort aus
    sym = klein_config()["sp500"][20]
    fake2 = FakeAlpaca()
    neu_aufsetzen(fake2)
    JETZT[0] = datetime(2026, 12, 30, 15, 10, tzinfo=timezone.utc)
    e = _regel_kerzen_mit_erholung(sym, fake2, JETZT[0].replace(hour=0, minute=0))
    fake2.pos[sym] = {"qty": 0.2, "avg": e, "sym": sym}
    p = _position(sym, "tag", "rsi2_tag", e, e * 0.9, 0, ausstieg="regel", regel="schluss_ueber_sma", regel_sma=5,
                  zeit_kerzen=10, bruchteil=True, menge=0.2,
                  zeit=datetime(2026, 12, 28, 15, 0, tzinfo=timezone.utc).isoformat())
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "positionen": {sym: p}}))
    fake2.verkauf_haengt = True
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert sym in z["positionen"] and z["positionen"][sym].get("verkauf_wartet"), z["positionen"]
    assert not bot.lies_csv(bot.TRADES)
    sells = [o for o in fake2.orders.values() if o["symbol"] == sym and o["side"] == "sell" and o["type"] == "market"]
    assert sells and sells[-1]["status"] == "new"  # nicht storniert
    # Alpaca fuehrt aus -> naechster Lauf bucht den Trade mit dem echten Preis
    fake2.verkauf_haengt = False
    v = fake2.pos.pop(sym)
    sells[-1].update(status="filled", filled_avg_price=str(fake2.kurse[sym]))
    fake2.cash += v["qty"] * fake2.kurse[sym]
    JETZT[0] += timedelta(minutes=30)
    bot.lauf()
    tr = bot.lies_csv(bot.TRADES)
    assert len(tr) == 1 and sym not in json.loads(bot.ZUSTAND.read_text())["positionen"], tr
    assert tr[0]["grund"] == "Regel", tr  # Grund vom eigenen Verkauf, nicht "Markt"


def test_assets_kaputt():
    """Zweite Meinung: Asset-Liste kaputt -> gestrige Liste, keine 550 Einzel-Anfragen, Positionen werden trotzdem
    verwaltet (Stop wird gesetzt)."""
    fake = FakeAlpaca()
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 29, 15, 10, tzinfo=timezone.utc)
    cfg = klein_config()
    alt = {"_datum": "2026-12-28", **{s: {"ok": True, "bruchteil": True} for s in bot.gross_werte(cfg) + cfg["aktien"]}}
    sym = cfg["sp500"][5]
    p0 = fake.preis(sym)
    fake.pos[sym] = {"qty": 0.2, "avg": p0, "sym": sym}
    p = _position(sym, "tag", "rsi2_tag", p0, p0 * 0.9, 0, ausstieg="regel", regel="schluss_ueber_sma", regel_sma=5,
                  zeit_kerzen=10, bruchteil=True, menge=0.2)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "positionen": {sym: p}, "assets": alt}))
    fake.assets_kaputt = True
    bot.lauf()
    einzel = [x for x in fake.anfragen if x.startswith("/v2/assets/")]
    assert len(einzel) == 0, einzel[:5]
    assert any(o["symbol"] == sym and o["side"] == "sell" and o["type"] == "stop" and o["status"] == "new"
               for o in fake.orders.values())  # Stop gesetzt, obwohl die Asset-Liste kaputt war


def test_order_abgelehnt_und_alter_asset_cache():
    """Zweite Meinung (Runde 2): abgelehnte Order -> nur dieses Signal faellt weg (Schatten), Lauf geht weiter und
    kauft das naechste. Am Umstellungs-Tag liegt ein v3-Asset-Cache (nur ~40 Werte) vor -> trotzdem neu laden."""
    fake = FakeAlpaca(trend=0.004)
    cfg = klein_config()
    fake.dips = set(cfg["sp500"][:12])
    neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 29, 15, 10, tzinfo=timezone.utc)
    v3_cache = {"_datum": "2026-12-29", **{s: {"ok": True, "bruchteil": True} for s in cfg["aktien"] + cfg["neutral"]}}
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}, "assets": v3_cache}))
    fake.ablehnen = set(cfg["sp500"][:12])  # alle Kauf-Orders werden abgelehnt
    bot.lauf()  # darf nicht abstuerzen
    assert "/v2/assets" in fake.anfragen  # alter Cache (zu wenige Werte) -> grosse Liste neu geladen
    z = json.loads(bot.ZUSTAND.read_text())
    assert not z["positionen"]
    sch = [x for x in bot.lies_csv(bot.SCHATTEN) if x["strategie"] == "rsi2_tag"]
    assert sch and all(x["warum_nicht"].startswith("Order abgelehnt") for x in sch), [x["warum_nicht"] for x in sch]
    assert "Order abgelehnt" in bot.PROTOKOLL.read_text() and (bot.BERICHT).exists()
    # nur EIN Wert wird abgelehnt -> die anderen werden gekauft
    fake2 = FakeAlpaca(trend=0.004)
    fake2.dips = set(cfg["sp500"][:12])
    neu_aufsetzen(fake2)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}}))
    erster = None
    fake2.ablehnen = set()
    bot.lauf()
    gekauft = list(json.loads(bot.ZUSTAND.read_text())["positionen"])
    erster = gekauft[0]
    fake3 = FakeAlpaca(trend=0.004)
    fake3.dips = set(cfg["sp500"][:12])
    fake3.ablehnen = {erster}
    neu_aufsetzen(fake3)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}}))
    bot.lauf()
    pos = json.loads(bot.ZUSTAND.read_text())["positionen"]
    assert erster not in pos and len(pos) == 6, (erster, list(pos))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
    print("Alle Bot-Tests bestanden.")
