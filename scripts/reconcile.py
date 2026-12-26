"""Reconcile ESPN summaries without regenerating or rewriting editorial notes."""
import game_feed as feed

# Confirmed corrections where ESPN had inconsistent team and player totals.
# https://www.nba.com/game/uta-vs-nyk-0022600429/box-score
# https://www.nba.com/game/sas-vs-bkn-0022600427/box-score
UTAH = "401910178"
SPURS = "401910176"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def correct(gid, game):
    """Apply reviewed, game-specific corrections even when a cached summary is stale."""
    if gid not in (UTAH, SPURS):
        return
    check(game["date"] == "2026-12-23", "unexpected correction date")
    teams = game["teams"]
    if gid == UTAH:
        check(sum(p[7] for p in teams["UTAH"]) == 80, "unexpected Utah shot total")
        return
    by_id = {p[0]: p for p in teams["SA"]}
    for pid, column, old, new in [("5037871", 7, 14, 13), ("4592479", 4, 7, 6)]:
        check(by_id[pid][column] in (old, new), "unrecognized Spurs correction")
        by_id[pid][column] = new
    check(sum(p[7] for p in teams["SA"]) == 72, "unexpected Spurs shot total")


def validate(gid, game, summary):
    """Do not silently allocate team discrepancies to arbitrary player rows."""
    correct(gid, game)
    sides = summary["boxscore"]["teams"]
    check(len(sides) == 2 and {s["team"]["abbreviation"] for s in sides} == set(game["teams"]),
          "inconsistent team identities")
    for side in sides:
        team = side["team"]["abbreviation"]
        stats = {s["name"]: s for s in side["statistics"]}
        box = next(b for b in summary["boxscore"]["players"]
                   if b["team"]["abbreviation"] == team)["statistics"][0]
        for field, label, column in [
                ("fieldGoalsMade-fieldGoalsAttempted", "FG", 7),
                ("threePointFieldGoalsMade-threePointFieldGoalsAttempted", "3PT", None),
                ("freeThrowsMade-freeThrowsAttempted", "FT", 8)]:
            made, attempts = map(int, stats[field]["displayValue"].split("-"))
            pos = box["labels"].index(label)
            shots = [tuple(map(int, p["stats"][pos].split("-"))) for p in box["athletes"]
                     if not p.get("didNotPlay")]
            check(all(0 <= m <= a for m,a in shots), "invalid made/attempted")
            check(made == sum(m for m,_ in shots), f"{gid} {team} {label}: made mismatch")
            total = (sum(p[column] for p in game["teams"][team]) if column is not None
                     else sum(a for _,a in shots))
            if column == 7 and ((gid, team, made, attempts) == (UTAH, "UTAH", 41, 81)
                             or (gid, team, made, attempts) == (SPURS, "SA", 30, 73)):
                stats[field]["displayValue"] = f"{made}-{total}"
                attempts = total
            check(0 <= made <= attempts == total,
                  f"{gid} {team} {field}: team {attempts} vs players {total}")


def refresh_item(item, replacement):
    """Preserve source attribution, related links and valid narrative on replay."""
    check((item["id"], item["date"]) == (replacement["id"], replacement["date"]),
          "mismatched note")
    if item["teams"] != replacement["teams"] and item.get("analysis"):
        # Only invalidate a generated sentence if its numeric fact is no longer true.
        old = feed.options(item, "")[1]
        new = feed.options(replacement, "")[1]
        for fact in old:
            if item["analysis"].endswith(fact) and fact not in new:
                item["analysis"] = item["analysis"][:-len(fact)] + new[-1]
                break
    for field in ("teams", "headline", "body"):
        item[field] = replacement[field]


def offline_note(item):
    if item["id"] != UTAH:
        return
    team, other = item["teams"]
    check(team[:5] == ["UTAH", 127, 48, 51, 28] and other[0] == "NY", "unexpected Utah line")
    corrected = dict(item)
    corrected["teams"] = [team[:5] + [61.9], other]
    corrected["body"] = list(item["body"])
    corrected["body"][1] = corrected["body"][1].replace("UTAH shot 61.1%", "UTAH shot 61.9%")
    refresh_item(item, corrected)
