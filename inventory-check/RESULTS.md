# Comparing the first 47-cube inventories

**Ivaj · AI-assisted checks with OpenAI Codex · 29 December 2026**

For a blind run, start with [the specification](BLIND.md) before opening the programs or [the hash commitments](comparison.txt).

## Which enumeration first?

I would start **through five sizes using the three perpendicular sections**. A team that has already reconstructed the 138 union rows can reuse its own rows. The relaxed specification drops the cross areas, affine bounds, old-area coin test and fresh projection screens. It has at most four unknowns per basis, needs no scale table and admits a short exact implementation. For an exact comparison specifically with the **original** five-size census, instead start with the empty support. That is a separate, worthwhile target.

| Calculation at 47 cubes | Profiles at 2, 3, 4, 5 sizes respectively | Combined | Approx. CPU time for generation |
|---|---|---:|---:|
| [Section-based published generator](../seven-sizes/README.md), all 18 initial sets | 0, 1, 66, 1,102 | 1,169 | 0.16 s |
| [Relaxed comparison](BLIND.md) with the same union inputs | 0, 1, 145, 4,513 | 4,659 | 3.3–3.7 s |
| [Original from-empty census](../forty-seven/AUDIT.md) | 0, 5, 300, 21,637 | 21,942 | 8.3–9.9 s |
| [Earlier second implementation from empty](../forty-seven/independent/README.md) | 0, 5, 300, 21,637 | 21,942 | 16.6–19.1 s |

These are indicative measurements of **our** executables on one Linux x86-64 cloud CPU thread, AMD EPYC 9V74, GCC 14.2, C++17, -O3. The relaxed test used the undefined-behaviour sanitizer, the other generators the signed-overflow sanitizer. Times exclude compilation, reconstructing the initial rows, comparison and placement tests. They are neither estimates of coding time nor guarantees about a different algorithm.

## Compare like with like

* Every one of the 1,169 section-based profiles occurs in the relaxed set. There are 3,490 extra rows. The [numeric tuple hashes](comparison.txt) include the initial unions after dropping the cross-area field. If hashes differ, compare both sorted set differences and locate the first differing number of labels. Comparing only final empty survivor lists cannot validate inventory coverage.
* The 1,169 and 21,942 lists use different necessary tests. Their intersection has 1,168 rows. The section-based row `36 16 2 12 17 10 6 8 6 1 16` is absent from the from-empty list. Running the earlier unit-layer check on this row alone rejects it with no budget hits. Do not require containment between these two inventories.
* The exact from-empty target starts at q = 1 and includes batches of every size through five, even a jump directly from zero to five. Its catalog sizes at two through five labels are 10, 70, 1,715 and 118,959. For every extension, use the old-label remainder rules and witness screens on [pages 2–3 and 6–7](../forty-seven/Manuscript.txt). A future label may already be integral on the prefix grid. Final scale bounds must never be used to discard a prefix. Replicating the precise catalog also requires matching the conservative square-placement budget and the cases where that test is skipped.
* To check elimination separately, generate line and plane count vectors by bounded sums. At every unit layer retain all previously started cubes until their side length expires, then try every compatible layer and charge the count difference to unused stock. Recurse similarly on possible square layers. The [earlier queue checker](../forty-seven/independent/queues.cpp) rejected all 4,659 relaxed profiles in about 45 additional CPU seconds. Its 76 plane-budget events **kept** those planes possible. No cube schedule reached its limit. This is a reuse of the earlier filter. An outside implementation should write its own checks and preserve unresolved cases.
* A five-size inventory alone does not cover the separate [small-grid calculation](../forty-seven/AUDIT.md) with six or more sizes and $Q\le15$ (6,129 candidates).

## After five

1. **Six sizes** uses the same 18 initial sets, including the two uniform sets. The published section-based search took 6.6–6.8 CPU seconds to generate the 26,296 distinct rows. Before solving multiplicities it had 65,196 final states counted by initial support. Its largest output grid was 288. Do not impose 288 as an input bound. The relaxed five-size program here does not compute this list.
2. **Seven and eight** add separate uniform-section reductions to the smaller 40- and 28-piece problems. The 459,583 nonuniform seven-size profiles are a union after deduplication. The 3,238,919 eight-size records retain branch information. See the [stage map](../SOLUTION.md) before choosing a comparison key.
3. **Nine** has 98,708 main family records and 89,089 distinct inventories, using the previous partial nine-size work and the [seven remaining families](../nine-sizes/README.md). Its twelve streams depend on grid and witness tables. **Ten and above** uses 184,365 labelled records, 180,225 distinct stocks and 185,797 requirements. Counting the supplied stock files checks their contents. Rebuilding the domain also requires deriving the supports and all grid branches, including nonnested grids, before applying any schedule. Neither is a good first timing proxy for the through-five check.

## Optional replay after freezing a result

From a full checkout, run the commands below with Bash, GNU coreutils, Python 3.10+ and GCC with its sanitizers. They work offline in temporary directories. The default mode compiles only the relaxed generator and checks the canonical sets against the digest file.

```sh
bash inventory-check/replay.sh
bash inventory-check/replay.sh layers
bash inventory-check/replay.sh bench
```

The `all` mode combines the last two in a single run. The [replay](replay.sh) feeds the repository's 138 input rows to [relaxed.cpp](relaxed.cpp). For a direct comparison after your own implementation is frozen, supply one line per union, formatted as `q 0 a1 n1 ... ar nr` in decreasing side order. The second field is ignored. Replacing it by zero and shuffling all rows gave byte-identical output. Standard output is the sorted set of profiles. The [comparison program](compare.py) checks the row invariants, inclusion and the difference described above. It reads the frozen outputs only after enumeration.

The relaxed implementation was written after inspecting the earlier programs. It shares their mathematical assumptions and uses their union rows in this replay. Agreement here is an internal consistency check. A blind external computation needs its own derivation of the inputs, basis traversal, arithmetic, deduplication and filters. No conclusion about external review follows from these timings or hashes.
