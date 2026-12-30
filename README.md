# MR-Rebound-GTAA (vormals reverseGTAA / MR-Dip) — Signalbot

Discord- und ntfy-Signalbot (GitHub Actions) für die freigegebene **MR-Rebound-GTAA**-Strategie
(Stand 29.09.2026). **KEINE ANLAGEBERATUNG.**

## Strategie
Duo aus zwei Körben zu je 50 %:  **A = Nasdaq 100 + Emerging Markets + TLT**,  **B = Nasdaq 100 + India + TLT**.

| Baustein | Signal (1x-Kurs, Yahoo) | Währung Signal | Invest (Produkt, ISIN) |
|---|---|---|---|
| Nasdaq 100 | `QQQ` (mit Dividenden; bis 11/2026 `^NDX`) | USD | 3x — WisdomTree NASDAQ 100 3x Daily Leveraged, IE00BLRPRL42 |
| Emerging Markets | `EEM` | USD | 3x — WisdomTree Emerging Markets 3x Daily Leveraged (3EML), IE00BYTYHN28 (Basis: MSCI-EM-Futures, USD) |
| India | `INDA` (iShares MSCI India, mit Dividenden; bis 11/2026 `^BSESN` Sensex in INR) | USD (wie das Produkt) | 3x — Leverage Shares 3x Long India (INDA), XS2595675302 |
| US-Treasury (Signal 20y+) | `TLT` | USD | **3x IEF** — WisdomTree US Treasuries 10Y 3x Daily Leveraged, IE00BKT09032 (volle Quote, ab 02.11.2026; vorher 5x TLT) |

Signalreihen ab 01.12.2026: `QQQ`, `EEM`, `INDA`, `TLT` (alle USD, mit Ausschüttungen); bis 30.11.2026 `^NDX`, `EEM`,
`^BSESN`, `TLT` wie im ursprünglichen Backtest. Kein Signal in EUR-unhedged.

- **Zeitplan:** Signal = Schlusskurse des **letzten Handelstags** des Monats, Handel am **1. Handelstag** des Folgemonats.
- **Je Korb und Variante** — Kurz-SMA S = 75…125, Lang-SMA L = 200…275 (1er-Schritte), Rebound R = 42/50/56 Handelstage,
  Gate G = Kurs > SMA200 → **11.628 Varianten**, gemittelt (ab der Monatsentscheidung zum 30.11.2026, Stichtag `PARAM_SWITCH` = 31.10.2026;
  die Entscheidung vom 30.10.2026 und alle früheren mit L = 175…250 und Gate SMA100/200/250, 34.884 Varianten).
  Festlegung 29.11.2026 (unabhängige Neuberechnung, eine Regel für alle Strategien: Plateau innerhalb 0,01 Sharpe vom besten, Mitte des Plateaus;
  `studien/STUDIE.md` im Dashboard-Repo): S 75–125 und R 42/50/56 klar am besten, L 200–275 mit Gate 200 Mitte des Plateaus
  (Sharpe 0,710 statt 0,699, MaxDD −35 % statt −40 %, nicht signifikant). Künftige Änderungen müssen statistisch besser sein.
  - Rangwert = SMA_S / SMA_L − 1; **Flop 2** = die zwei schwächsten.
  - bestätigt, wenn Rendite über R Tage > 0 **und** Kurs > SMA_G.
  - beide bestätigt → schwächstes 1/3, zweitschwächstes 2/3; nur eines → max(Slot; 50 %); keines → Cash.
- Gesamt = ½ Korb A + ½ Korb B. **Kein Vol-Target.**
- **Anleihe:** Signal TLT, volle Signalquote im **3x IEF** (ab 02.11.2026 statt 5x TLT: hohe Produktkosten; Backtest 2004–2026 gleiche CAGR 17,8 %, MaxDD −38,6 % statt −44,3 %, Sharpe 0,84 statt 0,71).

Backtest 1995+ (damalige Umsetzung mit TLT 5x): 21 Tranchen CAGR 19,4 %, MaxDD −47,6 %, Sortino 0,85, z31 2,68, z4 2,01,
P(DD<−50 %) 6,1 %, P(DD<−75 %) 0 %; nur letzter Handelstag CAGR 21,1 %, MaxDD −45,3 %, Sortino 0,88, z31 2,82, z4 2,09,
P(DD<−50 %) 11,1 %, P(DD<−75 %) 0,1 %.

