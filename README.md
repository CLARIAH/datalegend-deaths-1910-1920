# Openarch Dutch death certificates 1910-1920: data, queries and the Spanish flu story

This repository keeps the dataset **Openarch Dutch death certificates 1910-1920
as Linked Data (RDF)** usable after the TriplyDB instance at
druid.datalegend.net ends on 2026-12-31, when dataLegend's triplestore Druid
moves to LDMax. It also keeps the
data story built on it, *The 'Spanish' Flu Epidemic in The Netherlands
1918-19*, which can now be rerun on your own computer.

- **Data:** Dutch death certificates 1910-1920 from openarch.nl, modelled with
  the LINKS Zeeland Challenge data model, as RDF: 25,598,173 statements in 32
  graphs. The dataset also bundles municipality data from gemeentegeschiedenis.nl
  and the HISCO occupational classifications.
  - **Formerly:** <https://druid.datalegend.net/dataLegend/deaths-1910-1920>.
  - **Archived on:** Dataverse.nl, KNAW-HuC collection *Dutch Civil Registration*: [doi:10.34894/QNMHPR](https://doi.org/10.34894/QNMHPR). The source data it was made from is in the same collection: *Openarch Dutch death certificates*, [doi:10.34894/7P3DAF](https://doi.org/10.34894/7P3DAF).
- **Story:** written by Ruben Schalk, Rick Mourits, Ingrid van Dijk, Auke Rijpma
  and Richard Zijdeman (first version 2020, Druid version 2023), formerly
  <https://druid.datalegend.net/fair-paper-project/-/stories/The-Spanish-Flu-Epidemic-in-NL>.
  - **Read it online:** <https://clariah.github.io/datalegend-deaths-1910-1920/page/spanish-flu-story.html> (no code; each query and its result linked).

## Rerun the story

You need Docker, Python 3.9 or later, and the QLever command line tool
(`pip install qlever`).

```bash
python3 run.py                   # get data, build index, start QLever, run queries, compare
```

`run.py` runs these steps, which can also be run one at a time:

| Step | What it does |
|---|---|
| `get-data` | Downloads `deaths-1910-1920.nq.gz` (166 MB) into `work/` and checks its SHA-256. Default source: Dataverse.nl, [doi:10.34894/QNMHPR](https://doi.org/10.34894/QNMHPR). Alternatives: `--source druid` (until 2026-12-31) or `--source /path/to/deaths-1910-1920.nq.gz`. |
| `index` | Builds a QLever index in `work/`, which takes about 70 seconds. |
| `start` | Starts QLever on <http://localhost:7019>. |
| `queries` | Runs `queries/story/*.rq` and writes `results/*.csv`. Add `--all` to also run `queries-original/other/`. |
| `compare` | Checks `results/` against `expected/qlever/`. |
| `stop` | Stops QLever. |

Then open the story as a notebook:

```bash
pip install -r requirements.txt
jupyter notebook spanish-flu-story.ipynb
```

The notebook holds the story's own text. Each query's SPARQL appears in a
collapsible block, then the query is rerun on the local QLever and drawn
as a table, chart or map. It is saved with its output, so it
can also be read without running anything. `build_notebook.py` regenerates
it from `story/spanish-flu-story-druid.json`.

**For readers who don't code:** `page/spanish-flu-story.html` is the same
story as a single web page: text, tables, charts and maps, with each query
folded away under a ▶ and a link to its file. There is no Python. To rebuild
it after rerunning the notebook:

```bash
quarto render spanish-flu-story.ipynb --to html --metadata-file story-page.yml --output spanish-flu-story.html
mv spanish-flu-story.html page/
```

Once a public SPARQL endpoint serves this dataset, set `PUBLIC_ENDPOINT` in
`build_notebook.py` and rebuild. Each query then also gets a "Run this query"
link.

**Checked on 2026-12-12:** an index built from scratch reproduces all 8
expected results exactly.

## Why the story page is static

> **Real interactivity belongs in the live layer.**

The archive keeps what the story says: its text, its queries, their results
and its figures. Static pages and plain files last longest, so the figures
here are fixed images. On Druid you could hover over a chart or map to see
exact values; here, each query links to its full result as a CSV file
instead, so every number can still be looked up.

Exploring the data further, changing a query and running it again, is the
job of a live SPARQL service and its editor (for example LDMax's SPARQL IDE
or MatGUI on a public endpoint), not of the archive.

## Contents

| Path | What |
|---|---|
| `queries/story/` | The queries to use: the story's 8 queries, numbered in story order, made to run on any standard SPARQL 1.1 engine. They carry a grlc header. |
| `queries-original/` | The record: every query exactly as it was on Druid, unchanged. |
| `queries-original/story/` | The story's 8 queries as the story ran them, numbered like `queries/story/`. Compare a file with its partner to see what changed. |
| `queries-original/other/` | 6 other public queries saved on Druid for this dataset, by dataLegend and Ruben Schalk; last version of each. 5 use Virtuoso-only functions (`bif:`) and do not run on QLever; they are kept as a record. |
| `expected/qlever/` | Results of `queries/story/` on QLever, as CSV: what `run.py compare` checks against, and what the story page links to. |
| `expected/druid-virtuoso-original/` | Results of the original queries on Druid's Virtuoso, 2026-12-12: the numbers the story showed. |
| `docs/query-fixes.md` | Why the queries had to be fixed, how they were checked, and where the original story's numbers were wrong. |
| `story/` | The story as Druid stored it (`.json`), and as readable Markdown. |
| `metadata/druid-dataset.json` | Druid's description of the dataset and its graphs. |
| `spanish-flu-story.ipynb` | The story as a notebook. |
| `page/spanish-flu-story.html` | The story as a web page without code, built from the notebook with Quarto (`story-page.yml`). |
| `run.py`, `Qleverfile`, `build_notebook.py` | Scripts. |

## What changed compared to the story on Druid

- **Query fixes:** on Druid's default engine (Speedy), 7 of the 8 queries returned nothing
  or timed out. Some used date functions the SPARQL standard doesn't allow;
  others broke on the 0.3% of death dates that are empty. On Druid's Virtuoso the
  fixed queries give the same results as the originals, except query 02, which was
  restructured to fit in memory.
- **Counts per municipality:** the original story's counts of deaths per municipality
  (queries 04 and 05) were 16 and 4 times too high. The municipality data is
  loaded twice in the dataset, and Druid's Virtuoso counted both copies.
  - **Rates were not affected:** excess mortality and shares were correct.
  - **Thresholds were:** some small municipalities passed the story's thresholds only because of the inflated counts, so the maps and tables here have fewer municipalities.

Details are in `docs/query-fixes.md`.

- **Contact:** the story's closing contact line now points to data@iisg.nl instead of an author's personal email address. Apart from that, the story text is unchanged; only its metadata block (authors, abstract, keywords) is laid out as readable text instead of code.

## Related

- A 2020 static page of the story: [CLARIAH/wp4-stories](https://github.com/CLARIAH/wp4-stories), folder `spanishFluNetherlands`.
- Scripts behind the Openarch source deposit, as its description on Dataverse.nl says: [CLARIAH/wp4-civreg](https://github.com/CLARIAH/wp4-civreg).

## Cite

- **The data:** Schalk, Ruben; Mourits, Rick; Rijpma, Auke, 2026, "Openarch Dutch death certificates
  1910-1920 as Linked Data (RDF)", https://doi.org/10.34894/QNMHPR, DataverseNL.
- **Related articles:**
  - Mourits, R. J., Schalk, R., Meroño-Peñuela, A., Raad, J., Rijpma, A., Van den Hout, B., & Zijdeman, R. L.
    (2021). Retracing Hotbeds of the 1918–19 Influenza Pandemic. Spatial Differences in Seasonal Excess
    Mortality in the Netherlands. *Historical Life Course Studies*, 10, 145–150. https://doi.org/10.51964/hlcs9584
  - Rijpma, A., van Dijk, I. K., Schalk, R., Zijdeman, R. L., & Mourits, R. J. (2022). Unequal excess
    mortality during the Spanish Flu pandemic in the Netherlands. *Economics & Human Biology*, 47, 101179.
    https://doi.org/10.1016/j.ehb.2022.101179

## Licence

- **Code** (`run.py`, `build_notebook.py`): MIT, see `LICENSE`.
- **Queries, results and documentation:** CC BY-SA 4.0.
- **Story text:** belongs to its authors. Druid recorded no licence for it.
- **Data:** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Credit the
  bundled sources when reusing: openarch.nl (death certificates),
  gemeentegeschiedenis.nl (municipalities) and HISCO (occupations).
