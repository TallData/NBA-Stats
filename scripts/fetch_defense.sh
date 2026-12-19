#!/usr/bin/env bash
# Run from repository root with a dedicated input directory.
set -euo pipefail
folder=${1:?Provide an input directory}
mkdir -p "$folder"
fetch() {
  if [[ ! -f "$folder/$1" ]]; then
    curl --retry 2 -fsSL "$2" -o "$folder/$1.part"
    mv "$folder/$1.part" "$folder/$1"
  fi
}
fetch nba.zip https://api.kaggle.com/v1/datasets/download/sumitrodatta/nba-aba-baa-stats
fetch teamsR.csv https://raw.githubusercontent.com/fivethirtyeight/data/master/nba-raptor/modern_RAPTOR_by_team.csv
fetch shots https://raw.githubusercontent.com/maxhostetter-eng/nba-defensive-shot-tracking-analysis/366c2c3cbfbbf6966353cfe88229484575a8bafc/nba_player_defense_cache.csv
for year in 2017-18 2018-19 2019-20 2020-21; do
  fetch "$year.csv" "https://raw.githubusercontent.com/altschm1/nba-matchup-data/7365d758e6f60df25de3b6784dc5509d12e08d8f/final_data/$year/matchups.csv"
done
(cd "$folder" && sha256sum -c -) < outputs/defense/sources.sha256
