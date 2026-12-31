#!/usr/bin/env python3
"""Tests fuer das Kern-Depot (v5) gegen das Fake-Alpaca aus test_bot.py:  python3 test_kern.py"""
import json
from datetime import datetime, timedelta, timezone

import test_bot as tb
from test_bot import JETZT, FakeAlpaca, bot, neu_aufsetzen

U = timezone.utc
KERN = ["SPY", "EFA", "IEF", "GLD", "VNQ"]


class Fake(FakeAlpaca):
    """kann zusaetzlich Orders in $ (notional) und Markt-Verkaeufe"""
    def neue_order(self, b):
        sym = b["symbol"]
        if b.get("type") == "market" and sym in KERN:
            assert b["time_in_force"] == "day"
            if b["side"] == "buy" and (self.kein_fill or sym in self.ablehnen):
                return super().neue_order(b)
            p = self.preis(sym)
            if b["side"] == "buy":
                assert float(b["notional"]) <= self.cash + 1e-6, "mehr gekauft als Bargeld da ist"
                return super().neue_order({**b, "qty": str(float(b["notional"]) / p)})
            q = float(b["qty"]) if "qty" in b else float(b["notional"]) / p
            assert q <= self.pos[sym]["qty"] + 1e-9
            self.pos[sym]["qty"] -= q
            if self.pos[sym]["qty"] < 1e-9:
                del self.pos[sym]
            self.cash += q * p
            self.n += 1
            o = dict(b, id=f"o{self.n}", status="filled", filled_qty=str(q), filled_avg_price=str(p), legs=[])
            self.orders[o["id"]] = o
            return o
        return super().neue_order(b)


def kern_config():
    c = tb.ECHT_CONFIG()
    c["sp500"] = c["sp500"][:5]
    if not TAGES_TRADES[0]:
        c["nur_schatten"].append("rsi2_tag")
    return c


TAGES_TRADES = [False]


def start(jetzt, hoch, equity=480.0):
    JETZT[0] = jetzt
    f = Fake(equity=equity)
    kurse(f, jetzt, hoch)
    neu_aufsetzen(f)
    bot.lade_config = kern_config
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}, "start_trade": "ok"}))
    return f


def kurse(f, jetzt, hoch):
    for s in KERN:
        w = [100 + i * 0.1 for i in range(420)] if s in hoch else [142 - i * 0.1 for i in range(420)]
        f.serien[s] = tb._tageskerzen(w, jetzt - timedelta(days=1))
        f.kurse[s] = w[-1]


def z():
    return json.loads(bot.ZUSTAND.read_text())


def test_kauf_nur_ueber_schnitt_und_ohne_stop():
    f = start(datetime(2027, 1, 4, 15, 0, tzinfo=U), {"SPY", "GLD"})
    bot.lauf()
    assert set(f.pos) == {"SPY", "GLD"}, (f.pos, bot.LOG)
    for s in f.pos:
        assert abs(f.pos[s]["qty"] * f.preis(s) - 0.17 * 480) < 1
    assert z()["kern"]["monat"] == "2026-12" and z()["kern"]["fertig"]
    assert not z()["positionen"], "Kern darf nicht als MANUELL mit 3 % Stop uebernommen werden"
    n = len(f.orders)
    JETZT[0] += timedelta(hours=1)
    bot.lauf()
    assert len(f.orders) == n, "gleicher Monat -> nichts mehr tun"
    assert "Kern-Depot" in bot.BERICHT.read_text(encoding="utf-8")


def test_monatswechsel_verkauft_und_kauft():
    f = start(datetime(2027, 1, 4, 15, 0, tzinfo=U), {"SPY", "GLD"})
    bot.lauf()
    JETZT[0] = datetime(2027, 2, 1, 15, 0, tzinfo=U)
    kurse(f, JETZT[0], {"SPY", "IEF"})
    bot.lauf()
    assert set(f.pos) == {"SPY", "IEF"}, (f.pos, bot.LOG)
    assert z()["kern"]["monat"] == "2027-01"


def test_boerse_zu_und_neuer_versuch():
    f = start(datetime(2027, 1, 4, 13, 0, tzinfo=U), set(KERN))
    f.boerse_offen = False
    bot.lauf()
    assert not f.pos and not z()["kern"].get("fertig")
    f.boerse_offen = True
    f.ablehnen = {"GLD"}
    bot.lauf()
    assert set(f.pos) == set(KERN) - {"GLD"} and not z()["kern"]["fertig"], bot.LOG
    f.ablehnen = set()
    bot.lauf()
    assert set(f.pos) == set(KERN) and z()["kern"]["fertig"]
    assert f.cash > 0.10 * 480, "rund 15 % bleiben Bargeld"


