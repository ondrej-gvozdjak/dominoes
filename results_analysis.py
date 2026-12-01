from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_RESULTS_PATH = ROOT / "agent_comparison_data" / "last_results.txt"
DEFAULT_CHART_PATH = ROOT / "agent_comparison_graphs" / "last_results.png"


def load_results(path):
    values = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        for token in line.replace("[", " ").replace("]", " ").replace(",", " ").split():
            try:
                values.append(int(token))
            except ValueError:
                continue
    if not values:
        raise ValueError(f"No numeric results found in {path}")
    return values


def analyze_results(results_path=DEFAULT_RESULTS_PATH, chart_path=DEFAULT_CHART_PATH):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    results = load_results(Path(results_path))
    average = sum(results) / len(results)
    print(f"Average result: {average} pips/game")

    cumulative = []
    running_total = 0
    for value in results:
        running_total += value
        cumulative.append(running_total)

    plt.figure(figsize=(12, 6))
    plt.plot(range(1, len(results) + 1), cumulative, color="tab:blue", linewidth=2, marker="o")
    plt.axhline(0, color="black", linestyle="--", linewidth=1, alpha=0.7)
    plt.title(f"Cumulative Results - {len(results)} games, average {average} pips/game")
    plt.xlabel("Game number")
    plt.ylabel("Cumulative total")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    chart_path = Path(chart_path)
    chart_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(chart_path, dpi=200)
    plt.close()
    print(f"Saved cumulative chart to {chart_path}")


if __name__ == "__main__":
    analyze_results()
