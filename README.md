# CS2 Demo Scraper

This CS2 demo scraper uses the website [csstats.gg](https://csstats.gg/) to scrape demo files.


Note that you may need to update the header.

## Export pseudonymised demo data

Install the parser and export dependencies, then run the exporter on a local demo.

```sh
python -m pip install demoparser2 pandas pyarrow
python demo_parsing/export_private_demo.py match.dem exports/match-001
```

Create the parent directory (`exports` in this example) before running the
command. The exporter creates a new directory with `ticks.parquet` and
`player_death.json`. Tick data includes the tick and X/Y coordinates. Death
events include the tick, round count and attacker/victim coordinates.

Steam IDs are replaced with random player IDs shared between both files for one
export. Bots and missing Steam IDs have no player ID. A new export generates new
IDs. The files omit player names, cosmetic data and other fields outside the
export schema. Use a public-safe output directory name when sharing the export.
Gameplay traces may still be matched to a known replay, so treat this as
pseudonymisation.