**Geprüft:** Der Bot-Kern reproduziert die Backtest-Funktion exakt (393 Monatsentscheidungen, alle 34.884 Varianten,
Abweichung 0).

## Benachrichtigungen
- **Discord:** jeden Tag.
- **ntfy:** **genau einmal pro Monat, am 1. Handelstag** morgens mit den Schlusskursen des Monatsletzten — auch ohne
  Änderung. (Die frühere zweite Meldung am Monatsletzten entfällt.) Bei veralteten Daten: 2 Retries, sonst Nachholung am
  nächsten **NYSE-Handelstag** („verspätet“, max. 7 Tage) — nie am Wochenende/Feiertag. Der Zustand
  `notify_state_mrreboundgtaa.json` wird erst **nach erfolgreichem Push** gespeichert.
- **Datenprüfung vor jeder Berechnung:** Datum des letzten Kurses je Signal, fehlende Handelstage, Tagessprünge > 30 %.
  Fehlt bei einem US-Signal der jüngste Tag, endet das Rechengitter am letzten gemeinsamen Tag (keine Entscheidung auf
  fortgeschriebenen Kursen).

## Dateien
```
main.py / send_ntfy.py
strategies/constants.py      ALLE Parameter
strategies/dip_core.py       Strategie-Kern (reine Funktionen)
strategies/runner.py         Download, Prüfung, Nachricht, status_mrreboundgtaa.json, History
strategies/common.py         Kalender, Download, Datenprüfung (gleich in allen Bots)
.github/workflows/notify.yaml
```

## Umbenennung des Repos (empfohlen)
Settings → General → Repository name: `mrreboundgtaa-signalbot`. Das Dashboard findet die Statusdatei unter dem neuen und
dem alten Namen (`reversegtaa-signalbot`).

Secrets: `DISCORD_WEBHOOK_URL`, `NTFY_TOPIC` (optional `NTFY_SERVER`), `PAT_PUSH`. Workflow permissions: Read and write.

## Ausfallsicherheit und Datenprüfung (Stand 29.09.2026)
- **Vor jeder Berechnung** je Kursreihe: Datum des letzten Kurses (US: zuletzt erwartete NYSE-Sitzung; Sensex/Xetra/FX:
  max. 4 Kalendertage alt), fehlende Handelstage, Sprünge > 30 %, Mindestlänge der Historie und Vergleich des
  Historienbeginns mit dem letzten Lauf (abgeschnittene Yahoo-Antwort), bei Indizes Schluss = Vortag (Platzhalter).
- **Signale mit Ausschüttungen und Rückfallebene (ab 01.12.2026, erste Entscheidung 31.12.2026):** Nasdaq `QQQ` statt
  `^NDX` und India `INDA` (iShares MSCI India, USD, Basis des gehaltenen 3x-Produkts) statt `^BSESN` (Sensex-Kursindex, INR).
  Entscheidungen bis 30.11.2026 bleiben unverändert. Je Lauf werden `QQQ` und `INDA` geprüft (frisch, vollständig, kein
  Sprung > 30 %, Historienbeginn), `QQQ` zusätzlich gegen `^NDX` plausibilisiert (Tagesrendite höchstens 3 Pp., 12-Monats-
  Rendite höchstens 5 Pp. Abweichung). Fällt eine neue Reihe durch oder fehlt, rechnet der Bot **heute mit der bisherigen
  Reihe** (`^NDX` bzw. `^BSESN`) und meldet „ERSATZ“ in Status (`signalSources`), Discord und ntfy. Sind beide nicht frisch,
  gilt wie bisher `needsRetry`. Fehlt eine Altreihe, läuft der Bot mit der neuen weiter (Historie vor dem Stichtag dann mit
  Zusätzlich wird die **Dividendenbereinigung selbst** geprüft (zweiter Abruf mit unbereinigtem Kurs, `adjclose` und
  Ausschüttungen, letzte 400 Kurstage): an jedem Ex-Tag muss der Bereinigungsfaktor um die Ausschüttung steigen, an allen
  anderen Tagen gleich bleiben, und die Signalreihe muss mit `adjclose` übereinstimmen. Hat Yahoo eine Ausschüttung noch
  nicht eingerechnet, gilt das als Fehler → Ersatzreihe (der Index-Abgleich allein bemerkt kleine Ausschüttungen nicht).
  Ist der Prüfabruf nicht möglich, bleibt die neue Reihe (Hinweis „nicht prüfbar“).
  **Bei Ersatz rechnet der Bot weiter nach:** Status `refreshLater` → der Dashboard-Zeitgeber und die geplanten Läufe
  starten ihn stündlich neu, bis die echte Reihe wieder durchkommt. Ging eine Monatsmeldung mit Ersatzreihe raus und
  ergibt die echte Reihe danach ein anderes Ziel (≥ 0,5 Pp.), kommt genau eine **KORREKTUR**-Meldung (ntfy, Discord);
  bei gleichem Ziel keine.
  der neuen Reihe, gemeldet). Test: `tests/test_fallback.py` (18 Fälle auf echten Kursen, läuft im Selbsttest-Workflow mit).
