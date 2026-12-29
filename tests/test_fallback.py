"""Rueckfallebenen der Signalreihen QQQ <-> ^NDX und INDA <-> ^BSESN, auf echten Yahoo-Kursen mit gezielt
beschaedigten Kopien. Aufruf aus dem Repo-Ordner: python3 tests/test_fallback.py  (Exit 1 bei Fehler)

  A  normal: QQQ und INDA genutzt, kein Ersatz, Entscheidungen vor SIGNAL_SWITCH identisch mit ^NDX/^BSESN
  B-F  Nasdaq: QQQ fehlt / ohne juengsten Kurs / juengster Kurs falsch / Bereinigung kaputt / abgeschnitten -> ^NDX
  G-J  India: INDA fehlt / ohne juengsten Kurs / Kurssprung +40 % / abgeschnitten -> ^BSESN
  K  Altreihen fehlen (^NDX, ^BSESN) -> heute QQQ/INDA, Historie vor dem Stichtag mit den neuen Reihen (gemeldet)
  L  QQQ und ^NDX veraltet -> keine Entscheidung (needsRetry), wie bisher
  M  INDA und ^BSESN nicht ladbar -> load_data bricht ab
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.getcwd())
from strategies import runner as R          # noqa: E402
from strategies.constants import SIGNAL_SWITCH, HISTORY_START  # noqa: E402

BAD = []


def check(label, ok, detail=""):
    print(("OK     " if ok else "FEHLER ") + label + (f"  ({detail})" if detail else ""))
    if not ok:
        BAD.append(label)


def run(raw):
    grid, P, stale, warns, fr = R.prepare(raw)
    idx = P.index
    rows = np.where(R.U.month_end_flags(idx) & (idx >= pd.Timestamp(HISTORY_START)))[0]
    W, info = R.compute(P, rows)
    return dict(stale=stale, warns=warns, src={k: dict(v) for k, v in R.SIG_SOURCE.items()}, rows=rows, W=W, idx=idx)


def main():
    raw0 = R.load_data()
    base = run(dict(raw0))
    s = base["src"]
    check("A: QQQ und INDA genutzt, kein Ersatz", s["NASDAQ100"]["ticker"] == "QQQ" and s["INDIA"]["ticker"] == "INDA"
          and not s["NASDAQ100"]["fallback"] and not s["INDIA"]["fallback"], str(s))
    rawo = dict(raw0); rawo["QQQ"] = raw0["^NDX"]; rawo["INDA"] = None
    ref = run(rawo)
    old = base["idx"][base["rows"]] < pd.Timestamp(SIGNAL_SWITCH)
    n_old = int(old.sum()); ro = ref["idx"][ref["rows"]] < pd.Timestamp(SIGNAL_SWITCH)
    same = n_old == int(ro.sum()) and np.allclose(base["W"][old], ref["W"][ro], atol=1e-12)
    check(f"A: {n_old} Entscheidungen vor {SIGNAL_SWITCH} unveraendert (^NDX/^BSESN)", same)

    def fb(label, raw, asset, expect, fallback=True):
        r = run(raw)
        x = r["src"][asset]
        ok = x["ticker"] == expect and x["fallback"] == fallback and not r["stale"]
        check(label, ok, f"{x['ticker']}, Ersatz={x['fallback']}, needsRetry={r['stale']}; " + "; ".join(r["warns"][:2])[:220])
        return r

    q = raw0["QQQ"]
    raw = dict(raw0); raw["QQQ"] = None; fb("B: QQQ nicht geladen -> ^NDX", raw, "NASDAQ100", "^NDX")
    raw = dict(raw0); raw["QQQ"] = q.iloc[:-1]; fb("C: QQQ ohne juengsten Kurs -> ^NDX", raw, "NASDAQ100", "^NDX")
    x = q.copy(); x.iloc[-1] *= 1.06; raw = dict(raw0); raw["QQQ"] = x; fb("D: QQQ juengster Kurs +6 % falsch -> ^NDX", raw, "NASDAQ100", "^NDX")
    x = q.copy(); x.iloc[: len(x) - 120] *= 0.92; raw = dict(raw0); raw["QQQ"] = x
    fb("E: QQQ-Bereinigung kaputt -> ^NDX", raw, "NASDAQ100", "^NDX")
    raw = dict(raw0); raw["QQQ"] = q.iloc[-300:]; fb("F: QQQ abgeschnitten -> ^NDX", raw, "NASDAQ100", "^NDX")
    i = raw0["INDA"]
    raw = dict(raw0); raw["INDA"] = None; r = fb("G: INDA nicht geladen -> ^BSESN", raw, "INDIA", "^BSESN")
    check("G: Ersatz steht in den Warnungen", any(w.startswith("ERSATZ: India") for w in r["warns"]))
    raw = dict(raw0); raw["INDA"] = i.iloc[:-1]; fb("H: INDA ohne juengsten Kurs -> ^BSESN", raw, "INDIA", "^BSESN")
    x = i.copy(); x.iloc[-1] *= 1.4; raw = dict(raw0); raw["INDA"] = x; fb("I: INDA Kurssprung +40 % -> ^BSESN", raw, "INDIA", "^BSESN")
    raw = dict(raw0); raw["INDA"] = i.iloc[-300:]; fb("J: INDA abgeschnitten -> ^BSESN", raw, "INDIA", "^BSESN")
    raw = dict(raw0); raw["^NDX"] = None; raw["^BSESN"] = None
    r = run(raw)
    ok = r["src"]["NASDAQ100"]["ticker"] == "QQQ" and r["src"]["INDIA"]["ticker"] == "INDA" and not r["stale"]
    check("K: Altreihen fehlen -> QQQ/INDA, kein Abbruch", ok, "; ".join(r["warns"][:2])[:200])
    check("K: Hinweis auf Historie mit neuen Reihen", sum("nicht geladen" in w for w in r["warns"]) == 2)
    raw = dict(raw0); raw["QQQ"] = q.iloc[:-1]; raw["^NDX"] = raw0["^NDX"].iloc[:-1]
    r = run(raw)
    check("L: QQQ und ^NDX veraltet -> needsRetry", bool(r["stale"]), "; ".join(r["warns"][:2])[:200])

    def failing(t, n):
        if t in ("INDA", "^BSESN"):
            raise RuntimeError("Test: nicht ladbar")
        return raw0[t]
    try:
        R.load_data(fetch=failing)
        check("M: INDA und ^BSESN nicht ladbar -> Abbruch", False, "kein Fehler ausgeloest")
    except RuntimeError as e:
        check("M: INDA und ^BSESN nicht ladbar -> Abbruch", "Weder" in str(e), str(e))
    print("\nRueckfallebenen:", "alles in Ordnung" if not BAD else f"{len(BAD)} Fehler")
    sys.exit(1 if BAD else 0)


if __name__ == "__main__":
    main()
