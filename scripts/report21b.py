"""Produce a readable comparison alongside the long-form research exports."""
import pandas as pd


def render(out, models, res, md):
    def load(name):
        return pd.read_csv(out / (name + ".csv"))

    main = ["Classic", "ACRT", "A50R25", "A25R50"]
    names = {"ACRT": "2.1"}
    positions = load("history_positions").set_index("role").drop("Unknown")
    peaks = load("history_top20")
    counts = pd.crosstab(peaks.model, peaks.role)
    scores = res.pivot(index="model",columns="benchmark",values="peak_rho").loc[models]
    scores["spread"] = positions[models].max() - positions[models].min()
    for pool, metric in [("matched","bpm"),("onoff","onoff")]:
        x = load(pool+"_positions").set_index("role").drop("Unknown",errors="ignore")
        scores[metric+" gap"] = [(x[m+"_pct"]-x[metric+"_pct"]).abs().mean() for m in models]
    scores.to_csv(out/"summary.csv",float_format="%.7f")
    def display(x):
        return md(x.rename(index=names,columns=names).reset_index().round(4))
    def ranks(frame, cols):
        tab = {}
        for m in cols:
            part = frame[frame.model==m]
            assert len(part)==20
            tab[names.get(m,m)] = [f"{n} ({y}–{str(y+3)[-2:]}, {v:.2f})"
                                  for n,y,v in zip(part.player_name,part.start,part.score)]
        return md(pd.DataFrame({"Rank":range(1,21),**tab}))
    sections = ["# Three-year peaks · TPVI 2.1B",
        "A = standardized share of playmaking. R = position-relative share of rebounding. Numbers are percentages. 2.1 is A50R100. See [study design](README.md).",
        "## All-time top 20", "Start and end years span three regular seasons. Each score is the mean in that model’s units.",
        ranks(peaks,main), "## Selected players",md(load("history_focus")[["player_name"]+models].rename(columns=names)),
        "## Peak rank correlations and position checks",
        "Spread is the range of five position means in index points. Gaps are mean absolute differences in position-average within-season percentile versus the indicated benchmark, in percentile points. Lower gaps indicate closer agreement with that benchmark.",
        display(scores),"## Average season score by position",display(positions[models].T.rename_axis("model")),
        "## Top 20 by position at window end", display(counts.loc[models])]
    for label,metrics in [("matched",["bpm","obpm","vorp","ws"]),("onoff",["onoff"])]:
        sections.extend(["## "+label.title()+" comparisons",
                         md(load(label+"_focus")[["player_name"]+main+metrics].rename(columns=names)),
                         "### Number of benchmark top-20 matches (including benchmark ties)",
                         display(res[res.pool==label].pivot(index="model",columns="benchmark",values="overlap20").loc[models])])
    for a in [25,37.5,50]:
        sections.extend([f"## All blends with {a}% standardized playmaking",
                         ranks(peaks,[f"A{a}R{r}" for r in [25,50,75]])])
    (out/"rankings.md").write_text("\n\n".join(sections)+"\n")
