# Erdős #769 · Forty-seven cubes need at least eight sizes

**Ivaj · 28 December 2026** · [Paper, 20 pages](output/pdf/E769-seven.pdf) · [Text](Manuscript.txt) · [Separate checks](independent-audit/README.md) · [SHA-256](SHA256SUMS)

## Result and limits

Consider a dissection of a cube into exactly 47 positive homothetic cubes with disjoint interiors. The tiles may have arbitrary real sides and arbitrary internal alignments. The argument on page 2 makes the sides rational relative to the outer side. Let Q be the least positive integer outer side in a rescaling with integer tile sizes.

**Computer-assisted partial result.** At least eight distinct side lengths are necessary. Together with the [previous small-grid exclusion](../forty-seven), the bounds are

- **16 ≤ Q ≤ 4,792,320** for every such dissection. Every prime factor of Q is at most 210.
- **16 ≤ Q ≤ 1,296** for exactly eight lengths. A triple of uniform generic sections, one normal to each axis, is impossible in this case. A single uniform section is not excluded by that argument.

The existence of a dissection with eight or more lengths remains open here. The [coordinates](reference/witnesses.json) realize 45, 46 and one base in every residue class modulo seven. Subdivision into eight equal cubes then realizes every count from 48. An unrestricted exclusion at 47 would give c(3) = 48. A construction at 47 would imply c(3) ≤ 45, with equality depending on the impossibility of 44.

### What was counted

| Domain | Candidate profiles | Reason for the test |
|---|---:|---|
| 47 cubes, six lengths | 26,296 | All 18 initial length sets, 60 output scales between 11 and 288 |
| 47 cubes, seven lengths | 459,583 | Union over 16 nonuniform initial sets, before reducing 30,395 seven-half profiles |
| 40 cubes, six lengths | 5,191 | Deleting three uniform half-size sections from the seven-length case |
| 28 cubes, six or seven lengths | 74 + 495 | Third-size cubes may or may not remain after deletion |
| 40 cubes, seven lengths | 105,515 | Additional half-size reduction at eight lengths |
| 28 cubes, eight lengths | 2,974 | Additional third-size reduction at eight lengths |

A profile gives a grid, sizes and multiplicities. These counts depend on the necessary tests before the placement filters. They count arithmetic candidates. The 108,489 additional profiles in the last two rows concern smaller problems. There is no exhaustive list here for 47 cubes with eight lengths. The quarter-size case reduces to ten cubes and fails geometrically on page 17.

The six- and seven-length exclusions allow every primitive scale. The 694 scales from the old prefilter in 16–1,620 give a regression test only. The proof uses the pooled directed paths of two planar coordinate graphs. Straight-line count vectors may have deficient rank, as explained in the [earlier correction](../rank-correction). The three uniform reductions at seven sizes use complete smaller searches, including their uniform initial sets. They do not follow from the previous five-size exclusion alone.

## Replay

From the repository’s `seven-sizes` directory, use Bash on Linux, GNU core utilities, awk, Python 3.10 or later and a C++17 compiler with 128-bit integer support. The reference environment used g++ 14.2 and Python 3.12. All stages run locally and serially, with assertions enabled. Use a new directory as the optional second argument. The default destination is a fresh temporary directory. The programs require no network connection.

```bash
bash run.sh check
SANITIZE=1 bash run.sh all
bash independent-audit/replay.sh
```

