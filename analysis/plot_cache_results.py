
import csv
from pathlib import Path

import matplotlib.pyplot as plt


ANALYSIS_DIR = Path(__file__).parent
RESULTS_FILE = ANALYSIS_DIR / "results_cache.csv"

GAMES = ["br8kout", "snake", "tank"]
ASSOCIATIVITIES = [1, 2, 4]

CACHE_SIZES = [16, 32, 64, 128, 256, 512]
BLOCK_SIZES = [2, 4, 8, 16]

FIXED_BLOCK_SIZE = 8
FIXED_CACHE_SIZE = 128


def load_results():
    results = []

    with open(RESULTS_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            results.append({
                "game": row["game"],
                "cache_size": int(row["cache_size"]),
                "block_size": int(row["block_size"]),
                "associativity": int(row["associativity"]),
                "miss_rate": float(row["miss_rate"]) * 100,
                "amat_cycles": float(row["amat_cycles"]),
            })

    return results


def plot_miss_rate_vs_cache_size(results, game):
    plt.figure(figsize=(9, 6))

    for ways in ASSOCIATIVITIES:
        selected = [
            row for row in results
            if row["game"] == game
            and row["block_size"] == FIXED_BLOCK_SIZE
            and row["associativity"] == ways
        ]

        selected.sort(key=lambda row: row["cache_size"])

        x = [row["cache_size"] for row in selected]
        y = [row["miss_rate"] for row in selected]

        plt.plot(x, y, marker="o", label=f"{ways}-way")

    plt.title(
        f"{game.title()}: Miss Rate vs Cache Size "
        f"(Block Size = {FIXED_BLOCK_SIZE} B)"
    )
    plt.xlabel("Cache Size (bytes)")
    plt.ylabel("Miss Rate (%)")
    plt.xticks(CACHE_SIZES)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    output = ANALYSIS_DIR / f"{game}_miss_rate_cache_size.png"
    plt.savefig(output, dpi=300)
    plt.close()

    print(f"Saved: {output.name}")


def plot_miss_rate_vs_block_size(results, game):
    plt.figure(figsize=(9, 6))

    for ways in ASSOCIATIVITIES:
        selected = [
            row for row in results
            if row["game"] == game
            and row["cache_size"] == FIXED_CACHE_SIZE
            and row["associativity"] == ways
        ]

        selected.sort(key=lambda row: row["block_size"])

        x = [row["block_size"] for row in selected]
        y = [row["miss_rate"] for row in selected]

        plt.plot(x, y, marker="o", label=f"{ways}-way")

    plt.title(
        f"{game.title()}: Miss Rate vs Block Size "
        f"(Cache Size = {FIXED_CACHE_SIZE} B)"
    )
    plt.xlabel("Block Size (bytes)")
    plt.ylabel("Miss Rate (%)")
    plt.xticks(BLOCK_SIZES)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    output = ANALYSIS_DIR / f"{game}_miss_rate_block_size.png"
    plt.savefig(output, dpi=300)
    plt.close()

    print(f"Saved: {output.name}")


def main():
    results = load_results()

    for game in GAMES:
        plot_miss_rate_vs_cache_size(results, game)
        plot_miss_rate_vs_block_size(results, game)

    print("\nAll six cache plots generated successfully.")


if __name__ == "__main__":
    main()

