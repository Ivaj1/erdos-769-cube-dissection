# E769 • Three side lengths in dimension three

**Ivaj · 28 December 2026** · [PDF](output/pdf/E769-three-sizes.pdf) · [Specification](E769-Specification.md) · [Independent implementation and audit](independent/README.md)

**Correction to the line-rank argument.** We thank the [b59afa reviewers](https://erdosproblemaday.com/submission/b59afa) for their counterexample. We withdraw the assertion of full rank for straight-line counts. A path in the endpoint graph can switch lines. Only the pooled family of all complete directed paths is guaranteed to have full rank. Pages 1–3 now prove rationality separately and give the path bounds. Pages 7–10 reproduce the example, treat both projected ranks using lines alone and classify the profiles admitting a deficient placement. See the [audit and replay instructions](../rank-correction/README.md).

The review verdict covered the two lower bounds. The second reading also reported the same restricted totals by a separate calculation. OpenAI Codex assisted with the mathematics, writing, software and checks under Ivaj’s direction. A separate AI session implemented the specification before comparing with the original kit. Its outputs agree on all profiles and the special calculation. This project does not claim human refereeing.

## Result and scope

Up to 47 pieces, the exact totals with at most three lengths are

    1 8 15 20 22 27 29 34 36 38 39 41 43 45 46

All 40 primitive profiles have explicit geometric witnesses. One 36-piece profile and two 43-piece profiles each admit both deficient and full straight-line rank, depending on the placement. If 47 is attainable, at least four lengths are necessary. The unrestricted case at 47 and the value of c(3) are left open by these checks.

## Suggested external review

Read pages 1–3 of `output/pdf/E769-three-sizes.pdf` and implement the finite problem in `E769-Specification.md` from scratch before comparing with the numerical outputs. Page 4 and §6 of the specification give a stand-alone route for exactly 47. Pages 5–6 give the full computation and positive constructions.

For a short check of the special case, run this in the extracted directory.

```sh
python3 short47.py
```

The special check generates its own nine candidates. It excludes five by residue classes of layers, one by a sum of section inequalities and three by a capacity bound using subsets meeting every adjacent pair. It needs the handwritten geometric and one/two-size arguments in the paper.

## Reproduce everything

Use Python 3.9 or newer with the standard library. The tested version was 3.12.16. The Lean file imports only Lean and was tested with the official Linux x86-64 toolchain 4.9.0 (commit 8f9843a4a5fe). The commands in this directory check the original finite calculation. Run the [correction script](../rank-correction/replay.sh) from the repository root for the additional rank tests. With that version of Lean on PATH, use the following shell commands.

```sh
sha256sum -c SHA256SUMS
python3 short47.py > fresh-short47.log
python3 audit.py --json fresh-results.json > fresh-python.log
lean -j1 --memory=820 Check.lean > fresh-lean.log
python3 compare.py fresh-results.json fresh-lean.log fresh-short47.log
cmp results.json fresh-results.json
cmp short47.log fresh-short47.log
cmp python.log fresh-python.log
```

The hash check only tests file integrity. Compare the actual mathematical outputs with `compare.py`. The printed axioms or formatting of a Lean log may differ between versions. The two Python programs and the Lean file each compute from their own definitions without importing each other's outputs. Only `compare.py` reads their results.

## Proof boundary

* `Check.lean` implements the two-equation generation E. Theorems `nineRows` and `profileNumbers` evaluate the nine-candidate list at 47 and the sizes of the initial and final three-size lists. `computed`, `excludes47` and `noBoard47` handle the finite restricted totals and exclusion.
* `realizedProfiles` and `realizesEach` check an integer realization of each passing three-size profile. `positiveComputed`, `exactArithmetic` and `witnessesForListed` give direct integer-cell witnesses for the complete list of totals.
* These closed calculations use `native_decide` and trust native execution via `Lean.ofReduceBool`. The printed axioms are in `lean.log`. A fresh 4.9.0 run reproduced that log byte for byte. The new results on line rank in §§11–18 are written arguments with exact Python checks. No proof of the continuous tiling reduction or of the correspondence between informal algorithms and Lean definitions is claimed in Lean. Those steps are justified mathematically in the manuscript and specification and remain open to inspection.
* `audit.py` uses the larger generation D, filling polynomial coefficients anew at each layer. It checks geometric certificates by containment, volume and pairwise separation. Intentional duplicate, outside and missing pieces are rejected. `compare.py` also checks the same coordinates by enumerating unit cells.
* For the last three cases, `audit.py` includes a secondary calculation. On a path with capacities at the vertices, a side-2 start uses one unit at each end of an edge. Saturate the first edge up to the smaller of its endpoint capacities. Increasing that edge by one can displace at most one unit of the next edge and cannot hurt any later edge. Repeat on the remaining path. This greedy optimum agrees with the subset bounds in `short47.py`. At position j, the remaining Q−j−2 possible side-3 starts split into at most floor((Q−j)/3) consecutive groups of at most three. Each group shares a layer and hence has sum at most its depth limit. This justifies the optional pruning in `windows`.

## File formats

`results.json` is a deterministic compact JSON object. D, W and F hold the 243 basic profiles, the 54 after a single projection, and the 25 after recursive testing. Profiles are arrays [Q,S,N] with decreasing sides S and corresponding counts N. The array `certificates` has 40 entries with fields `profile` and `tiles`, each tile written [side,[x,y,z]] at its lower corner. The field `capacities` maps each relevant outer side to [plane list, number of eligible starts, bound, required, frequency table]. The field `spectrum` lists all distinct totals.

`short47.log`, `python.log`, `lean.log` and `comparison.log` contain the reference runs. The Lean log first prints the number generated by E, the nine profiles, the final number, the passing profiles and the distinct totals. A printed profile in that log is a flat [Q,A,B,C,a,b,c] row. Raw log text is separate from the theorem statements.

## Optional document build

The manuscript is also included in plain text as `Manuscript.txt`. To rebuild only the PDF, install ReportLab and DejaVu Sans and Serif fonts locally. The tested ReportLab version was 4.4.10. Run `python3 render.py`. If necessary set the environment variable `DEJAVU_DIR` to the path containing the font files. The PDF build is independent of every mathematical check.
