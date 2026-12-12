"""
Dynamic Programming Assignment - Longest Common Subsequence
Implement three versions: naive recursive, memoization, and tabulation.
"""

import multiprocessing as mp
import json
import time


# ============================================================================
# PART 1: NAIVE RECURSIVE SOLUTION
# ============================================================================

def lcs_recursive(seq1, seq2):
    """
    Find the length of longest common subsequence using pure recursion.
    
    A subsequence is a sequence that appears in the same relative order but not
    necessarily contiguous. For example, "ACE" is a subsequence of "ABCDE".
    
    Args:
        seq1 (str): First DNA sequence
        seq2 (str): Second DNA sequence
    
    Returns:
        int: Length of longest common subsequence
    
    Example:
        lcs_recursive("AGGTAB", "GXTXAYB") returns 4 (LCS is "GTAB")
    
    WARNING: This will be exponentially slow on large inputs!
    """
    def solve(i, j):
        if not i or not j:
            return 0
        if seq1[i - 1] == seq2[j - 1]:
            return 1 + solve(i - 1, j - 1)
        return max(solve(i - 1, j), solve(i, j - 1))

    return solve(len(seq1), len(seq2))


# ============================================================================
# PART 2: MEMOIZATION (TOP-DOWN WITH CACHING)
# ============================================================================

def lcs_memoization(seq1, seq2):
    """
    Find the length of longest common subsequence using memoization.
    
    Memoization caches results of subproblems to avoid redundant calculations.
    This is a top-down approach - starts with original problem and breaks down.
    
    Args:
        seq1 (str): First DNA sequence
        seq2 (str): Second DNA sequence
    
    Returns:
        int: Length of longest common subsequence
    
    Example:
        lcs_memoization("AGGTAB", "GXTXAYB") returns 4 (LCS is "GTAB")
    """
    memo = {}

    def solve(i, j):
        if not i or not j:
            return 0
        if (i, j) not in memo:
            if seq1[i - 1] == seq2[j - 1]:
                memo[i, j] = 1 + solve(i - 1, j - 1)
            else:
                memo[i, j] = max(solve(i - 1, j), solve(i, j - 1))
        return memo[i, j]

    return solve(len(seq1), len(seq2))


# ============================================================================
# PART 3: TABULATION (BOTTOM-UP WITH TABLE)
# ============================================================================

def lcs_tabulation(seq1, seq2):
    """
    Find the length of longest common subsequence using tabulation.
    
    Tabulation builds a table iteratively from base cases up to the solution.
    This is a bottom-up approach - starts with smallest subproblems.
    
    Args:
        seq1 (str): First DNA sequence
        seq2 (str): Second DNA sequence
    
    Returns:
        int: Length of longest common subsequence
    
    Example:
        lcs_tabulation("AGGTAB", "GXTXAYB") returns 4 (LCS is "GTAB")
    """
    table = [[0] * (len(seq2) + 1) for _ in range(len(seq1) + 1)]
    for i, first in enumerate(seq1, 1):
        for j, second in enumerate(seq2, 1):
            if first == second:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])
    return table[-1][-1]


# ============================================================================
# TESTING & TIMING
# ============================================================================

def load_sequence(filename):
    """Load DNA sequence from JSON file."""
    with open(f"sequences/{filename}", "r") as f:
        return json.load(f)


def test_small_cases():
    """Test all implementations on small known cases."""
    print("="*70)
    print("TESTING ON SMALL CASES")
    print("="*70 + "\n")
    
    test_cases = [
        ("AGGTAB", "GXTXAYB", 4),  # LCS: GTAB
        ("ABCDGH", "AEDFHR", 3),   # LCS: ADH
        ("ABC", "AC", 2),           # LCS: AC
        ("", "ABC", 0),             # LCS: empty
    ]
    
    for seq1, seq2, expected in test_cases:
        print(f"Test: '{seq1}' vs '{seq2}'")
        print(f"  Expected LCS length: {expected}")
        
        # Test recursive
        try:
            result = lcs_recursive(seq1, seq2)
            status = "✓ PASS" if result == expected else "✗ FAIL"
            print(f"  Recursive: {result} {status}")
        except Exception as e:
            print(f"  Recursive: ERROR - {str(e)}")
        
        # Test memoization
        try:
            result = lcs_memoization(seq1, seq2)
            status = "✓ PASS" if result == expected else "✗ FAIL"
            print(f"  Memoization: {result} {status}")
        except Exception as e:
            print(f"  Memoization: ERROR - {str(e)}")
        
        # Test tabulation
        try:
            result = lcs_tabulation(seq1, seq2)
            status = "✓ PASS" if result == expected else "✗ FAIL"
            print(f"  Tabulation: {result} {status}")
        except Exception as e:
            print(f"  Tabulation: ERROR - {str(e)}")
        
        print()


def measure(function, a, b):
    start = time.perf_counter()
    length = function(a, b)
    return length, (time.perf_counter() - start) * 1000


def recursive_worker(a, b, output):
    output.put(measure(lcs_recursive, a, b))


def time_recursive():
    # Limit each naive run without counting process startup in the timing.
    results = {}
    for size in (10, 20, 50):
        pair = load_sequence(f"dna_{size}.json")
        output = mp.Queue()
        worker = mp.Process(target=recursive_worker,
                            args=(pair["sequence1"], pair["sequence2"], output))
        worker.start()
        worker.join(5)
        if worker.is_alive():
            worker.terminate()
            worker.join()
            results[size] = "timeout"
            print(size, "recursive timeout after 5 seconds")
        elif worker.exitcode:
            raise RuntimeError("Recursive benchmark failed")
        else:
            results[size] = output.get(timeout=1)
            print(size, "recursive (length, ms)", results[size])
        output.close()
    return results


def compare_all_approaches(recursive=None):
    if recursive is None:
        recursive = time_recursive()
    print("Size | Recursive | Memoization | Tabulation (ms) | LCS")
    for size in (10, 20, 50, 100, 200, 500, 1000):
        pair = load_sequence(f"dna_{size}.json")
        a, b = pair["sequence1"], pair["sequence2"]
        rec = recursive.get(size, "skipped")
        try:
            memo = measure(lcs_memoization, a, b)
        except RecursionError:
            memo = "depth limit"
        tab = measure(lcs_tabulation, a, b)
        row = []
        for result in (rec, memo, tab):
            if isinstance(result, tuple):
                assert result[0] == tab[0], f"Different LCS lengths at {size}"
                row.append(f"{result[1]:.4f}")
            else:
                row.append(result)
        print(size, *row, tab[0], sep=" | ")


if __name__ == "__main__":
    test_small_cases()
    timings = time_recursive()
    compare_all_approaches(timings)
