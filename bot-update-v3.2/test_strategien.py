#!/usr/bin/env python3
"""
Tests mit Fake-Kursen (BOT-PLAN Teil B 10.4): rechnet der Code richtig und nutzt er KEINE Zukunfts-Daten?
  python3 test_strategien.py
"""
import json
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import strategien as st

CFG = json.loads((Path(__file__).resolve().parent / "config.json").read_text(encoding="utf-8"))


def fake_kerzen(n, seed=1, start=100.0, drift=0.0005, vola=0.02):
    rnd = random.Random(seed)
    t0 = datetime(2022, 1, 1, tzinfo=timezone.utc)
    out, c = [], start
    for i in range(n):
        o = c
        c = max(1.0, o * math.exp(rnd.gauss(drift, vola)))
        h = max(o, c) * (1 + abs(rnd.gauss(0, vola / 2)))
        l = min(o, c) * (1 - abs(rnd.gauss(0, vola / 2)))
        out.append({"t": t0 + timedelta(hours=4 * i), "o": o, "h": h, "l": l, "c": c, "v": rnd.uniform(100, 1000)})
    return out


def test_indikatoren():
    x = [1, 2, 3, 4, 5, 6]
    assert st.sma(x, 3)[2:] == [2, 3, 4, 5]
    assert st.roll(x, 3)[2:] == [3, 4, 5, 6]
    assert st.roll([5, 4, 3, 2, 1, 0], 3, groesstes=False)[2:] == [3, 2, 1, 0]
    assert st.rsi([float(i) for i in range(30)])[-1] == 100.0
    k = fake_kerzen(50)
    a = st.atr([b["h"] for b in k], [b["l"] for b in k], [b["c"] for b in k])
    assert a[13] is None and a[14] > 0


def test_keine_zukunftsdaten():
    """Signal an Stelle i muss gleich sein, egal ob die Kerzen danach existieren oder komplett anders sind."""
    k = fake_kerzen(700, seed=7)
    voll = st.vorberechnen(k)
    for name, s in CFG["strategien"].items():
        for i in range(260, 700, 37):
            kurz_ind = st.vorberechnen(k[:i + 1])
            anders = k[:i + 1] + fake_kerzen(50, seed=99, start=k[i]["c"] * 3)  # verrueckte Zukunft
            anders_ind = st.vorberechnen(anders)
            a, b, c = (st.signal(name, voll, i, s), st.signal(name, kurz_ind, i, s), st.signal(name, anders_ind, i, s))
            assert a == b == c, (name, i, a, b)


def test_breakout_erkennt_ausbruch():
    k = [{"t": datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(days=i), "o": 100, "h": 101, "l": 99,
          "c": 100 + (i % 3) * 0.1, "v": 1} for i in range(260)]
    k[-1] = dict(k[-1], o=100, h=110, c=109)  # klarer Ausbruch
    ind = st.vorberechnen(k)
    sg = st.signal("breakout_tag", ind, len(k) - 1, CFG["strategien"]["breakout_tag"])
    assert sg["signal"], sg
    sg4 = st.signal("breakout_4h", ind, len(k) - 1, CFG["strategien"]["breakout_4h"])
    assert sg4["signal"] and sg4["staerke"] == 1.0
    sg_vor = st.signal("breakout_tag", ind, len(k) - 2, CFG["strategien"]["breakout_tag"])
    assert not sg_vor["signal"]


def test_simulation_rechnet_richtig():
    """Fake-Trade: Einstieg 100, ATR bekannt -> Ziel muss genau +ziel_r R bringen (ohne Gebuehr)."""
    t0 = datetime(2020, 1, 1, tzinfo=timezone.utc)
    k = [{"t": t0 + timedelta(days=i), "o": 100, "h": 101, "l": 99, "c": 100, "v": 1} for i in range(260)]
    k.append({"t": t0 + timedelta(days=260), "o": 100, "h": 106, "l": 99.5, "c": 105, "v": 1})  # Ausbruch
    k.append({"t": t0 + timedelta(days=261), "o": 105, "h": 105.5, "l": 104.8, "c": 105.2, "v": 1})  # Einstieg 105
    k.append({"t": t0 + timedelta(days=262), "o": 105.2, "h": 200, "l": 105, "c": 150, "v": 1})  # Ziel sicher
    ind = st.vorberechnen(k)
    s = CFG["strategien"]["breakout_tag"]
    tr = st.simuliere(k, ind, "breakout_tag", s)
    assert len(tr) == 1 and tr[0]["grund"] == "Ziel" and tr[0]["ein"] == 105, tr
    assert abs(tr[0]["r"] - s["ziel_r"]) < 1e-9, tr
    tr_g = st.simuliere(k, ind, "breakout_tag", s, gebuehr=0.0025)
    assert tr_g[0]["r"] < tr[0]["r"]
    # Stop: Kerze faellt durch den Stop -> genau -1R (ohne Luecke)
    k2 = k[:-1] + [{"t": t0 + timedelta(days=262), "o": 105.2, "h": 105.3, "l": 50, "c": 60, "v": 1}]
    tr2 = st.simuliere(k2, st.vorberechnen(k2), "breakout_tag", s)
    assert tr2[0]["grund"] == "Stop" and abs(tr2[0]["r"] + 1) < 1e-9, tr2
    # Luecke unter den Stop -> Eroeffnungskurs (schlechter als -1R)
    k3 = k[:-1] + [{"t": t0 + timedelta(days=262), "o": 80, "h": 81, "l": 79, "c": 80, "v": 1}]
    tr3 = st.simuliere(k3, st.vorberechnen(k3), "breakout_tag", s)
    assert tr3[0]["aus"] == 80 and tr3[0]["r"] < -1


