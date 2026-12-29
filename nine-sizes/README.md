# Erdős #769 · Forty-seven cubes require at least ten sizes

**Ivaj · 28 December 2026** · [Paper, 26 pages](output/pdf/E769-projections.pdf) · [Source text](Manuscript.txt) · [Scale table](reference/remaining-high.txt) · [Additional checks](independent-audit/README.md) · [SHA-256](SHA256SUMS)

## Clarification to §18, page 19 · 29 December 2026

In the [original paragraph](https://github.com/Ivaj1/erdos-769-cube-dissection/blob/4f4565859d1b8fc33e2d70772e3c6db16c37f970/nine-sizes/Manuscript.txt#L234), the estimate using one largest cube and 46 smaller ones missed repeated maxima. The [revised page](output/pdf/E769-projections.pdf#page=19) proves $Q<9B$ for the second **distinct** size B with any multiplicity of the maximum. See also [seven sizes, §9](../seven-sizes/Manuscript.txt#L121) and [eight sizes, §15](../eight-sizes/Manuscript.txt#L188). We thank the readers who pointed this out. The [count solver](split.cpp#L1040) already tests the second distinct size after the list is complete. No search code, data or totals changed.

For a separate recomputation from the three-section inventories, see the [blind specification](../inventory-check/BLIND.md). The partial result below describes the scope of this paper. The [subsequent synthesis](../SOLUTION.md) covers the remaining cases.

## Partial result

Suppose a cube is tiled by exactly 47 smaller, positive, axis-parallel cubes with disjoint interiors. Real lengths and internal T-junctions are allowed. Write **r** for the number of different side lengths and **Q** for the least integral outer side after rescaling to integral tile sides. Page 2 explains the reduction to this grid.

**Exactly nine sizes are excluded.** Together with the [previous exclusions through eight](../eight-sizes), any example must satisfy **10 ≤ r ≤ 28**. The [46-row table](reference/remaining-high.txt) gives Q in its first column and an upper bound on r in its second. These necessary conditions leave **616 pairs** with 27 ≤ Q ≤ 512. For r = 28 the four remaining Q values are 90, 96, 108 and 120. Feasibility is unknown. This work leaves the unrestricted question at 47 open.

Every count from 48 is attainable by [constructions for 48 through 54](independent-audit/constructions.py) followed by repeated octant subdivision. Thus an unrestricted exclusion of 47 would prove c(3) = 48. The positive constructions alone give no exclusion.

## Evidence

The main enumeration covers the seven remaining families 3, 4, 8, 9, 14, 15 and 18 at nine sizes from [revision 692a343](https://github.com/Ivaj1/erdos-769-cube-dissection/tree/692a343843dc1614c519565931f59b435576401e/eight-sizes). Families 4 and 8 split by the actual number of halves. The [coverage check](reference/coverage.log) accounts for 752 starting calls and 8,163,838 paths before seed deduplication. On each possible final grid the generator takes nonintegral witnesses until the grid is reached, then tries the missing integral lengths and multiplicities. The argument for coverage is on pages 18–19.

| Calculation | Input records | First pass | Second pass | Third pass |
|---|---:|---:|---:|---:|
| [Main enumeration, 12 streams](reference/pure.tsv) | 98,708 | 31,635 | 9 | 0 |
| [Higher orders on Q = 20, 21, 22, 24](reference/q24.log) | 5,714 | 4,542 | 1 | 0 |
| [Supplementary schedules, 53 stored streams](reference/mixed.tsv) | 224,596 | 57,770 | 17 | 0 |

- The first row counts family records. The main streams contain **89,089 distinct inventories** after merging across families. The [nine late profiles](reference/late-unique.txt) have grids 24 and 32. Two further checks use the older general filter and the alternative implementation from the preceding audit.
- The scale recurrence first gives [65 rows](reference/integrated.txt), including 50 with upper bound at least ten. On the four smallest such grids 5,268 inventories survive the projection filters. Of these, 23 have only uniform support and are excluded by the slab argument on page 26. The second row counts all compatible nonuniform family assignments for the others.
- The third row starts **after** inventory filtering. The [difference check](reference/complement.log) also tests all 2,983 main records absent from the corresponding supplementary family. Together they cover the main list. The historical mixed-section generator was not regenerated or used as a proof of exhaustiveness. Both routes share the same scheduler.

## Reproduce

Use a full checkout containing the sibling directories `seven-sizes` and `eight-sizes`. The scripts verify their inputs against the pinned manifests. Use little-endian x86-64 Linux, GNU C++20, Bash, GNU coreutils, awk, gzip and Python 3.10 or later. Keep assertions enabled. Each invocation creates a new scratch directory under `TMPDIR` if set and prints its path. No network access or external solver is needed after cloning.

From this directory, the complete primary replay is

```bash
sha256sum --quiet -c SHA256SUMS
bash run.sh nine
```

Choose any of the following additional checks independently.

| Command | Scope |
|---|---|
| `bash run.sh scale` | Check prior inputs, corrected cache keys, projections, duration cones, bounds and controls. |
| `bash run.sh low` | Add the four small-grid exclusions. |
| `bash run.sh schedules` | Check the 12 stored main lists and their three schedule stages, including the two further terminal tests. |
| `bash run.sh mixed-schedules` | Check the 53 supplied post-filter lists, compare the family differences and repeat the terminal tests. |
| `bash independent-audit/replay.sh short` | Check constructions, support domains, stock recurrence, cone rays, bounded lifts, unit ticks and all four small inventories. |
| `bash independent-audit/replay.sh full` | Also regenerate all twelve main lists with a second implementation and compare every byte. |

The primary `nine` mode includes `scale`, `low`, full regeneration and terminal checks. The older exclusions are inputs. Follow the [eight-size](../eight-sizes/README.md) and [seven-size](../seven-sizes/README.md) instructions to reconstruct those stages. The manual geometry, coverage reasoning and code review are part of the argument. This extension has no new Lean formalization.

Each main record in `streams/p*.gz` contains 19 little-endian unsigned 16-bit integers, first Q and then nine descending side and count pairs. Each count is positive. Both TSV manifests record stage counts and SHA-256 hashes of the **uncompressed** streams. Search allowances are (300, 45), (20000, 200) and (350000, 900) for schedule and planar visits. An exhausted budget preserves the possibility. The separate [audit notes](independent-audit/README.md) describe numeric limits, retained cases, controls and shared dependencies.

To render the paper, install ReportLab and DejaVu Sans and Serif and run `python3 render.py` in a disposable copy. Font or renderer versions can change the PDF bytes. The paper gives references on page 25. For background see the [original question](https://users.renyi.hu/~p_erdos/1974-27.pdf#page=3), the [problem page](https://erdosproblemaday.com/problem/769) and the [correction distinguishing paths from lines](../rank-correction).

**Attribution.** Ivaj used OpenAI Codex for the mathematical arguments, programming, writing and separate computational checks. No human peer review is claimed.
