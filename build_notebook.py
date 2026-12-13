#!/usr/bin/env python3
"""Build spanish-flu-story.ipynb from the story as Druid stored it.

Text blocks become Markdown cells, unchanged; only the story's metadata
block (authors, affiliations, abstract) is turned into readable text. Each
query block becomes a collapsible block with the query and links, then a code
cell that runs the matching query from queries/story/ against the local QLever
and draws what the story showed: a table, a chart or a map.
"""
import json
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STORY = json.loads((ROOT / "story" / "spanish-flu-story-druid.json").read_text())

QUERIES = sorted(p.stem for p in (ROOT / "queries" / "story").glob("*.rq"))

REPO_URL = "https://github.com/CLARIAH/datalegend-deaths-1910-1920"
# A public SPARQL endpoint serving this dataset. When set, each query gets a
# "Run this query" link that opens it in YASGUI on that endpoint.
PUBLIC_ENDPOINT = None
YASGUI = "https://yasgui.org/"

# How each story query is shown, in story order.
VIEWS = [
    'df = sparql("{q}")\nshow_table(df)',
    'df = sparql("{q}")\nshow_map(df, "occshare", "Share of known occupations (%)", cmap="Reds")',
    'df = sparql("{q}")\n'
    'ax = df.set_index("month").plot(marker="o", figsize=(8, 4), title="Deaths per month")\n'
    'ax.set_xlabel("month"); ax.set_ylabel("deaths");',
    'df = sparql("{q}")\nshow_map(df, "excess", "Excess mortality in 1918 (1918 deaths / mean 1910-1917)",'
    ' cmap="Reds", vmax=df["excess"].quantile(0.98))',
    'df = sparql("{q}")\nshow_table(df.head(20))',
    'df = sparql("{q}")\n'
    'ax = df.set_index("age").plot(figsize=(8, 4), title="Share of deaths by age (%)")\n'
    'ax.set_ylabel("% of deaths");',
    'df = sparql("{q}")\nshow_table(df.head(20))',
    'df = sparql("{q}")\n'
    'ax = df.plot.scatter(x="hiscam", y="excess_death_rate", figsize=(6, 4),'
    ' title="Mean excess mortality (ages 18-45) by HISCAM score")',
]

SETUP = '''\
# Run `python3 run.py` first: it downloads the data and starts QLever on port 7019.
import io
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon
from shapely import wkt

ENDPOINT = "http://localhost:7019"
QUERIES = Path("queries") / "story"


def sparql(name):
    """Run queries/story/<name>.rq and return the result as a DataFrame."""
    body = urllib.parse.urlencode({"query": (QUERIES / f"{name}.rq").read_text()}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={"Accept": "text/csv"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return pd.read_csv(io.BytesIO(r.read()))


def show_table(df):
    """Show a result table without pandas' row numbers."""
    return df.style.hide(axis="index")


def show_map(df, value, title, cmap="Reds", vmax=None):
    """Draw the municipalities' WKT polygons, coloured by `value`."""
    patches, values = [], []
    for geom, v in zip(df["wkt"], df[value]):
        g = wkt.loads(geom)
        for poly in getattr(g, "geoms", [g]):
            patches.append(Polygon(list(poly.exterior.coords)))
            values.append(v)
    fig, ax = plt.subplots(figsize=(7, 8))
    pc = PatchCollection(patches, cmap=cmap, edgecolor="white", linewidth=0.1)
    pc.set_array(values)
    pc.set_clim(vmin=min(values), vmax=vmax or max(values))
    ax.add_collection(pc)
    ax.autoscale_view()
    ax.set_aspect(1.6)
    ax.axis("off")
    ax.set_title(title)
    fig.colorbar(pc, ax=ax, shrink=0.6)
    plt.show()
'''


def metadata_block(text):
    """Turn the story's <lncsmetadata> block into readable Markdown."""
    affs = dict(re.findall(r"- id: (\d+)\s+name: (.+)", text))
    people = re.findall(r"- name: (.+)\s+orcid: (\S+)\s+affiliation: (\S+)", text)
    keywords = re.findall(r"^  - (.+)$", text.split("keywords:")[1].split("abstract:")[0], flags=re.M)
    abstract = text.split("abstract:")[1].split("</lncsmetadata>")[0].strip()
    lines = ["**Authors:** " + "; ".join(
        f"[{n.strip()}](https://orcid.org/{o}) ({', '.join(affs[a] for a in aff.split(','))})"
        for n, o, aff in people), "", f"**Abstract:** {abstract}", "", "**Keywords:** " + ", ".join(keywords)]
    return "\n".join(lines)


def query_links(q, sparql, title):
    links = [f"[View query file]({REPO_URL}/blob/main/queries/story/{q}.rq)",
             f"[Result as CSV]({REPO_URL}/blob/main/expected/qlever/{q}.csv)"]
    if PUBLIC_ENDPOINT:
        frag = urllib.parse.urlencode({"query": sparql, "endpoint": PUBLIC_ENDPOINT, "requestMethod": "POST",
                                       "tabTitle": title, "outputFormat": "table"}, quote_via=urllib.parse.quote)
        links.append(f"[Run this query]({YASGUI}#{frag})")
    return " · ".join(links)


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text}


def main():
    cells = [
        md("# The 'Spanish' Flu Epidemic in The Netherlands 1918-19\n\n"
           "This notebook recreates the data story first published on Druid, "
           "<https://druid.datalegend.net/fair-paper-project/-/stories/The-Spanish-Flu-Epidemic-in-NL> "
           "(on TriplyDB; at the end of 2026 Druid, dataLegend's triplestore, moved to LDMax). The text below is the story's own text. "
           "The queries are the story's queries, made to run on any standard SPARQL 1.1 engine "
           "(see `docs/query-fixes.md`), here a local QLever.\n\n"
           "**One difference with the original story:** in section II, the counts of deaths per "
           "municipality are lower than the story showed. Druid's Virtuoso counted a copy of the "
           "municipality data that was loaded twice; the rates were not affected. "
           "See `docs/query-fixes.md`."),
        code(SETUP),
    ]
    qi = 0
    for block in STORY["content"]:
        if block["type"] == "paragraph":
            text = block["paragraph"]
            cells.append(md(metadata_block(text) if "<lncsmetadata>" in text else text))
        elif block["type"] == "query":
            q = QUERIES[qi]
            if block.get("caption"):
                cells.append(md(f"*{block['caption']}*"))
            sparql = (ROOT / "queries" / "story" / f"{q}.rq").read_text().rstrip()
            title = re.search(r"^#\+ summary: (.+)$", sparql, flags=re.M).group(1)
            cells.append(md(f"<details>\n<summary>SPARQL query: {title}</summary>\n\n"
                            f"```sparql\n{sparql}\n```\n\n</details>\n\n{query_links(q, sparql, title)}"))
            cells.append(code(f"# queries/story/{q}.rq\n" + VIEWS[qi].format(q=q)))
            qi += 1
    assert qi == len(QUERIES) == len(VIEWS)
    nb = {"cells": cells, "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    for i, c in enumerate(nb["cells"]):
        c["id"] = f"cell-{i:02d}"
    (ROOT / "spanish-flu-story.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
    print(f"spanish-flu-story.ipynb: {len(cells)} cells")


if __name__ == "__main__":
    main()