def test_zufall_hat_keinen_vorteil():
    """Auf reinem Zufall (ohne Trend) darf keine Strategie systematisch viel gewinnen -> Code schummelt nicht."""
    for name, s in CFG["strategien"].items():
        summe, n = 0.0, 0
        for seed in range(6):
            k = fake_kerzen(1500, seed=seed, drift=0.0)
            tr = st.simuliere(k, st.vorberechnen(k), name, s)
            summe += sum(t["r"] for t in tr)
            n += len(tr)
        assert n > 0, name
        assert summe / n < 0.35, (name, summe / n, n)


def test_trend_erkennt_konstanten_anstieg():
    """Gleichmaessig steigender Kurs -> Signal. Fallend oder wild hin und her -> kein Signal."""
    import math as m
    t0 = datetime(2020, 1, 1, tzinfo=timezone.utc)
    def reihe(f):
        out = []
        for i in range(300):
            c = f(i)
            out.append({"t": t0 + timedelta(days=i), "o": c * 0.998, "h": c * 1.01, "l": c * 0.99, "c": c, "v": 1})
        return out
    s = CFG["strategien"]["trend_tag"]
    for name, f, soll in (("steigt", lambda i: 100 * m.exp(0.002 * i) * (1 + 0.003 * m.sin(i)), True),
                          ("faellt", lambda i: 100 * m.exp(-0.002 * i), False),
                          ("zackig", lambda i: 100 + 25 * m.sin(i / 6), False)):
        k = reihe(f)
        sg = st.signal("trend_tag", st.vorberechnen(k), len(k) - 1, s)
        assert sg["signal"] == soll, (name, sg)


def test_nachzieh_stop_laesst_gewinne_laufen():
    """Kurs steigt stark und faellt dann: fester Ausstieg nimmt +2R, Nachzieh-Stop reitet den Trend weiter."""
    t0 = datetime(2020, 1, 1, tzinfo=timezone.utc)
    k = [{"t": t0 + timedelta(days=i), "o": 100, "h": 101, "l": 99, "c": 100, "v": 1} for i in range(260)]
    k.append({"t": t0 + timedelta(days=260), "o": 100, "h": 106, "l": 99.5, "c": 105, "v": 1})  # Ausbruch
    c = 105.0
    for d in range(30):  # 30 Tage gleichmaessig rauf (+1,5 %/Tag), kleine Kerzen
        o, c = c, c * 1.015
        k.append({"t": t0 + timedelta(days=261 + d), "o": o, "h": c * 1.003, "l": o * 0.997, "c": c, "v": 1})
    for d in range(10):  # dann Absturz
        o, c = c, c * 0.95
        k.append({"t": t0 + timedelta(days=291 + d), "o": o, "h": o, "l": c, "c": c, "v": 1})
    ind = st.vorberechnen(k)
    fest = st.simuliere(k, ind, "breakout_tag", CFG["strategien"]["breakout_tag"])
    lauf = st.simuliere(k, ind, "breakout_tag_lauf", CFG["strategien"]["breakout_tag_lauf"])
    assert fest and lauf, (fest, lauf)
    assert lauf[0]["grund"] == "Nachzieh-Stop" and lauf[0]["r"] > 3, lauf[0]
    assert lauf[0]["r"] > fest[0]["r"], (fest[0], lauf[0])
    assert lauf[0]["stop"] < lauf[0]["ein"]  # 1R bleibt der ERSTE Stop


