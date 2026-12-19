from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "finalproject_data"
RESULTS_DIR = DATA_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_DIR / "finalproject_PRT_all_participants.csv")

df = df[df["block"] == "nonpractice"].dropna(subset=["rt"]).copy()
df = df[(df["rt"] >= 0.2) & (df["rt"] <= df["rt"].mean() + 3 * df["rt"].std())].copy()
df.to_csv(RESULTS_DIR / "cleaned_PRT.csv", index=False)

subj_means = df.groupby(["participant_id", "experimental_condition"], as_index=False)["rt"].mean()
summary = (
    subj_means.groupby("experimental_condition")["rt"]
    .agg(mean="mean", sd="std", se="sem", n="count")
    .round(3)
)
print(summary)
summary.to_csv(RESULTS_DIR / "condition_summary.csv", index=True)

for cond, group in subj_means.groupby("experimental_condition"):
    plt.bar(
        cond,
        group["rt"].mean(),
        yerr=group["rt"].sem(),
        capsize=5,
        alpha=0.6,
        edgecolor="black",
        label=cond,
    )
    plt.scatter([cond] * len(group), group["rt"], color="black", zorder=5)

plt.title("Mean Reaction Time by Condition (±1 SE)")
plt.xlabel("Condition")
plt.ylabel("Reaction Time (seconds)")
plt.legend(title="Condition")
plt.savefig(FIGURES_DIR / "mean_rt.png", dpi=300)
plt.show()

for cond, group in df.groupby("experimental_condition"):
    plt.hist(group["rt"], bins=15, alpha=0.6, edgecolor="black", label=cond)

plt.title("Distribution of Reaction Time by Condition")
plt.xlabel("Reaction Time (seconds)")
plt.ylabel("Frequency (Trial Count)")
plt.legend(title="Condition")
plt.savefig(FIGURES_DIR / "histogram_rt.png", dpi=300)
plt.show()
