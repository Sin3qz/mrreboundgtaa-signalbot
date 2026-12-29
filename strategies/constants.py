# ============================================================================
#  MR-Rebound-GTAA (vormals reverseGTAA / MR-Dip) — freigegeben 29.09.2026
#  Single Source of Truth fuer alle Parameter und Anzeigen.
#
#  Duo: 50 % Korb A = Nasdaq 100 + Emerging Markets + TLT
#       50 % Korb B = Nasdaq 100 + India + TLT
#  Invest: Nasdaq 3x, EM 3x, India 3x, Anleihe 3x IEF (US-Treasury 7-10y, WisdomTree) mit voller Signalquote.
#     Ab 02.11.2026 statt 5x TLT (Leverage Shares): hohe Produktkosten, und im Backtest 2004-2026 (synthetisch,
#     gleiche Signale) bei gleicher CAGR (17,8 %) kleineres MaxDD (-38,6 % statt -44,3 %), Sharpe 0,84 statt 0,71;
#     1x TLT lag fast gleichauf (17,5 % / -39,0 % / 0,83). Siehe studien/STUDIE.md im Dashboard-Repo.
#  Signale auf 1x-Kursen: QQQ, EEM, INDA, TLT ab 12/2026 (alle USD, mit Ausschuettungen); bis 11/2026 ^NDX und ^BSESN
#  (Sensex, INR) statt QQQ/INDA (siehe SIGNAL_SWITCH). Anleihe-Signal bleibt TLT.
#
#  Zeitplan: Signal = Schlusskurse des LETZTEN Handelstags des Monats,
#            Handel  = 1. Handelstag des Folgemonats (NYSE-Kalender).
#
#  Regel je Korb und Variante (S, L, R, G), gemittelt ueber 11.628 Varianten (ab Monatsentscheidung 30.11.2026):
#     Kurz-SMA S = 75..125, Lang-SMA L = 200..275 (1er), Rebound R = 42/50/56 Tage,
#     Gate G = Kurs > SMA200.
#  Bis zur Entscheidung vom 30.10.2026 (OLD_PARAMS): L = 175..250, Gate SMA100/200/250 (34.884 Varianten).
#  Festlegung 29.11.2026 (unabhaengige Neuberechnung 2000-2026, Dashboard-Repo studien/STUDIE.md, Abschnitt
#  "Festlegung 29.11.2026"): volles Raster S-Band x L-Band x Rebound x Gate x Gewichtung (216 Kombinationen, je
#  5 Entscheidungstage); eine Regel fuer alle Strategien: Plateau = innerhalb 0,01 Sharpe vom besten, gewaehlt wird die
#  Mitte. S 75-125 und R 42/50/56 klar am besten (unveraendert); Plateau L 200-275/Gate 200, L 200-275/Gate 100/200/250,
#  L 175-250/Gate 200 -> Mitte L 200-275 mit Gate 200: Sharpe 0,710 statt 0,699, MaxDD -35 % statt -40 %, schwaechste
#  Phase 0,29 statt 0,26 (nicht signifikant). Gewichtung 1/3-2/3 bleibt (1/2-1/2 gleiche Sharpe, nur weniger
#  Exposure: CAGR -1,6 Pp., wie beim levGTAA-Tilt eine Rendite-/Risiko-Vorgabe, keine Robustheitsfrage).
#  Kuenftige Aenderungen muessen statistisch besser sein.
#     Flop 2 nach SMA_S/SMA_L - 1 (die zwei schwaechsten), bestaetigt wenn
#     Rebound > 0 UND Gate; beide -> 1/3 (schwaechstes) + 2/3 (2.-schwaechstes);
#     nur eines -> max(Slot, 50 %); sonst Cash.  Kein Vol-Target.
#
#  Backtest 1995+ mit den damaligen 34.884 Varianten (L 175-250, Gate 100/200/250, 1er-Schritte), damals TLT-Quote voll in 5x-TLT:
#     21 Tranchen:          CAGR 19,4 %, MaxDD -47,6 %, Sortino 0,85, z31 2,68, z4 2,01, P(DD<-50 %) 6,1 %, P(DD<-75 %) 0 %
#     nur letzter Handelstag: CAGR 21,1 %, MaxDD -45,3 %, Sortino 0,88, z31 2,82, z4 2,09, P(DD<-50 %) 11,1 %, P(DD<-75 %) 0,1 %
#  KEINE ANLAGEBERATUNG.
# ============================================================================
STRAT_NAME = "MR-Rebound-GTAA"
STRAT_LONG = "MR-Rebound-GTAA (Mean-Reversion, monatlich)"
STRAT_ASCII = "MR-Rebound-GTAA"
STRAT_KEY = "mrreboundgtaa"

