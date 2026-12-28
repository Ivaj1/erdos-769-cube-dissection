# Erdős #769 · Forty-seven cubes require at least nine side lengths

**Ivaj · 28 December 2026** · [Paper, 27 pages](output/pdf/E769-eight.pdf) · [Source text](Manuscript.txt) · [Additional checks](independent-audit/README.md) · [SHA-256](SHA256SUMS)

## Scope

Consider a partition of a cube into exactly 47 smaller, positive, axis-parallel cubes with disjoint interiors. Arbitrary real lengths and internal junctions are allowed. The argument on page 2 gives rational lengths relative to the outer side. Write Q for the least integer outer side after rescaling to integral tile sides and r for the number of distinct tile sides.

**Computer-assisted partial result.** Exactly eight sizes are impossible. Combined with the [exclusion through seven](../seven-sizes) and the [small-grid exclusion](../forty-seven), the bounds for any such dissection are

- **9 ≤ r ≤ 36** and **16 ≤ Q ≤ 7,560**. The [unrestricted scale calculation](reference/strong.txt) gives a necessary list of 299 integers. Of these, 287 are at least 16.
- **If r = 9**, the [remaining initial families](reference/remaining.txt) are 3, 4, 8, 9, 14, 15 and 18. The union of their overlapping lists has 110 entries, including 102 with **16 ≤ Q ≤ 1,008**. The table on page 26 gives the seven supports. Membership alone implies no construction.

Existence at 47 remains open here, including the seven families at nine lengths and the range 10–36. The [earlier witnesses](../seven-sizes/reference/witnesses.json) give 45, 46 and a starting count in every residue class modulo seven. Repeated octant subdivision realizes every count from 48. An unrestricted exclusion of 47 would give c(3) = 48. A construction at 47 would imply c(3) ≤ 45.

## Counts and checks

| Pieces and sizes | Initial supports tested by the positioned schedule | Generated records | First pass survivors | Second pass survivors |
|---|---|---:|---:|---:|
| 47 and 8 | All 16 nonuniform | 3,238,919 | 400,586 | 441 |
| 40 and 8 | All 16 nonuniform | 265,587 | 17,166 | 1 |
| 47 and 9 | 5, 6, 7, 10, 11, 12, 13, 16, 17 | 1,263,173 | 22,583 | 0 |

Within a family the records are distinct arithmetic profiles. The same profile can occur in different families. For 47/8 the 441 survivors give [411 distinct profiles](reference/before.txt). A third pass leaves six records representing [five distinct profiles](reference/terminal.txt), all rejected by the general filter. The [alternative layer program](alternative.cpp) separately takes all 411 through two passes, leaving 392 and then zero. For 40/8 the general and alternative filters both reject the single residual profile. [Census and stream digests](reference/census.txt) cover all 41 runs.

Three uniform sections, one per direction, require separate reductions. For 47/8 the earlier 40/7 and 28/7–8 exclusions suffice. For 47/9 we also use 28/9, 40/8 and its reductions. The auxiliary text inventories contain [726 profiles at 28/9](reference/aux28.txt), [1,003 at 33/7](reference/aux33.txt) and [1,207 in the thirds branch of 40/8](reference/forty/thirds.txt). All fail the general filter. A single uniform section does not entail three uniform sections.

The [audit](independent-audit/README.md) explains a correction to the schedule cache, the additional enumeration of all reflected configurations, the scale checks, and what remains shared with the main generator. The geometric lemmas and their correspondence to the algorithms are written mathematics. Ivaj used OpenAI Codex for the research, implementation, writing and a separate computational audit. There is no new Lean formalization or claim of human review.

## Commands

Run from this directory in a clone that also contains the sibling `seven-sizes` directory. Use a Linux x86-64 system, recent GNU C++ with C++20 support, Python 3.10 or later, bash, gzip and GNU coreutils. Keep both C++ and Python assertions enabled. A fresh working directory is created and printed. An optional second argument supplies a new directory. Run one mode at a time.

```bash
bash run.sh check
bash run.sh scale
bash run.sh eight
bash run.sh all /path/to/new-replay
bash independent-audit/replay.sh /path/to/new-replay
```

- **check** verifies the supplied SHA-256 manifest, the arithmetic of retained lists, the earlier file identities, the terminal profiles with two programs, and scale arithmetic from the saved small tables. It does not regenerate the large lists.
- **scale** also regenerates the square catalog and triples, residue catalogs, cost thresholds, lifts and scale sets. It includes the optional Laplacian regression. The unrestricted bound needs no schedule exclusion. Bounds that remove families assume the corresponding family runs.
- **eight** rebuilds the full case of 47 pieces and eight sizes. It reconstructs positions and schedules, runs the terminal tests and compares the digests for the binary streams. It uses the previous seven-size exclusions for the two uniform starts.
- **all** also runs the smaller auxiliary problems and the selected nine-length cases. See [the baseline replay](../seven-sizes/run.sh) for the earlier work. The script verifies [the list of baseline hashes](published.sha256) from revision 1e3f82a and copies the sibling package into its scratch directory as `prior`.
- **independent-audit/replay.sh** runs the additional checks. With no argument it omits the large stream comparisons. For those, replace `/path/to/new-replay` in both commands with the same new, writable path.

