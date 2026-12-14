
import csv
from pathlib import Path

from cache_sim import simulate_cache


ANALYSIS_DIR = Path(__file__).parent

GAMES = {
    "br8kout": ANALYSIS_DIR / "br8kout.csv",
    "snake": ANALYSIS_DIR / "snake.csv",
    "tank": ANALYSIS_DIR / "tank.csv",
}

CACHE_SIZES = [16, 32, 64, 128, 256, 512]
BLOCK_SIZES = [2, 4, 8, 16]
ASSOCIATIVITIES = [1, 2, 4]

OUTPUT_FILE = ANALYSIS_DIR / "results_cache.csv"


def run_sweep():
    results = []

    for game_name, trace_path in GAMES.items():
        if not trace_path.exists():
            raise FileNotFoundError(f"Missing trace: {trace_path}")

        print(f"\nProcessing {game_name}...")

        for cache_size in CACHE_SIZES:
            for block_size in BLOCK_SIZES:
                for ways in ASSOCIATIVITIES:

                    # Skip configurations with fewer than one set
                    if cache_size < block_size * ways:
                        continue

                    # Skip configurations that do not form whole sets
                    if cache_size % (block_size * ways) != 0:
                        continue

                    result = simulate_cache(
                        trace_path,
                        cache_size,
                        block_size,
                        ways
                    )

                    amat = 1 + result["miss_rate"] * 35

                    row = {
                        "game": game_name,
                        "cache_size": cache_size,
                        "block_size": block_size,
                        "associativity": ways,
                        "accesses": result["accesses"],
                        "hits": result["hits"],
                        "misses": result["misses"],
                        "miss_rate": result["miss_rate"],
                        "amat_cycles": amat,
                    }

                    results.append(row)

                    print(
                        f"  Size={cache_size:3} B, "
                        f"Block={block_size:2} B, "
                        f"Ways={ways}: "
                        f"Miss rate={result['miss_rate']:.4%}"
                    )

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
        writer.writerows(results)

    print("\nCache sweep completed!")
    print(f"Total configurations: {len(results)}")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    run_sweep()