- **check** takes a few seconds. It checks hashes, arithmetic, counts, membership of the last-stage lists, positive geometries, the two scale calculations and the regression. It cannot certify completeness of the generated lists or rejection of every entry by itself.
- **six** runs the square and triple enumeration, controls, 47 pieces with 2 through 6 lengths, the 28/6, 28/7 and 40/6 auxiliary problems, the earlier scale regression and two alternative determinant calculations.
- **all** adds the three nonuniform seven-length groups, the filters, the unrestricted scale refinement, the remaining 28/8 and 40/7 problems and the eight-length scale proof. Allow tens of minutes on a single core, with roughly 1 GiB of available memory and 150 MiB of free space. Work files are kept. Execution time depends on hardware and compiler.
- Set `SANITIZE=1` for signed-integer-overflow instrumentation and `ALT=0` to skip the alternative eliminations. Toolchain differences can change diagnostics or traversal order. A mismatch should be investigated. Search limits apply to individual necessary-condition tests. A limit hit always preserves the branch for later tests.
- `sha256sum -c SHA256SUMS` checks the distribution including the paper. Do this before rebuilding the PDF, since a different renderer can change the PDF bytes.

## Specification for another implementation

The input is a pair (K,r) of integers, giving the number of pieces and exact number of distinct lengths. The tested pairs are those on pages 12 and 17, together with the three nonuniform groups for (47,7). A single length for 47 pieces fails by volume. Start from the mathematical enumeration on pages 2–9, without any preassigned limit on the grid. The following file formats are UTF-8 text with space-separated decimal integers and one record per line.

1. `fullnet.txt` has the primitive grid q followed by the sides of all the squares in descending order, with repeats. Enumerate ordered graphs with the degree tests of page 3. The downward cost is the sum of floor(100000 q/s) over all squares and must be at most 4,700,000. The resulting 17 rows have 15 distinct supports.
2. `tri.txt` has q, the minimum cross area in units of 1/q², then side and count pairs in descending order. Enumerate all triples, shared rows and common squares of page 4. The 138 rows group into 18 initial length sets in lexicographic order on (q, descending sides). Indices start at 1. This order matters for matching the seven-length file groups.
3. For each initial set, maintain a dictionary by number of known labels. A key contains the least grid and the sorted sides. A value gives componentwise lower counts, with the initial entries replaced as needed by a compatible row of `tri.txt`. Start at the initial set. Generate each possible batch size and the complete path bases on pages 6–9, using any increasing order of the rows with a shortest row first. Solve the systems over the rationals. A path may change lines. The rank proof applies to all complete directed paths from both planar graphs together. It makes no claim that the straight-line count vectors span.
4. In old grid units the right sides are all positive remainders after subtracting one initial side and a sum of at most K−1 old sides with repetition. The area fill is a bounded sum of old squared sides, at most min(47, floor(q/s)²) copies of each. The single-label lower bound is the square of the grid factor. Other new lower counts are one. It is safe to keep more states. Deduplicate after merging lower counts by minima. The `g*.log` field `j=count/maximum` records state count and maximum grid by initial set before the volume equation.
5. The final profiles are rows `Q s1 n1 ... sr nr`, with strictly decreasing positive sides, positive counts summing to K, gcd(Q,s1,...,sr) = 1 and sum ni si³ = Q³. Lists are sorted and duplicate-free within each file. `sK-r.txt` gives the inputs for a case. In the 47/7 branch use `s7a.txt`, `s7b.txt` and `s7c.txt` for initial sets 3–5, 6–11 and 12–18. The two uniform sets reduce to the smaller problems by page 5.
6. Apply `order.py` to the three groups. It checks 459,583 different profiles after merging. Seven halves reduce 30,395 of these to the 40/6 case. The first screen eliminates 145,015 more. The hashes of both sorted intermediate lists are in `intermediate.sha256`. The remaining 284,173 are divided by grid only to schedule the checks. The safety assertions on grid sizes abort on out-of-range values. They never drop a row.
7. For each remaining profile try every compatible initial label mask. Seven halves allow the single half-size mask. The line and layer lists, means, congruences, schedules and square search are on pages 10–11. The output is the set of profiles left possible. A nonempty output requires more work. It does not certify a tiling.

The exact reference replay matches the lists. An independent implementation with different safe relaxations may generate extra profiles. It must handle any extras and explain any omissions. A proof by a different complete superset is also possible.

## Rejection evidence