The scripts run the heavy searches serially. Allow one to two hours on a contemporary CPU, 2 GiB of RAM and at least 1 GiB of scratch space. The full replay enables signed-overflow traps. Timings vary. Only rebuilding the PDF with python3 render.py needs ReportLab and the DejaVu fonts. The supplied PDF is covered by the manifest, so rebuild in a copy.

## Specification for a new checker

All input numbers are integers. The outer cube is normalized to 1, and a profile gives the least grid Q followed by r pairs of descending side and multiplicity. All sides are between 1 and Q−1, the gcd including Q is one, the sum of counts is K and the sum of count times cubed side is Q³. Apply threshold packing in the same order. The manuscript gives the geometric reductions to the finite input.

1. **Initial sections.** prior/network.cpp and prior/anchors.py give 17 multisets and 138 rows. In tri.txt a row starts with the least grid and a lower bound on the cross area, then descending side and count pairs. Group by grid and ordered side list and number groups lexicographically from 1. The support is fixed within a family. Different families can contain the same final profile.
2. **Residues.** unsigned10.txt, rank.txt and ceilings.txt are generated with residue.cpp, rank.cpp and ceiling.cpp. A residue record gives m, the common denominator f and m residues. The signed list is ordered by the unsigned representative and then by sign within each repeated representative. Sign choices only enter up to permutations. The table ceilings.txt has m, f, least passing path ceiling for each tested signed list with a pass. The separate dual.cpp writes a minimum passing straight-row ceiling by m and f. Each budget hit retains the instance. The two ceiling minima need not refer to the same assignment. Their maximum is still necessary.
3. **Lifts.** first4.cpp imports the generator without calling its command-line entry point. It writes the coarse table lifts.txt with c, m, f, minimum integer cost ceiling. The more detailed choices.txt gives a support bit mask, c, f, rounded energy and the m numerators in descending order. The first bit corresponds to family 1. The mask is consulted only at initial grid at most six. Any missing integral labels or more than eight total labels bypass that extra completion test.
4. **Scales.** limits.py gives the 341-entry set and the coarser length bounds. plusplus.py includes the first-step completion and writes strong.txt with 299 entries. The rows of remaining.txt begin with a family index, followed by all retained scales in that family. open9.txt and open9-by-family.txt are the weaker pre-refinement sets. These final-scale restrictions never prune generator prefixes.
5. **Generation.** fast.cpp handles eight lengths in binary. aux.cpp runs 28/9, 33/7 and uniform thirds for 40/8 in text. new9.cpp runs the selected 47/9 cases in binary, with the half and third caps justified by the auxiliary runs. The main command arguments are K, r and optionally the first and last family indices. A generator returns a complete superset. More permissive safe screens may require extra disproofs. It merges by minimum lower counts and allows batches that skip sizes. A distinct label discovered earlier is never counted again as new.
6. **Templates.** axes.py enumerates actual triples of positions. Each axes file begins with the grid, number of initial labels, their ordered lengths, number of records and number of groups. A record contains F and J, the common cell index on the chosen axis, then H at each grid level. Each group has its size and zero-based record indices for the three orientations, deduplicated. pick.py forgets the index, identifies reversed H, and covers every group. A rule file begins with grid, label count, lengths and number of selected rules. Each rule contains F, J and H as above. A fresh implementation may use any covering collection.
7. **Schedules.** sim2.cpp is the first pass for eight lengths, sim4.cpp adds memoization and line tests. qs9.cpp uses nine entries and encodes events with radix nine. A schedule state is impossible only on exhaustive failure. Penalties for hitting a budget are conservative. Square limits can leave an impossible square available and still allow a complete proof that the whole schedule fails. Timeouts on an entire box carry that profile forward. The alternate terminal program alternative.cpp has the published hash of independent-audit/layers.cpp. This second implementation is used on the last five, on all 411 second-pass profiles, and on the 40-piece residual. It does not check the new generator.
8. **Byte streams.** Each binary record is exactly 2r+1 little-endian unsigned 16-bit integers. The files are lexicographically sorted, strictly increasing within a generator run. census8.txt and census.txt give K, r, family, generated count, largest Q, number of different Q, counts after each schedule pass, then SHA-256 values for the generated stream and successive outputs, all uncompressed. For 47/8 there are three schedule passes, for 40/8 and 47/9 two. verify.cpp reads every generated record separately and checks format, count, volume, gcd, ordering, packing and initial stock. Reference streams for large stages are represented by their digests. The smaller final lists, checks and logs are included.
9. **Terminal replay.** before.txt has 411 distinct profiles across the second pass. terminal.txt has the final five. The general filter tries every compatible initial support. The 40-piece residual is under forty. The selected nine-size cases leave no profiles after two passes. Positive controls verify the integer coordinates in positives.json. They include a mixed nonintegral section at denominator three.

## Time limits and diagnostics

The family 4 first pass uses consecutive half-open intervals [0, 1,300,000), [1,300,000, 1,650,000) and [1,650,000, 2,223,523). The first attempt hit a process limit. The verification regenerated **all three intervals from scratch**, including the 263,381 outputs of the first interval. The second pass uses consecutive blocks of at most 30,000 records. Unfinished processes supply no exclusions. The scripts check exit status, stream sizes, digests and the terminal inventories. Internal search limits retain unresolved branches. Timing diagnostics can vary.

The manuscript cites the original problem and related work. Reproduction is offline. The large binary lists are regenerated locally. The supplied small catalogs, surviving profiles, logs and digests make it possible to compare individual stages.