def test_notbremse_kauft_nicht_verkauft_aber():
    f = start(datetime(2027, 1, 4, 15, 0, tzinfo=U), {"SPY"}, equity=400.0)
    f.pos["VNQ"] = {"qty": 0.2, "avg": 100.0, "sym": "VNQ"}
    bot.lauf()
    assert "VNQ" not in f.pos and "SPY" not in f.pos, (f.pos, bot.LOG)


def test_signal_ist_monatsende_nicht_heute():
    import kern
    import strategien as st
    t0 = datetime(2026, 3, 1, tzinfo=U)
    k = [{"t": t0 + timedelta(days=i), "o": 100, "h": 101, "l": 99, "c": 100 + i * 0.1, "v": 1} for i in range(320)]
    now = k[-1]["t"] + timedelta(days=1)
    for x in k:
        if (x["t"].year, x["t"].month) == (now.year, now.month):
            x["c"] = 1.0  # Absturz NACH dem Monatsende darf das Signal nicht aendern
    assert kern.monats_signal(st.vorberechnen(k), now) == ("2026-12", True)
    assert kern.monats_signal(st.vorberechnen(k[:150]), now) is None


def test_haengende_order_nicht_doppelt():
    f = start(datetime(2027, 1, 4, 15, 0, tzinfo=U), set(KERN))
    f.kein_fill = True
    bot.lauf()
    n = len(f.orders)
    assert n == 5 and not f.pos
    f.kein_fill = False
    bot.lauf()
    assert len(f.orders) == n and not f.pos, "Order haengt noch -> keine zweite"
    for o in f.orders.values():
        o["status"] = "expired"
    bot.lauf()
    assert set(f.pos) == set(KERN)


def test_tages_trades_klein_und_getrennt():
    """v5.1: max. 3 pro Tag, je max. 2,5 %, auch bei fallendem Markt, nie in den Kern-ETFs, am naechsten Tag weiter."""
    TAGES_TRADES[0] = True
    try:
        f = start(datetime(2027, 1, 4, 15, 0, tzinfo=U), {"GLD"})
        c = tb.ECHT_CONFIG()
        f.trend = 0.004
        f.dips = set(c["sp500"][:5]) | {"GLD"}
        bot.lauf()
        einzel = {s: p for s, p in f.pos.items() if s not in KERN}
        assert set(f.pos) & set(KERN) == {"GLD"}, f.pos
        assert len(einzel) == 3, (einzel, bot.PROTOKOLL.read_text()[-800:])
        for s, p in einzel.items():
            assert p["qty"] * f.preis(s) <= 0.0251 * 480
            assert any(o["symbol"] == s and o["side"] == "sell" and o["type"] == "stop" for o in f.orders.values()), "Stop fehlt"
        JETZT[0] += timedelta(hours=1)
        bot.lauf()
        assert len([s for s in f.pos if s not in KERN]) == 3, "max. 3 am Tag"
        assert abs(f.pos["GLD"]["qty"] * f.preis("GLD") - 0.17 * 480) < 1
    finally:
        TAGES_TRADES[0] = False


def test_alter_asset_cache_ohne_kern_etfs():
    """Am Umstellungstag kennt der gespeicherte Cache EFA/VNQ nicht -> neu laden statt nie kaufen."""
    f = start(datetime(2027, 1, 4, 15, 0, tzinfo=U), set(KERN))
    c = kern_config()
    alt = {s: {"ok": True, "bruchteil": True} for s in c["aktien"] + c["neutral"] + c["invers_aktien"]
           + c["invers_krypto"] + c["sp500"] + c["index_etfs"]}
    alt["_datum"] = "2027-01-04"
    bot.ZUSTAND.write_text(json.dumps({"version": 3, "positionen": {}, "gesehen": {}, "assets": alt}))
    bot.lauf()
    assert set(f.pos) == set(KERN), bot.PROTOKOLL.read_text()


def test_keine_daten_nichts_tun():
    f = start(datetime(2027, 1, 4, 15, 0, tzinfo=U), set(KERN))
    voll = f.serien["EFA"]
    f.serien["EFA"] = voll[-50:]
    bot.lauf()
    assert not f.pos
    assert "FEHLER" in bot.PROTOKOLL.read_text() and "Kern-Depot steht" in bot.BERICHT.read_text(encoding="utf-8")
    f.serien["EFA"] = voll
    bot.lauf()
    assert set(f.pos) == set(KERN) and "problem" not in z()["kern"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"ok  {name}")
    print("Alle Kern-Tests bestanden.")