# Reihenfolge = Spaltenreihenfolge im Backtest (U = [Q, EM, IN, T])
ASSETS = {
    "NASDAQ100": dict(signal="QQQ", signal_old="^NDX", leverage=3, display="Nasdaq 100", short="Nasdaq",
                      product="WisdomTree NASDAQ 100 3x Daily Leveraged", isin="IE00BLRPRL42"),
    "EM":        dict(signal="EEM", leverage=3, display="Emerging Markets", short="EM",
                      product="WisdomTree Emerging Markets 3x Daily Leveraged", isin="IE00BYTYHN28"),
    "INDIA":     dict(signal="INDA", signal_old="^BSESN", old_us_market=False, leverage=3, display="India", short="India",
                      product="Leverage Shares 3x Long India (INDA)", isin="XS2595675302"),
    "TLT_LONG":  dict(signal="TLT", leverage=3, display="US-Treasury 7-10y", short="UST",          # Signal TLT, Produkt 3x IEF
                      product="WisdomTree US Treasuries 10Y 3x Daily Leveraged", isin="IE00BKT09032"),
}
BASKETS = [["NASDAQ100", "EM", "TLT_LONG"], ["NASDAQ100", "INDIA", "TLT_LONG"]]
BASKET_LABELS = ["A: Nasdaq · EM · TLT", "B: Nasdaq · India · TLT"]

SMA_SHORT = list(range(75, 126))        # 51 Laengen
SMA_LONG = list(range(200, 276))        # 76 Laengen (ab Monatsentscheidung 30.11.2026; vorher 175..250)
REBOUND_DAYS = [42, 50, 56]
GATE_SMA = [200]                        # ab Monatsentscheidung 30.11.2026 (vorher 100/200/250)
PARAM_SWITCH = "2026-10-31"             # ab diesem Tag die Werte oben (erste Entscheidung 30.11.2026), davor OLD_PARAMS
# Signale mit Ausschuettungen und in der Waehrung des Produkts: ab SIGNAL_SWITCH Nasdaq = QQQ (dividendenbereinigt,
# vorher ^NDX Kursindex) und India = INDA (iShares MSCI India, USD, dividendenbereinigt = Basiswert des gehaltenen
# Leverage Shares 3x Long India; vorher ^BSESN Sensex-Kursindex in Rupien, indischer Handelskalender).
# Erste Entscheidung mit den neuen Reihen: Monatsschluss 31.12.2026; alle frueheren Entscheidungen bleiben unveraendert.
# Rueckfallebene (common.pick_signal): neue Reihe fehlt/veraltet/abgeschnitten/unplausibel -> heute die bisherige
# Reihe (Ersatz, im Status und in der Meldung gekennzeichnet). Backtest/Begruendung: STUDIE.md im Dashboard-Repo.
SIGNAL_SWITCH = "2026-12-01"
OLD_PARAMS = (list(range(175, 251)), [100, 200, 250])   # (SMA_LONG, GATE_SMA) bis zur Entscheidung vom 30.10.2026
TILT = (1 / 3, 2 / 3)                   # schwaechstes, 2.-schwaechstes; Slotfloor 50 %


GRID_START = "1999-01-04"
HISTORY_START = "2004-01-01"
TRY_COUNT = 3
NTFY_LATE_DAYS = 7
INFO_FOOTER = "Hebel-ETPs: Pfad-/Emittentenrisiko. KEINE ANLAGEBERATUNG."

# Datenpruefung: Mindestanzahl Kurse je Signalreihe (Strategie braucht SMA/Momentum-Fenster + Reserve). Beginnt eine Reihe
# spaeter als beim letzten Lauf (abgeschnittene Yahoo-Antwort), wird ebenfalls nicht entschieden (Retry).
MIN_ROWS = 600