def test_live_nachzieh_stop_wie_backtest():
    """Der Live-Bot (nachzieh_stop) muss den Stop genau gleich rechnen wie der Backtest (ausstieg_verlauf)."""
    k = fake_kerzen(400, seed=3, drift=0.004, vola=0.01)
    s = {"ausstieg": "nachziehen", "nachzieh_atr": 2.5}
    ind = st.vorberechnen(k)
    j0, e = 300, k[300]["o"]
    stop0 = e - 3 * ind["atr"][299]
    natuerlich = st.ausstieg_verlauf(ind, j0, e, stop0, float("inf"), 999, s)
    ende = natuerlich[2] if natuerlich else len(k) - 2
    ms = sorted({j0, j0 + 3, (j0 + ende) // 2, ende - 2})
    assert ende - j0 >= 8, ende  # Testdaten muessen eine Weile im Trade bleiben
    for m in [x for x in ms if j0 <= x < ende - 1]:
        k2 = [dict(x) for x in k[:m + 2]]
        k2[m + 1] = dict(k2[m + 1], l=0.01, o=k2[m + 1]["o"])  # Kerze m+1 crasht -> Ausstieg am aktuellen Stop
        ind2 = st.vorberechnen(k2)
        v = st.ausstieg_verlauf(ind2, j0, e, stop0, float("inf"), 999, s)
        assert v and v[2] == m + 1, (m, v)
        live = st.nachzieh_stop(st.vorberechnen(k[:m + 1]), k[j0]["t"], 4, e, stop0, s)
        assert abs(live - v[3]) < 1e-9, (m, live, v[3])
    # Kauf MITTEN in einer Kerze: deren Hoch zaehlt nicht (kann vor dem Kauf gewesen sein), nur ihr Schluss
    mitte = k[j0]["t"] + timedelta(hours=2)
    a = st.nachzieh_stop(st.vorberechnen(k[:j0 + 1]), mitte, 4, e, stop0, s)
    b = st.nachzieh_stop(st.vorberechnen(k[:j0 + 1]), k[j0]["t"], 4, e, stop0, s)
    assert a <= b


def test_noten_bevorzugen_gute_strategien():
    import noten as nt
    bt = {"gut": {"versteckt": {"n": 300, "schnitt_r": 0.10}}, "schlecht": {"versteckt": {"n": 300, "schnitt_r": -0.2}},
          "wenig": {"versteckt": {"n": 5, "schnitt_r": 0.9}}}
    # alte Lern-Trades ohne volles Signal + Schatten gegen den Filter zaehlen NICHT
    trades = [{"strategie": "gut", "symbol": "A", "r": "-1.2", "info": "Trend ja Ruecklauf ja RSI nein"},
              {"strategie": "START", "symbol": "BTC/USD", "r": "-0.4", "info": "Test"},
              {"strategie": "gut", "symbol": "A", "r": "2.0", "signal": "ja", "filter": "ja"},
              {"strategie": "gut", "symbol": "A", "r": "-1.0", "info": "Schluss 10 vs 55-Tage-Hoch 9", "trend": "AB"}]
    schatten = [{"strategie": "schlecht", "symbol": "B", "r": "-1", "status": "Stop", "filter": ""},
                {"strategie": "schlecht", "symbol": "B", "r": "1.5", "status": "Ziel", "filter": "ja"},
                {"strategie": "neu", "symbol": "C", "r": "", "status": "offen", "filter": "ja"}]
    n = nt.berechnen(trades, schatten, bt, ["gut", "schlecht", "wenig", "neu"])
    g, s, w, neu = (n["strategien"][x] for x in ("gut", "schlecht", "wenig", "neu"))
    assert g["live_n"] == 1 and abs(g["erwartung_r"] - (30 * 0.10 + 2.0) / 31) < 1e-3, g
    assert s["live_n"] == 1 and not s["ok"] and s["gewicht"] < 1, s
    assert w["backtest_r"] == 0 and w["ok"], w  # Backtest mit nur 5 Trades = kein Vorwissen
    assert neu["erwartung_r"] == 0 and neu["gewicht"] == 1 and neu["ok"], neu
    assert g["gewicht"] > neu["gewicht"] > s["gewicht"]
    assert 0.85 <= nt.gewicht(n, "gut", "A") / g["gewicht"] <= 1.15
    # Urteile
    assert nt.urteil(trades[0]).startswith("Fehler: kein volles Signal")
    assert nt.urteil({"strategie": "x", "r": "1.2", "grund": "Nachzieh-Stop", "signal": "ja", "filter": "ja"}).startswith("Können")
    assert nt.urteil({"strategie": "x", "r": "-1", "grund": "Stop", "mfe_r": "1.3", "signal": "ja",
                      "filter": "ja"}).startswith("Pech: war schon")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
    print("Alle Tests bestanden.")
