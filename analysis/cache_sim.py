
import csv
import argparse
from pathlib import Path


def load_trace(trace_path):
    """
    Read a trace CSV and return memory addresses in access order.

    Reads are processed first, followed by writes.
    Every address represents one cache access.
    """
    addresses = []

    with open(trace_path, "r", newline="") as file:
        reader = csv.DictReader(file)

        required = {"reads", "writes"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Trace must contain reads and writes columns.")

        for row in reader:
            for column in ("reads", "writes"):
                value = (row[column] or "").strip()

                if value:
                    for address in value.split(";"):
                        address = address.strip()
                        if address:
                            addresses.append(int(address, 16))

    return addresses


def simulate_accesses(addresses, cache_size, block_size, ways):
    """
    Simulate an LRU cache.

    Each set stores tags in LRU order:
    least recently used at index 0,
    most recently used at the end.
    """
    if cache_size <= 0 or block_size <= 0 or ways <= 0:
        raise ValueError("Cache size, block size and ways must be positive.")

    if cache_size % (block_size * ways) != 0:
        raise ValueError("This configuration does not produce a whole number of sets.")

    number_of_sets = cache_size // (block_size * ways)

    if number_of_sets < 1:
        raise ValueError("Cache must contain at least one set.")

    cache = [[] for _ in range(number_of_sets)]

    hits = 0
    misses = 0

    for address in addresses:
        block_number = address // block_size
        set_index = block_number % number_of_sets
        tag = block_number // number_of_sets

        current_set = cache[set_index]

        if tag in current_set:
            # Cache hit: move tag to most-recently-used position.
            hits += 1
            current_set.remove(tag)
            current_set.append(tag)

        else:
            # Cache miss.
            misses += 1

            # If full, remove the least recently used tag.
            if len(current_set) >= ways:
                current_set.pop(0)

            # Insert the new tag as most recently used.
            current_set.append(tag)

    accesses = hits + misses
    miss_rate = misses / accesses if accesses else 0.0

    return {
        "accesses": accesses,
        "hits": hits,
        "misses": misses,
        "miss_rate": miss_rate,
    }


def simulate_cache(trace_path, cache_size, block_size, ways):
    addresses = load_trace(trace_path)

    return simulate_accesses(
        addresses,
        cache_size,
        block_size,
        ways
    )


def hand_test():
    """Verify the required 16-byte direct-mapped example."""

    addresses = [0, 1, 4, 16, 0]

    result = simulate_accesses(
        addresses,
        cache_size=16,
        block_size=4,
        ways=1
    )

    expected = {
        "accesses": 5,
        "hits": 1,
        "misses": 4,
        "miss_rate": 0.8,
    }

    print("Hand test")
    print("Addresses:", addresses)
    print("Expected:", expected)
    print("Actual:", result)

    assert result == expected, "Hand test failed!"

    print("PASS: Hand test successful.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="CHIP-8 LRU cache simulator"
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Run the required hand-calculated test"
    )

    parser.add_argument("--trace", help="Path to a trace CSV")
    parser.add_argument("--size", type=int, help="Cache size in bytes")
    parser.add_argument("--block", type=int, help="Block size in bytes")
    parser.add_argument("--ways", type=int, help="Cache associativity")

    args = parser.parse_args()

    if args.test:
        hand_test()

    elif args.trace and args.size and args.block and args.ways:
        result = simulate_cache(
            args.trace,
            args.size,
            args.block,
            args.ways
        )

        print("\nCache simulation results")
        print("------------------------")
        print("Accesses:", result["accesses"])
        print("Hits:", result["hits"])
        print("Misses:", result["misses"])
        print(f"Miss rate: {result['miss_rate']:.4%}")

    else:
        parser.print_help()

