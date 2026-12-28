# A computer-assisted proof of the three-dimensional threshold

**Ivaj** · [Final paper](ten-plus/output/pdf/E769-antipodal.pdf) · [Text](ten-plus/Manuscript.txt) · [Replay](ten-plus/README.md) · [Additional checks](ten-plus/independent-audit/README.md)

**Claim for review.** A cube cannot be partitioned into exactly 47 positive homothetic cubes. Every integer from 48 onwards occurs. Consequently **c(3) = 48**. The proof combines written geometric arguments with exhaustive, integer-based computations. OpenAI Codex assisted with research, implementation, writing and checking. The complete argument has no proof-assistant formalization or claimed human peer review.

## Which question?

In [Erdős, *Remarks on some problems in number theory*, 1974, p. 199, §II](https://users.renyi.hu/~p_erdos/1974-27.pdf#page=3), the allowed pieces are **homothetic** cubes. Their faces are parallel to those of the original cube. The threshold is inclusive and Meier's conjecture concerns dimension three. The statements here allow arbitrary positive real sizes, disjoint interiors, nonmatching faces and arbitrary internal junctions. No recursive cutting assumption is made. The argument makes no claim about freely rotated pieces or the asymptotic growth of c(d).

The constructive upper bound is known. See [Prather, §4](https://arxiv.org/pdf/1910.06206#page=4), [Connor and Marmorino](https://doi.org/10.1007/s00022-018-0424-4) and the discussion of the different accounts of 47 on [page 12 of the first extension](forty-seven/output/pdf/E769-47.pdf#page=12). We do not infer impossibility from those accounts.

## Existence above the gap

* On a 3 by 3 by 3 grid, subdivide three cells into octants to get 48. On a 4 by 4 by 4 grid, merge two opposite corner blocks of eight cells each to get 50.
* The [integer placements](seven-sizes/reference/witnesses.json) give 49, 51 and 54. Subdivide a side-two cube in each of the 45 and 46 examples to get 52 and 53.
* The [cell checker](nine-sizes/independent-audit/constructions.py) verifies exact coverage and disjointness of all seven bases. Replacing any one tile by its eight octants adds seven, so induction covers all larger integers. A single impossibility at 47 therefore suffices for the equality.

## Why the finite searches cover all real sizes

Normalize the exterior side to 1. For a rational-linear functional F on the rational span of 1 and all coordinates with F(1) = 0, the box weight F(a)F(b)c is additive under grid refinement. The cube weights sF(s)² are nonnegative and sum to zero. Such functionals separate every irrational side from the rational line, so all sides are rational. Generic straight lines through face interiors give endpoint coordinates as sums of sides. Write Q for the least integral outer side obtained by scaling and r for the number of different side lengths. The gcd of Q and all scaled sides is 1.

Each generic section has cost equal to the sum of reciprocal sides of its squares in unit coordinates. Its mean is the number of cubes. Choose one inexpensive plane in each direction. The catalog of 17 square inventories and their possible intersections gives [138 lower bounds on the stock in 18 families](seven-sizes/reference/tri.txt). These families may overlap. A directed coordinate path can switch lines at matching coordinate levels. The [rank correction](rank-correction/README.md) explains why one cannot assume full rank of straight-line counts.

## Dependency map for impossibility

Each row records what that stage supplies. Statements of open cases in older papers describe the status at that stage. The three-size calculation is an overlapping check, since the five-size enumeration starts from one size.

| Stage and sources | Contribution to the argument | Independent checks or boundary |
|---|---|---|
| [Through three sizes](three-sizes/README.md) and [rank correction](rank-correction/README.md) | Exclude 47 with at most three sizes, including placements with deficient line rank. | The [separate enumerator](three-sizes/independent/README.md) and corrected geometry replace the original full-line-rank claim. |
| [Through five sizes](forty-seven/README.md) | Enumerate 21,942 profiles, dispose of the 244 last-stage records and separately exclude every primitive grid through 15 regardless of r. | [Alternate catalogs and layers](forty-seven/independent/README.md). This stage supplies the small-grid bound used later. |
| [Six and seven](seven-sizes/README.md) | The six-size list has 26,296 profiles. Seven sizes require 459,583 nonuniform records and separate reductions of uniform sections. The auxiliary 40- and 28-piece problems also supply the uniform branches at eight sizes. | [Inventory and filter checks](seven-sizes/independent-audit/README.md). A single uniform section need not force a uniform triple. |
| [Eight](eight-sizes/README.md) | The 3,238,919 records for eight sizes reduce to 411 distinct profiles for the second route. Both routes exclude the residual cases. Separate uniform reductions, a first part of nine sizes, and a [299-scale bound](eight-sizes/reference/strong.txt) feed the next stage. | [Separate checks](eight-sizes/independent-audit/README.md). The nine-size families left for the next paper are 3, 4, 8, 9, 14, 15 and 18. |
| [Nine](nine-sizes/README.md) | The complementary calculation takes 98,708 profiles to 31,635, then nine, then zero. The higher-order projection calculation, including small-grid checks, leaves [46 possible scales and 616 pairs](nine-sizes/reference/remaining-high.txt) with 10 ≤ r ≤ 28 and 27 ≤ Q ≤ 512. | [Lifts, duration bounds, family coverage and alternate enumeration](nine-sizes/independent-audit/README.md). The stored supplementary mixed list is unnecessary for exhaustiveness. |
| [Ten or more](ten-plus/README.md) | The two descents leave 37 scales and 393 pairs, then 24 and 227. Multi-grid support, volume and section tests discharge every last case. | [Second calculations](ten-plus/independent-audit/README.md) share the geometric lemmas and predecessor inputs. The new inventory generation has one primary implementation for most rows. |

## Where the last reduction could lose a case

1. **Compression.** Three uniform half sections permit successive slab deletions of four, two and one cubes. The separated odd octet has its own proof in [the nine-size paper, §§3–4](nine-sizes/output/pdf/E769-projections.pdf#page=4). Both reduce K by seven, halve Q and lose at most one label. The recursion covers 47, 40, 33, 26, 19 and 12. A second compression at 40 allows at most seven labels there, too few to reach ten at 47. The code checks the tighter per-family upper bounds used at 40.
2. **Active pieces and opposite planes.** In the uncompressed case each divisor d > 1 of Q leaves at least 16 sides indivisible by d. Generic lines have active length divisible by d. The active union can have gaps. Its largest projection length times a cheapest reciprocal section cost is at most the active count. Duration and multiplicity inequalities improve the count and volume bounds. For three to five half cubes the proof intersects opposite pairs on two axes. For six it samples four sections on one axis. These are necessary conditions, with overlaps allowed.
3. **Incomparable grids.** A mandatory large side can be active on a grid that does not contain the starting grid. The final code permits all existing sides there. Of 13,511 corrected rows, 9,643 are in a frozen first batch. Among the 3,868 additions, 3,809 already violate separation of the two largest cubes. A complete 60-row pass covers the other 59 and one earlier deferral. An additional volume-based calculation checks those 60 rows.
4. **Layer schedules.** The primary traversal emits 184,365 distinct records including family labels, corresponding to 180,225 unlabelled stocks. A stock may impose several positioned requirements. Every one of the 185,797 distinct requirements fails. The two hardest records share a stock at Q = 96, with family numbers 4 and 18. They are checked both with and without schedule memoization. A separate implementation also rejects them with both caches disabled.
5. **Limits.** A stopped inventory traversal leaves its entire input outstanding. An inconclusive planar test admits the section. A stopped schedule passes its record on for retry. A rejected necessary condition rules out a dissection, whereas passing one would only leave a candidate. See the [ledger](ten-plus/reference/ledger.log) and [119 stream hashes](ten-plus/reference/trace.tsv).

## Reproduction from the repository root

Use a complete checkout on little-endian x86-64 Linux, GNU C++20 with 128-bit integers, Python 3.10 or later with assertions enabled, Bash, GNU coreutils, awk, tar, gzip and xz. Follow each stage's linked README for its tool versions, optional checks and working space. No network access is required after cloning.

```bash
sha256sum --quiet -c SHA256SUMS
bash ten-plus/run.sh check
bash rank-correction/replay.sh
bash forty-seven/run.sh audit
bash seven-sizes/run.sh all
bash eight-sizes/run.sh all
bash nine-sizes/run.sh nine
bash ten-plus/run.sh full
bash ten-plus/run.sh audit-all
```

The quick check inspects saved evidence, verifies the pinned inputs and reconstructs the seven positive examples. The remaining commands include lengthy enumerations. The older three-size Lean check is optional and uses native evaluation. The ten-and-up argument relies on written mathematics and executable searches. Its audit log records which checks were rerun and which computations are shared.
