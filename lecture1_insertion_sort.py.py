import random
import time


def insertion_sort(a):
    
    a = a[:]
    comps = shifts = 0
    for j in range(1, len(a)):
        key = a[j]
        i = j - 1
        while i >= 0:
            comps += 1
            if a[i] > key:
                a[i + 1] = a[i]
                shifts += 1
                i -= 1
            else:
                break
        a[i + 1] = key
    return a, comps, shifts


def merge_sort(a):
    if len(a) <= 1:
        return a[:]
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def make_input(kind, n):
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    return random.sample(range(n * 10), n)


def timeit(f, a, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter()
        f(a)
        best = min(best, time.perf_counter() - t)
    return best


def numerical_problem():
    print("=== Numerical problem ===")
    for arr in ([4, 3, 2, 1], [1, 2, 3, 4]):
        _, c, s = insertion_sort(arr)
        print(f"{arr}: comparisons = {c}, shifts = {s}")
    # scaling: quadratic -> 3x size = 9x time
    print(f"n=1000 -> 2 ms, n=3000 -> about {2 * 9} ms (quadratic growth)\n")


def experiment(sizes=(100, 500, 1000, 2000, 3000, 4000, 5000)):
    kinds = ["sorted", "reverse", "random"]
    results = {k: [] for k in kinds}
    merge_res = []
    print("=== Experiment (seconds) ===")
    print(f"{'n':>6} | {'sorted':>9} {'reverse':>9} {'random':>9} | {'merge(rand)':>11}"
          f" | comps(rev) shifts(rev)")
    for n in sizes:
        row = []
        for k in kinds:
            a = make_input(k, n)
            t = timeit(insertion_sort, a, repeat=1 if n > 2000 else 3)
            results[k].append(t)
            row.append(t)
        a = make_input("random", n)
        tm = timeit(merge_sort, a)
        merge_res.append(tm)
        _, c, s = insertion_sort(make_input("reverse", n))
        print(f"{n:>6} | {row[0]:>9.5f} {row[1]:>9.5f} {row[2]:>9.5f} | {tm:>11.5f}"
              f" | {c:>10} {s:>10}")
    return sizes, results, merge_res


def plot(sizes, results, merge_res):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed - skipping plot")
        return
    n = list(sizes)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))

    # measured curves
    for k, ts in results.items():
        ax[0].plot(n, ts, marker="o", label=f"insertion ({k})")
    ax[0].plot(n, merge_res, marker="s", linestyle="--", label="merge (random)")
    ax[0].set(title="Running time vs n", xlabel="n", ylabel="seconds")
    ax[0].legend(); ax[0].grid(alpha=.3)

    # compare with theoretical curves, scaled to match the last point
    rev, srt = results["reverse"], results["sorted"]
    ax[1].plot(n, rev, "o-", label="reverse (measured)")
    ax[1].plot(n, [rev[-1] * (x / n[-1]) ** 2 for x in n], "k--", label="c·n²")
    ax[1].plot(n, srt, "o-", label="sorted (measured)")
    ax[1].plot(n, [srt[-1] * (x / n[-1]) for x in n], "g--", label="c·n")
    ax[1].set(title="Fit against O(n) and O(n²)", xlabel="n", ylabel="seconds")
    ax[1].legend(); ax[1].grid(alpha=.3)

    plt.tight_layout()
    plt.savefig("insertion_sort_plot.png", dpi=150)
    print("saved insertion_sort_plot.png")


if __name__ == "__main__":
    random.seed(1)
    numerical_problem()
    sizes, results, merge_res = experiment()
    plot(sizes, results, merge_res)
    print("""
Findings:
- sorted input   : ~n-1 comparisons, 0 shifts   -> linear, Omega(n)
- reverse input  : n(n-1)/2 comparisons+shifts  -> quadratic, O(n^2)
- random input   : about half of the worst case -> still O(n^2)
- merge sort is O(n log n) and wins on big n; insertion sort needs O(1) extra memory
  and is fastest on tiny or nearly sorted inputs.""")
