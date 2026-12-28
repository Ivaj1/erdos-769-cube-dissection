# Erdős #769 · Can a cube be cut into 47 cubes?

**Ivaj · 28 December 2026** · [Paper, 13 pages](output/pdf/E769-47.pdf) · [Text](Manuscript.txt) · [Specification](AUDIT.md) · [Separate implementation and audit](independent/README.md) · [Hashes](SHA256SUMS)

**Partial result.** Consider any finite partition of a cube into exactly 47 homothetic cubes of positive real side lengths with disjoint interiors. The number of distinct side lengths must be at least six. After making the outer side 1, write Q for the least positive integer making all sides integral upon rescaling. Then

- **16 ≤ Q ≤ 407,347,200** in every such partition.
- **16 ≤ Q ≤ 1,620** if exactly six lengths occur.
- For any number r of lengths, Q ≤ 3 · 6^(r−1).

The small-board search ends at Q = 15. The upper bounds come from proofs, including finite prefix calculations for six lengths. The full remaining interval has not been searched. A separate exclusion applies at every scale to the recursive family on page 11, generated from cubes by full cuts and five-block pinwheels. General dissections need not have this structure.

### What follows for c(3)

[Erdős, 1974, p. 199, §II](https://users.renyi.hu/~p_erdos/1974-27.pdf#page=3) gives the inclusive definition of the threshold and attributes the conjecture c(3) = 48 to Meier. Our [coordinate witnesses](reference/witnesses.json) cover 45, 46 and the seven bases 49, 1, 51, 38, 39, 54 in residue order modulo seven. Replacing a cube by eight smaller cubes increases the count by seven. The largest base minus seven is 47, so every count from 48 is covered. This recovers the known constructive upper bound.

An unrestricted exclusion at 47 would imply c(3) = 48. A construction at 47 would imply c(3) ≤ 45. Equality at 45 would then require excluding 44. Neither branch is established here. See [page 12](output/pdf/E769-47.pdf#page=12) for the distinction between the reports of a largest gap of 47 and the proof supplied here.

### Computation and scope

| Search domain | Necessary profiles tested | At the last main schedule | Remaining |
|---|---:|---:|---:|
| At most five sizes, every scale | 21,942 | 244 | 0 |
| At least six sizes, primitive Q ≤ 15 | 6,129 | 289 | 0 |

A profile records Q and the pairs of side and multiplicity. Candidate counts depend on the necessary tests. They count arithmetic possibilities and carry no claim of realizability. The written reduction explains why a genuine tiling would appear and survive. The scripts reject every candidate in the two domains. They retain cases whenever an optional search reaches its visit limit.

The [previous correction](https://github.com/Ivaj1/erdos-769-cube-dissection/tree/5d8d2e60375cd5bffa122ab852eb1de4b328c31d) distinguished directed paths from straight lines. This proof uses all directed paths in a selected square section. No rank condition is imposed on the straight lines. The earlier review of the two lower bounds and discussion of three sizes do not cover the claims in this folder.

### Reproduce offline

Use Linux with Bash, GNU core utilities and sed, g++ with C++17 and 128-bit integer support, and Python 3.10+ without optimization. Keep assertions enabled. From the repository root run

```sh
cd forty-seven
sha256sum --quiet -c SHA256SUMS
bash run.sh audit
bash independent/replay.sh
```

Both commands build and run in fresh temporary directories and remove those directories on exit. Set TMPDIR to an absolute, writable, executable directory if necessary. The replay used g++ 14.2 and Python 3.12.14, with signed-overflow checks enabled. No network, external solver, Lean toolchain or data download is required. Rebuilding the PDF separately with `python3 render.py` requires ReportLab and DejaVu Sans and Serif fonts. The archived rendering used ReportLab 4.4.9.

The first script compares catalog files, inventories, rejection counts, final-stage lists, positive and negative controls and scale computations with the reference data. It requires empty survivor files. With no argument it skips the alternative linear solver and looser four-size check. The `audit` argument runs both. The second script builds all catalogs and inventories anew, checks set equality, tests layers using a different recurrence, checks the positive placements cell by cell, exercises the contracted graphs and compares all normalized box triples at every cost. See [recorded output](independent/replay.log).

## Files and trust boundary

| File | Purpose |
| --- | --- |
| generate.cpp | Prefix induction, integer row solves, section tests and 47-piece volume inventories. MINORS selects the cofactor solver. |
| eliminate.cpp | Residues, layer means and expiry schedules. SMALL adds a bounded 2D tiling test and a geometry-independent cache. |
| calendar.cpp | Calendar replay of the 244 last-stage cases, with unit increments and no exhaustion limit. |
| inventory.cpp, slices.py | A looser direct Cramer enumeration through four sizes, followed by a Python scheduling calculation. |
| bound.py, six.py | Tree and weighted determinant bounds. The latter reads only prefix catalogs with 2, 3 and 4 labels. |
| small.py, regression.py | Direct small-board inventories and parity replay. |
| blocks.cpp | Exact closure at each cost through 47 for two recursive construction rules. |
| controls.py, defect.py | Coordinates for attainable counts, rejection of malformed examples and the reviewers’ rank counterexample. |
| reference/ | Text data from the checked run, including the 21,942 and 6,129 profile lists, final-stage subsets, witnesses and totals. |
| SHA256SUMS | Byte-level integrity of the supplied sources, paper and reference outputs. |

### Attribution and limits

Ivaj, with assistance from OpenAI Codex in mathematical development, implementation, writing and separate computational review. The [audit](independent/README.md) distinguishes the shared specification from the separate implementations. These checks do not formalize the geometric argument in Lean. No human peer review is claimed.

The construction search follows the full-cut and pinwheel approach described by [Josepho](https://github.com/josepho-erdos/erdos-769-c4/blob/main/WRITEUP.md). See the [paper](output/pdf/E769-47.pdf#page=12) for the original problem, Prather, Connor and Marmorino, Hudelson and other references. These results leave the general growth question and unrestricted count 47 beyond their scope.
