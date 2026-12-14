
import csv
from pathlib import Path

ANALYSIS_DIR = Path(__file__).parent
INPUT_FILE = ANALYSIS_DIR / "results_cache.csv"
OUTPUT_FILE = ANALYSIS_DIR / "best_cache_configs.csv"


def main():
    with open(INPUT_FILE, "r", newline="") as file:
        rows = list(csv.DictReader(file))

    games = sorted(set(row["game"] for row in rows))

    print("\nBEST CACHE CONFIGURATION FOR EACH GAME")
    print("=" * 75)

    best_rows = []

    for game in games:
        game_rows = [row for row in rows if row["game"] == game]

        best = min(game_rows, key=lambda row: float(row["amat_cycles"]))

        best_rows.append(best)

        print(f"\nGame: {game}")
        print(f"Cache size: {best['cache_size']} bytes")
        print(f"Block size: {best['block_size']} bytes")
        print(f"Associativity: {best['associativity']}-way")
        print(f"Miss rate: {float(best['miss_rate']):.4%}")
        print(f"AMAT: {float(best['amat_cycles']):.4f} cycles")

    print("\nCACHE SIZE COMPARISON")
    print("=" * 75)
    print("Fixed block size: 8 bytes")
    print("Fixed associativity: 2-way")

    for game in games:
        print(f"\n{game}:")

        game_rows = [
            row for row in rows
            if row["game"] == game
            and int(row["block_size"]) == 8
            and int(row["associativity"]) == 2
        ]

        game_rows.sort(key=lambda row: int(row["cache_size"]))

        previous_miss_rate = None

        for row in game_rows:
            size = int(row["cache_size"])
            miss_rate = float(row["miss_rate"]) * 100
            amat = float(row["amat_cycles"])

            print(
                f"{size:3} B: "
                f"Miss rate={miss_rate:8.4f}%, "
                f"AMAT={amat:.4f} cycles"
            )

            if previous_miss_rate is not None:
                improvement = previous_miss_rate - miss_rate
                print(f"      Improvement: {improvement:.4f} percentage points")

            previous_miss_rate = miss_rate

    fieldnames = [
        "game",
        "cache_size",
        "block_size",
        "associativity",
        "accesses",
        "hits",
        "misses",
        "miss_rate",
        "amat_cycles",
    ]

    with open(OUTPUT_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(best_rows)

    print(f"\nBest configurations saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

