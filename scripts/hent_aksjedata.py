"""
Henter siste aksjekurs og utbyttedata for aksjer på Oslo Børs (Hovedindeksen/OSEBX)
og beregner direkteavkastning (dividend yield = årlig utbytte / aksjekurs).

Kjøres daglig via GitHub Actions etter børsslutt (kl 17 norsk tid).
Skriver resultatet til data/aksjer.json, som nettsiden leser direkte.

Datakilde: Yahoo Finance (via yfinance-biblioteket), ticker-suffiks .OL for Oslo Børs.
Dette er en uoffisiell, gratis kilde - ingen garanti for 100% nøyaktighet eller oppetid.
"""

import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
TICKERS_CSV = ROOT / "data" / "tickers.csv"
OUTPUT_JSON = ROOT / "data" / "aksjer.json"

# Hvor mange ganger vi prøver på nytt per ticker hvis Yahoo svarer dårlig/tomt
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2


def les_tickerliste(path: Path) -> list[dict]:
    """Leser tickers.csv (ticker,navn) og returnerer en liste med dicts."""
    rader = []
    with path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ticker = row["ticker"].strip()
            navn = row["navn"].strip()
            if ticker and not ticker.startswith("#"):
                rader.append({"ticker": ticker, "navn": navn})
    return rader


def hent_data_for_ticker(ticker: str) -> dict | None:
    """
    Henter siste pris og utbyttedata for én ticker via yfinance.
    Returnerer None hvis dataen ikke kan hentes (f.eks. avnotert, feil ticker).
    """
    yahoo_symbol = f"{ticker}.OL"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            aksje = yf.Ticker(yahoo_symbol)
            info = aksje.info

            pris = info.get("currentPrice") or info.get("regularMarketPrice")
            if pris is None:
                # Fallback: prøv siste sluttkurs fra historikk
                hist = aksje.history(period="5d")
                if not hist.empty:
                    pris = float(hist["Close"].iloc[-1])

            if pris is None:
                raise ValueError("Fant ingen pris")

            # dividendYield fra Yahoo er allerede i prosent i nyere yfinance-versjoner,
            # men vi beregner selv fra rate/pris for å være sikre på riktig enhet.
            utbytte_per_aksje = info.get("dividendRate")  # årlig utbytte i NOK/aksje
            ex_dividend_ts = info.get("exDividendDate")
            ex_dividend_dato = None
            if ex_dividend_ts:
                try:
                    ex_dividend_dato = datetime.fromtimestamp(
                        ex_dividend_ts, tz=timezone.utc
                    ).strftime("%Y-%m-%d")
                except (ValueError, OSError, TypeError):
                    ex_dividend_dato = None

            direkteavkastning = None
            if utbytte_per_aksje and pris:
                direkteavkastning = round((utbytte_per_aksje / pris) * 100, 2)

            valuta = info.get("currency", "NOK")
            navn_yahoo = info.get("longName") or info.get("shortName")

            return {
                "ticker": ticker,
                "navn_yahoo": navn_yahoo,
                "pris": round(float(pris), 2),
                "valuta": valuta,
                "utbytte_per_aksje": (
                    round(float(utbytte_per_aksje), 2) if utbytte_per_aksje else None
                ),
                "direkteavkastning_pct": direkteavkastning,
                "siste_ex_dato": ex_dividend_dato,
            }

        except Exception as e:
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY_SECONDS)
                continue
            print(f"  FEIL for {ticker}: {e}", file=sys.stderr)
            return None

    return None


def hovedjobb() -> None:
    tickerliste = les_tickerliste(TICKERS_CSV)
    print(f"Henter data for {len(tickerliste)} aksjer...")

    resultater = []
    feilede_tickere = []

    for i, rad in enumerate(tickerliste, start=1):
        ticker = rad["ticker"]
        print(f"[{i}/{len(tickerliste)}] {ticker} ({rad['navn']})...")

        data = hent_data_for_ticker(ticker)
        if data is None:
            feilede_tickere.append(ticker)
            continue

        data["navn"] = rad["navn"]  # bruk navnet fra vår egen liste som primær
        resultater.append(data)

        # Vær grei mot Yahoo - liten pause mellom hver forespørsel
        time.sleep(0.3)

    # Sorter etter direkteavkastning, høyest først.
    # Aksjer uten utbytte (None) plasseres til slutt.
    resultater_med_utbytte = [
        r for r in resultater if r["direkteavkastning_pct"] is not None
    ]
    resultater_uten_utbytte = [
        r for r in resultater if r["direkteavkastning_pct"] is None
    ]
    resultater_med_utbytte.sort(key=lambda r: r["direkteavkastning_pct"], reverse=True)

    output = {
        "oppdatert": datetime.now(timezone.utc).isoformat(),
        "antall_aksjer_totalt": len(resultater),
        "antall_feilet": len(feilede_tickere),
        "feilede_tickere": feilede_tickere,
        "topp_utbytte": resultater_med_utbytte[:10],
        "alle_aksjer": resultater_med_utbytte + resultater_uten_utbytte,
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_JSON.open("w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nFerdig. {len(resultater)} av {len(tickerliste)} aksjer hentet.")
    if feilede_tickere:
        print(f"Feilet for: {', '.join(feilede_tickere)}")
    print(f"Skrevet til {OUTPUT_JSON}")


if __name__ == "__main__":
    hovedjobb()
