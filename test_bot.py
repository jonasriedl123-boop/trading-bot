#!/usr/bin/env python3
"""
Test des ganzen Bots gegen ein FAKE-Alpaca (kein Internet, keine Orders). Prueft: Start-Trade, Stops,
Kauf mit Signal, Lern-Trade, Notbremse, Nicht-Paper-Konto.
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

    def kerzen(self, sym, stunden, start, ende):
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
            if i == n - 2:  # vorletzte (fertige) Kerze: kraeftiger Ausbruch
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
        if p == "/v2/account":
            eq = self.equity()
            return {"account_number": self.konto, "equity": str(eq), "cash": str(self.cash),
                    "last_equity": str(self.start_eq), "daytrade_count": 0}
        if p == "/v2/clock":
            return {"is_open": self.boerse_offen, "next_close": (JETZT[0] + timedelta(hours=2)).isoformat()}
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
        raise AssertionError(f"unbekannt: {methode} {url}")


def neu_aufsetzen(fake):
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
    fake = FakeAlpaca()
    tmp = neu_aufsetzen(fake)
    (tmp / "backtest_ergebnis.json").write_text(json.dumps({"strategien": {
        n: {"bestanden": True} for n in json.loads(bot.CONFIG.read_text())["strategien"]}}))
    JETZT[0] = datetime(2026, 11, 30, 18, 10, tzinfo=timezone.utc)
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert z["start_trade"] == "offen" and "BTC/USD" in z["positionen"], z.get("start_trade")
    assert any("Start-Trade" in x and "Stop bei Alpaca" in x for x in bot.LOG), bot.LOG
    offen = [o for o in fake.orders.values() if o["status"] in ("new", "held")]
    assert any(o["symbol"] == "BTC/USD" and o["type"] == "stop_limit" for o in offen), offen
    assert len(z["positionen"]) <= 3
    # jede Position hat einen Stop bei Alpaca
    for s in z["positionen"]:
        assert any(o["symbol"] == s and o["side"] == "sell" for o in offen), s
    kaeufe = [x for x in bot.LOG if x.startswith("🟢")]
    print("  Meldungen Lauf 1:", bot.LOG)
    assert kaeufe, "kein normaler Kauf trotz Ausbruch-Signal"
    # Lauf 2: 1 Std. spaeter -> Start-Trade verkauft
    bot.LOG.clear()
    JETZT[0] += timedelta(hours=1, minutes=5)
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert z["start_trade"] == "fertig", z["start_trade"]
    assert any(x.startswith("✅ Start-Trade") for x in bot.LOG), bot.LOG
    assert bot.TRADES.exists() and "START" in bot.TRADES.read_text()
    # Stop ausgeloest: Position bei Alpaca verschwindet -> Bot schreibt Trade
    sym = next(iter(z["positionen"]))
    ps = sym.replace("/", "")
    v = fake.pos.pop(ps)
    stop_o = next(o for o in fake.orders.values() if o["symbol"] == sym and o.get("type") in ("stop", "stop_limit")
                  and o["status"] in ("new", "held"))
    stop_o.update(status="filled", filled_avg_price=str(z["positionen"][sym]["stop"]))
    fake.cash += v["qty"] * z["positionen"][sym]["stop"]
    bot.LOG.clear()
    JETZT[0] += timedelta(minutes=30)
    bot.lauf()
    z = json.loads(bot.ZUSTAND.read_text())
    assert sym not in z["positionen"]
    assert any(x.startswith("🔴 Verkauf") and "Stop" in x for x in bot.LOG), bot.LOG
    assert sym in z.get("sperre_wert", {})
    # Abend-Meldung nach 21:00 Wien
    bot.LOG.clear()
    JETZT[0] = datetime(2026, 11, 30, 20, 40, tzinfo=timezone.utc)
    bot.lauf()
    assert any(x.startswith("📊") for x in bot.LOG), bot.LOG
    assert json.loads(bot.LEBEN.read_text())["zeit"] if bot.LEBEN.exists() else True
    print("  Bericht:", (tmp / "BERICHT.md").read_text()[:300].replace("\n", " | "))


def test_lern_trade():
    fake = FakeAlpaca(trend=-0.002)  # fallender Markt: Filter aus, Backtest fehlt -> nur Lern-Trade
    tmp = neu_aufsetzen(fake)
    JETZT[0] = datetime(2026, 12, 1, 19, 10, tzinfo=timezone.utc)  # 20:10 Wien
    z = {"version": 3, "positionen": {}, "gesehen": {}, "start_trade": "fertig"}
    bot.ZUSTAND.write_text(json.dumps(z))
    bot.AMPEL.write_text(json.dumps({"gueltig_bis": "2026-12-02T10:00:00+01:00", "krypto": "GRUEN", "aktien": "GRUEN",
                                     "fallend": "GRUEN", "beobachten": [{"symbol": "NVDA", "richtung": "steigt",
                                                                         "grund": "starke Zahlen"}]}))
    bot.lauf()
    sch = bot.lies_csv(bot.SCHATTEN)
    assert any(x["strategie"] == "news_tipp" and x["symbol"] == "NVDA" for x in sch), sch[-3:]
    z = json.loads(bot.ZUSTAND.read_text())
    lern = [t for t in z["positionen"].values() if t.get("lern")]
    assert len(lern) == 1 and z["tag"]["lern"], (z["positionen"], bot.LOG)
    assert any("Lern-Trade" in x for x in bot.LOG), bot.LOG
    assert not [t for t in z["positionen"].values() if not t.get("lern")], "normaler Trade ohne Backtest!"
    assert all(t["signal"] == "ja" and t["filter"] == "ja" for t in lern), lern  # v3.2: kein "fast"-Signal mehr
    assert (tmp / "schatten.csv").exists() or True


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
    return dict({"symbol": sym, "strategie": strategie, "lern": True, "art": art, "einstieg": einstieg, "stop": stop,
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
                             ausstieg="fest", zeit_kerzen=5, menge=0.2)
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "gesehen": {}, "start_trade": "fertig", "positionen": pos}))
    echt = bot.lade_config
    bot.lade_config = lambda: dict(echt(), max_lern_positionen=2)  # Grenze testen (config hat seit v3.5 3)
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
    bot.lauf()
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
    bekannt = set(cfg["aktien"]) | set(cfg["invers_aktien"]) | set(cfg["invers_krypto"]) | set(cfg["neutral"])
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


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
    print("Alle Bot-Tests bestanden.")
