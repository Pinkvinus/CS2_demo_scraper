"""Export pseudonymised tick and player-death data from a CS2 demo."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import pandas as pd
from demoparser2 import DemoParser


def pseudonymise_demo(ticks, deaths):
    """Keep the same player IDs across both tables for this demo only."""
    player_ids = {}

    def pseudonym(steam_id):
        if pd.isna(steam_id) or str(steam_id) in ("", "0"):
            return None
        steam_id = str(steam_id)
        if steam_id not in player_ids:
            player_ids[steam_id] = uuid4().hex
        return player_ids[steam_id]

    private_ticks = ticks.reindex(columns=["tick", "X", "Y"]).copy()
    private_ticks["player_id"] = ticks["steamid"].map(pseudonym).astype("string")

    private_deaths = deaths.reindex(columns=[
        "tick", "total_rounds_played", "attacker_X", "attacker_Y", "user_X", "user_Y",
    ]).copy()
    for role, player in [("attacker", "attacker"), ("user", "victim"), ("assister", "assister")]:
        steam_id_column = f"{role}_steamid"
        if steam_id_column in deaths:
            private_deaths[f"{player}_id"] = deaths[steam_id_column].map(pseudonym).astype("string")
        else:
            private_deaths[f"{player}_id"] = pd.Series(
                pd.NA, index=deaths.index, dtype="string"
            )

    private_ticks.attrs.clear()
    private_deaths.attrs.clear()
    return private_ticks, private_deaths


def export_demo(demo_path, output_dir):
    if output_dir.exists():
        raise FileExistsError(output_dir)

    parser = DemoParser(str(demo_path))
    ticks = parser.parse_ticks(["X", "Y"])
    deaths = parser.parse_event("player_death", player=["X", "Y"], other=["total_rounds_played"])
    ticks, deaths = pseudonymise_demo(ticks, deaths)

    # Publish the pair together after both files have been written.
    with TemporaryDirectory(dir=output_dir.parent) as temp_dir:
        staged = Path(temp_dir) / "export"
        staged.mkdir()
        ticks.to_parquet(staged / "ticks.parquet", index=False)
        deaths.to_json(staged / "player_death.json", orient="records")
        staged.rename(output_dir)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("demo", type=Path, help="Input .dem file")
    cli.add_argument("output_dir", type=Path, help="New directory for the two output files")
    args = cli.parse_args()
    export_demo(args.demo, args.output_dir)


if __name__ == "__main__":
    main()