- The values in `filter*.log` and `q*.log` are the maximum stage reached across masks, aggregated by length count and level. The preliminary screen uses level 3 for profiles passed on to the full test.
- Files `remK-r.txt`, `rem724.txt` and `r32.txt` through `rhigh.txt` list the profiles reaching the final schedule or passing it. Replaying a filter yields the unresolved profiles on standard output and counts on standard error. All terminal unresolved lists are empty. `left47-5.txt` is the one intermediate exception, rechecked with larger budgets by the deep build.
- The ordinary filter uses square schedules before the skyline search. The LOWER_BOARDS build reverses that order and tests each individual planar line mean. It is used for all smaller problems and for the first 47/7 range. The SCREEN build limits the line-mean tests to subsets of at most two labels and stops there. The DEEP build increases budgets as on page 11. Skyline subset tests apply only to boards through 64 and skip target length 64. Empty or exhausted branches are distinguished by the code. Memoized planar results use the board, occupied sides, counts and their initial-label flags.
- The stock and position key for a schedule encodes time using 48 times the position plus the first unused count. Each unused count is at most 47. Residue bit sets use unsigned 64-bit masks. The tested sums are at most 47. Larger values cannot decrease.
- The [audit scripts](independent-audit/README.md) provide an additional check of the exclusions using different filters, and of the exceptional eighth-length bound by solving congruences directly. Their inputs include the original whole-square and generated profile lists. They share the written geometric reduction.

## Other calculations and controls

- `tree.py` gives the elementary bound 8,878,080. `laplacian.py` and `independent.cpp` obtain the smaller grid factors on page 15 by different multigraph and determinant enumerations.
- `bound8.py` gives the preliminary 2,736 bound. `basis.cpp` checks last batches for the exceptional initial set by determinant enumeration, area congruences and line tests. `refine.py` combines the table with every applicable prefix from the generator logs to obtain 1,296. No exhaustive search of all eight-length profiles has been performed. The pending family has at most six half-size and at most 24 third-size cubes, and at least one of the three selected sections must be nonuniform.
- `controls.py` writes `witnesses.json`, mapping a count to [grid, cubes], each cube given by [x,y,z,side] at its lower corner. Pairwise separation, bounds and total volume certify coverage. The controls include the seven residue bases on page 1, a 43-piece six-length example, a 50-piece seven-length example, staggered uniform deletion and three invalid geometries.
- During development an exploratory volume recursion subtracted reserved volume twice. The count and volume checks exposed it. The final recursion passes the full remaining volume and uses the reserved volume only for bounds. All saved profiles have been checked again in Python. The alternative MINORS builds vary the underlying linear algebra, while sharing other generation code.
- The three `catalog*.txt` files come from the earlier repository at revision [2c7d2863cf0b6552535a0033fd2029f742d82171](https://github.com/Ivaj1/erdos-769-cube-dissection/tree/2c7d2863cf0b6552535a0033fd2029f742d82171/forty-seven). `scale.py` checks their individual hashes and rebuilds the optional 694-scale regression from only catalogs 2–4. The five-label catalog of that revision has terminal pruning and is unsuitable for prefixes. The new enumeration uses none of the earlier catalogs.

## Sources and attribution

The [original question](https://users.renyi.hu/~p_erdos/1974-27.pdf#page=3) uses homothetic subcubes and the inclusive threshold. [Prather, §4](https://arxiv.org/pdf/1910.06206#page=4) and [MathWorld](https://mathworld.wolfram.com/HadwigerProblem.html) report 47 as a largest gap. The proof here is restricted to the cases specified above and does not rely on an unrestricted exclusion. See page 20 for additional references. The [five-length paper](../forty-seven) records its own geometric and computational checks.

Ivaj used OpenAI Codex for mathematical development, implementation, writing, and a separate computational review. The new results combine written arguments with finite computations. There is no new Lean certification or claim of human peer review. The accompanying PDF can be rendered with `python3 render.py` using ReportLab and DejaVu Sans and Serif. The mathematical computations require only the standard Python library and the tools above.
