# iRacing Tracker

Een command line applicatie om je laptijden uit **iRacing** (GT3-klasse) bij te
houden in een SQLite-database. Per track zie je je snelste lap
en met welke auto je die reed. Rapporten kan je exporteren naar CSV of Excel.

## Doel

Als sim racer rijd je dezelfde tracks met verschillende GT3-auto's. 
Soms weet je niet meer welke tijd je met welke auto haalde, en het is soms 
lastig om deze informatie terug te vinden. Deze tool bewaart al je laptijden op 
één plek, en toont per track je persoonlijk record, zodat je kan zien welke auto
op welke track het snelst is.

## Functionaliteiten

- Tracks toevoegen (naam, configuratie, land)
- Auto's toevoegen (naam, klasse; standaard GT3)
- Laptijden registreren (tijd, datum, omstandigheden dry/wet, notitie)
  - melding als een nieuwe lap een trackrecord is
- Snelste lap per track bekijken, met de auto waarmee hij gereden werd
- Alle laps van één track bekijken, snelste eerst
- Laptijden wijzigen en verwijderen
- Rapporten exporteren naar **CSV** of **Excel**
  - snelste lap per track
  - alle laps (in Excel met een extra blad met statistieken per track:
    aantal laps, snelste, gemiddelde en traagste tijd)
- Invoer wordt gecontroleerd (laptijdformaat, datum, bestaande track/auto, ...)

## Installatie

Vereist: **Python 3.12 of hoger** en **Git**.

```bash
# 1. Repository clonen
git clone https://github.com/daan-devos/iracing-tracker.git
cd iracing-tracker

# 2. Virtuele omgeving maken en activeren
python -m venv .venv
.venv\Scripts\activate          # Windows (cmd)
.venv\Scripts\Activate.ps1      # Windows (PowerShell)
source .venv/bin/activate       # macOS / Linux

# 3. Packages installeren
pip install -r requirements.txt
```

## Instellingenbestand

De instellingen staan in een bestand **`.env`** in de hoofdmap van het project.
Dit bestand zit niet in de repository. Maak het aan door het voorbeeld te kopiëren:

```bash
copy .env.example .env      # Windows
cp .env.example .env        # macOS / Linux
```

Opbouw van `.env`:

| Instelling      | Betekenis                                        | Voorbeeld            |
|-----------------|--------------------------------------------------|----------------------|
| `DATABASE_PATH` | Locatie van de SQLite-database                   | `data/laptracker.db` |
| `EXPORT_FOLDER` | Map waarin CSV- en Excel-rapporten komen         | `exports`            |

Relatieve paden worden berekend vanaf de hoofdmap van het project. Absolute paden
(bv. `C:/iRacing/laptracker.db`) mogen ook. Een omgevingsvariabele met dezelfde
naam krijgt voorrang op de waarde in `.env`.

## Database

De applicatie gebruikt een SQLite-database met drie tabellen:

| Tabel    | Inhoud                                                             |
|----------|--------------------------------------------------------------------|
| `tracks` | id, name, configuration, country                                   |
| `cars`   | id, name, car_class                                                |
| `laps`   | id, track_id → tracks, car_id → cars, lap_ms, driven_on, conditions, notes |

Laptijden worden opgeslagen in milliseconden (`lap_ms`), zodat sorteren en
`MIN()` correct werken. In de applicatie worden ze getoond als `m:ss.mmm`.

**Voorbeelddatabase:** plaats het meegeleverde bestand `laptracker.db` in de map
`data/` in de hoofdmap van het project (of op de plek die je in `DATABASE_PATH`
instelt).

**Zonder voorbeelddatabase:** de tabellen worden bij de eerste start automatisch
aangemaakt. Voorbeeldgegevens toevoegen kan met:

```bash
python -m laptracker.seed_data
```

## Gebruik

```bash
python main.py
```

Het hoofdmenu:

```
  1. Snelste lap per track
  2. Alle laps van een track
  3. Laptijd toevoegen
  4. Track toevoegen
  5. Auto toevoegen
  6. Tracks en auto's bekijken
  7. Laptijd wijzigen
  8. Laptijd verwijderen
  9. Rapport exporteren (CSV/Excel)
  0. Stoppen
```

Laptijden voer je in als `m:ss.mmm` (bv. `2:17.452`), datums als `dd/mm/jjjj`.
Bij vragen met een waarde tussen `[ ]` neemt Enter die waarde over.

## Projectstructuur

Het project volgt een gelaagde architectuur (UI → Service → Data Access → Domain):

```
iracing-tracker/
├── main.py                     startpunt van de applicatie
├── .env.example                voorbeeld van het instellingenbestand
├── requirements.txt
└── laptracker/
    ├── config.py               inlezen van .env (environs)
    ├── seed_data.py            voorbeeldgegevens toevoegen
    ├── domain/                 domeinklassen Track, Car, Lap (dataclasses)
    ├── data_access/            Database-klasse en repositories (alle SQL)
    ├── services/               logica en validatie, rapporten (pandas)
    ├── ui/                     menu in de terminal
    └── utils/                  omzetten van laptijden
```

## Gebruikte packages

- `environs`: instellingen inlezen uit `.env`
- `pandas`: rapporten maken en statistieken berekenen
- `openpyxl`: Excel-bestanden schrijven (gebruikt door pandas)