- **Keine Entscheidung und keine ntfy**, wenn eine Prüfung fehlschlägt (veraltet, abgeschnitten, unplausibler Sprung am
  jüngsten Tag, Kalender nicht ladbar): `needsRetry` → 2 Wiederholungen im Abstand von 30 Min, zusätzlich
  **Sicherheitslauf 11:47 UTC** (läuft nur, wenn der Morgenlauf nicht erfolgreich war). Fehlt bei einem US-Signal der
  jüngste Tag, rechnet der Bot nur bis zum letzten gemeinsamen Tag (keine fortgeschriebenen Kurse als Entscheidungsbasis).
- **Download fehlgeschlagen**: kein Handel, keine ntfy; letzter gültiger Stand bleibt im Dashboard (Handelsanweisung wird
  entfernt), Discord meldet den Fehler. Der nächste erfolgreiche Lauf rechnet alles aus der vollen Historie neu (auch den
  Cooldown) und holt eine fällige ntfy-Meldung am nächsten Handelstag nach („verspätet“).
- **Workflow-Fehler** (Installation/Start): Discord bekommt eine Fehlermeldung; Discord- und Commit-Schritt laufen immer
  (`if: always()`), Push mit 3 Versuchen — der ntfy-Zustand geht nicht verloren (keine Doppelmeldung).
- **Erststart/verlorener Zustand**: Ist ein Wechsel noch nicht gehandelt, wird er trotzdem gemeldet.
- Ist dauerhaft kein `NTFY_TOPIC` gesetzt, gilt die Meldung als erledigt (nur Discord), statt täglich „verspätet“ zu wiederholen.

## Yahoo-Bibliotheken (Stand 30.12.2026)
Kurse kommen über `strategies/yahoo_compat.py` (gleiche Datei wie im Dashboard): zuerst **yfinance**, bei Ausfall oder
unplausibler Antwort **yahooquery** (2.x und 3.x werden erkannt). Ein Rückfall steht in den `dataWarnings` der Statusdatei.
Die Workflows installieren genau die Versionen aus `Strategies-dashboard/dashboard-data/yahoo_pins.txt` (vom Wächter im
Dashboard getestet, neue Versionen frühestens nach 7 Tagen und nur bei gleichen Kursen); ist die Datei nicht abrufbar,
gelten feste Rückfallwerte. Bekannter Fehler: yahooquery 2.x verschiebt ^BSESN seit 24.10.2022 um einen Handelstag –
mit yfinance richtig (siehe README des Dashboards).

## Selbsttest (vor dem Merge)
Workflow `selftest.yaml` (bei jedem Pull Request, auch manuell startbar; ohne Secrets – kein ntfy, kein Discord, kein Push):
`tests/selftest.py` prüft, dass alle Python-Dateien übersetzbar und die Workflows gültiges YAML sind, rechnet `main.py`
in einer Kopie wie der tägliche Lauf und prüft den Status (neu geschrieben, kein Fehler, Pflichtfelder, Datenstand,
Gewichte je Baustein 0–100 %, Summe höchstens 100 %). Danach rechnet er den Stand von `main` auf **denselben**
Yahoo-Kursen (jede Antwort wird zwischengespeichert) und vergleicht Allokation, Termine, Signalwerte und Vola-Faktor.
Jede Abweichung macht den Test rot und steht in der Zusammenfassung des Laufs – bei einer beabsichtigten
Strategieänderung ist Rot also erwartet und zeigt genau, was sich ändert. Lokal: `python3 tests/selftest.py . <Ordner mit main>`.
