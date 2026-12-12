# Cospaia – aksjedata

Dette repoet henter automatisk aksjekurs og utbytte for et utvalg aksjer på
Oslo Børs (Hovedindeksen/OSEBX), og regner ut direkteavkastning
(utbytte delt på aksjekurs). Resultatet lagres i `data/aksjer.json`, som
nettsiden cospaia.no leser direkte.

## Sidene på nettstedet

Alle disse filene lastes opp til Domeneshop i samme mappe:

- **`index.html`** – forsiden. Flagget er delt diagonalt: den svarte halvdelen
  går til *Cospaia Business*, den hvite til *Cospaia Entertainment*.
- **`business.html`** – verktøy (lenke til 4D og IFC-leseren på
  4d.cospaia.no) og aksjelisten. `DATA_URL` med GitHub-brukernavnet ditt
  ligger i denne filen.
- **`entertainment.html`** – meny med spill og reiser.
- **`style.css`** – felles utseende og flaggbakgrunn for alle sidene.
- **`meny.js`** – felles kode som bygger menyene.
- **`spill/snoballkrig.html`** – Snøballkrig. Denne filen ligger ikke i
  pakken; mappen `spill` må ligge ved siden av `index.html` når du laster
  opp.

### Slik legger du til et spill eller en reise

Åpne `entertainment.html` og finn listen `INNHOLD` i scriptet nederst.
Hopla mangler adresse (se kommentaren der). Legg til en linje i `spill`
eller `reiser`:

```
{ tittel: "Roma 2026", beskrivelse: "Reiseplan og tips", url: "reiser/roma.html" },
```

Står `url` tom (`""`) vises oppføringen grået ut med «Lenke kommer».
Husk komma mellom oppføringene.

## Hvordan aksjedataene fungerer

1. **`data/tickers.csv`** – en enkel liste over hvilke aksjer som skal hentes.
   Dette er filen du redigerer selv, uten å måtte kode noe.
2. **`scripts/hent_aksjedata.py`** – et Python-skript som henter kurs og
   utbytte for hver ticker fra Yahoo Finance (gratis, men uoffisiell kilde).
3. **`.github/workflows/oppdater-aksjer.yml`** – en GitHub Actions-jobb som
   automatisk kjører skriptet hver børsdag rundt kl 17 norsk tid, og lagrer
   resultatet tilbake i repoet.
4. **`data/aksjer.json`** – filen med ferdig data. Nettsiden din henter denne
   filen direkte fra GitHub (rå-URL), så du trenger ikke laste opp noe manuelt.

## Slik legger du til eller fjerner en aksje

Åpne `data/tickers.csv` i GitHub (klikk på filen → blyant-ikonet for å
redigere) og legg til eller fjern en linje. Formatet er:

```
ticker,navn
EQNR,Equinor ASA
```

`ticker` er Oslo Børs-symbolet uten `.OL` (det legger skriptet til selv).
Lagre ("Commit changes"), og endringen tas med neste gang jobben kjører
(automatisk neste børsdag, eller manuelt - se under).

## Slik kjører du oppdateringen manuelt

Hvis du ikke vil vente til kl 17:

1. Gå til **Actions**-fanen i GitHub-repoet
2. Velg workflow'en **"Oppdater aksjedata"** i listen til venstre
3. Klikk **"Run workflow"** (oppe til høyre) → **"Run workflow"**

Etter ca. 1-2 minutter er `data/aksjer.json` oppdatert.

## Viktige forbehold

- **Datakilden er uoffisiell og gratis.** Yahoo Finance har ingen formell
  avtale med Oslo Børs om denne typen bruk, og kan endre seg eller bli
  utilgjengelig uten varsel. Dette er en hobby-/personlig analyseløsning,
  ikke noe du bør basere faktiske investeringsbeslutninger på uten å
  dobbeltsjekke tallene et annet sted.
- **Aksjelisten er ikke en offisiell, garantert oppdatert OSEBX-liste.**
  Den er satt sammen manuelt basert på markedsverdi per sommeren 2026.
  Oslo Børs sin Hovedindeks revideres to ganger i året (juni og desember),
  så listen bør sjekkes og oppdateres med jevne mellomrom - se
  data/tickers.csv ovenfor for hvordan.
- **Utbyttedata kan være mangelfull eller forsinket** for mindre aksjer,
  spesielt rundt årsskiftet før utbytteforslag er offentliggjort.
