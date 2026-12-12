# Why the story's queries were fixed, and how they were checked

Story: <https://druid.datalegend.net/fair-paper-project/-/stories/The-Spanish-Flu-Epidemic-in-NL>
Dataset: `dataLegend/deaths-1910-1920` (25.6M statements, flagged with data quality issues)
Checked: 2026-12-12

All 8 queries in the story were run on both engines Druid now offers:
**Speedy** (the default `/sparql` endpoint) and the reinstated **Virtuoso**
service (`/services/deaths-1910-1920/sparql`).

- `queries/story-original/`: the queries exactly as in the story, numbered 01-08 in story order
- `queries/story/`: the same queries, made to work on standards-compliant engines
- `expected/druid-virtuoso-original/`: results of the **original** queries on Druid's Virtuoso, 2026-12-12 (the
  numbers the story showed)
- `story/spanish-flu-story-druid.json`: the story as the Druid API returns it

## Why the story showed nothing

| Cause | Effect | Queries |
|---|---|---|
| `year(xsd:date(?date))` or `year(?date)` on an `xsd:date`. In SPARQL 1.1, `year()`/`month()` are defined on `xsd:dateTime` only. Virtuoso accepted it; Speedy returns unbound. | Every row filtered out: 0 results | 07, 02 |
| 2,880 of 929,615 death dates (0.3%) are empty strings. These are invalid literals that Triply's quality procedure now stores as plain text. Virtuoso turns them into year `1`; Speedy leaves them unbound. Then `sum(if(?year = 1918, 1, 0))` raises an error, which per the standard makes the whole SUM unbound. | Any group with a single bad date drops out silently (q07: 56 instead of 58 occupational groups) | all that count per year/month |
| Speedy stops queries after about 57 s. | `504 Gateway Timeout` | 01, 02, 03, 04, 05, 06 |

Also invalid but harmless here: 521 of 679,222 ages (0.08%) are text such as
`"11 maanden"` (11 months); the age filters exclude them on both engines.

## Fixes in `queries/story/`

1. `year(xsd:date(?date))` and `year(?date)` → `year(xsd:dateTime(?date))`.
2. `FILTER(BOUND(?year))` after each year binding, so records without a valid
   date are skipped instead of breaking a group's aggregate.

## Verification

| # | Query | Original on Virtuoso | Fixed on Virtuoso | Fixed on Speedy |
|---|---|---|---|---|
| 01 | Share of death certificates | 11 rows | identical | timeout |
| 02 | Share of known occupations | 933 | identical | timeout |
| 03 | Total deaths by month | 12 | identical | timeout |
| 04 | Excess mortality in 1918 | 956 | identical | timeout |
| 05 | Excess mortality Nov 1918 per municipality | 840 | identical | timeout |
| 06 | Social distribution of the flu | 104 | identical | timeout |
| 07 | Excess mortality aged 18-45 per occupational group | 58 | identical | 58, identical |
| 08 | Correlation excess mortality / HISCAM | 36 | identical | 36, same apart from float precision |

## QLever test (2026-12-12)

The dataset dump (`download.nq.gz`, 25,598,173 quads, exactly Druid's
statement count) was indexed in a local QLever (`Qleverfile` in the repo root) in about
70 s. `expected/qlever/` holds the fixed queries' results there.

| # | QLever vs Virtuoso |
|---|---|
| 01, 03, 06, 07, 08 | identical |
| 02 | the original query ran out of memory; it was restructured (deaths counted per municipality first, then joined to geometries). Shares identical, 932 vs 933 rows |
| 04, 05 | rates identical, **counts differ by ×16 / ×4**; Virtuoso shows 36 / 112 extra small municipalities (see below) |

**Virtuoso double-counts in the municipality queries.** The gemeentegeschiedenis
data is loaded twice in this dataset, as graphs `…/graph/data` and
`…/graph/data-1` (47,351 triples each). Several municipality triples also occur
in two other graphs. Druid's Virtuoso returns one solution per copy, whereas
standard SPARQL (QLever, and Druid's own Speedy) treats the default graph as a
set. Example: Aagtekerke has 104 deaths; joined through `gg:identifies` and
`gg:name`, Virtuoso counts 416. So in the original story:

- **rates** (excess mortality, shares) are correct, because numerator and
  denominator are inflated equally;
- **absolute counts** in q04 (`mean`, `1918`) are ×16 and in q05 (`mean`,
  `november_1918`) ×4 too high;
- the `> 1` thresholds let in 36 (q04) and 112 (q05) small municipalities that
  have too few deaths under correct counting.

q01, q03, q06, q07 and q08 do not join through the duplicated graphs and are not
affected.

Also changed for portability: `concat('reds,', ?number)` → `concat('reds,', str(?number))`
in q02 and q04 (standard `CONCAT` takes strings only; QLever left the map
colour empty otherwise).

So the date fixes do not change any result on Virtuoso. The restructured q02
does: it counts each death once, so its counts drop by ×16 on Virtuoso too,
while the shares stay the same. On a standards-compliant
engine they give the same results, as far as that engine can finish them in
time. Six queries are too heavy for Speedy's time limit; they need Virtuoso
now, and later a faster engine such as QLever.
