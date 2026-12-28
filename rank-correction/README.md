# Erdős 769 • Correction and audit of the line-rank argument

**Ivaj · 28 December 2026** · [Revised English manuscript](../three-sizes/output/pdf/E769-three-sizes.pdf) · [Spanish report, corrected §5](../Erdos-769-Ivaj.pdf) · [Source and output hashes](SHA256SUMS)

We thank the [reviewers of b59afa](https://erdosproblemaday.com/submission/b59afa) for the counterexample. We withdraw the assertion that straight-line counts necessarily have full rank. The family with a full-rank guarantee consists of all complete directed paths in the coordinate graphs, pooled across axes. The corrected proofs give the same 40 primitive profiles and 15 totals up to 47 with at most three sizes. The candidate generators at [676b35a5](https://github.com/Ivaj1/erdos-769-cube-dissection/tree/676b35a5f9f83935ef2f7706aecb931242b09b9c) already include the deficient cases. Their code, arithmetic certificates and logs remain unchanged. The two superseded manuscripts and their text sources are preserved byte for byte in [previous](previous/).

### Reproduce this correction

Run from the root of a clean checkout using Bash, GNU core utilities, a C++17 compiler and Python 3.10+ with assertions enabled. Use Python 3.12 and Lean 4.9.0 for the exact log comparison. No network access is needed once the tools are installed.

```sh
bash rank-correction/replay.sh
# To include a fresh Lean calculation, instead run
bash rank-correction/replay.sh --lean
```

The script verifies the nested manifests and works in a temporary copy. By default it compares against the archived Lean output. The second command also runs `lean -j1 --memory=820 Check.lean` and compares its output byte for byte. It replays only the relevant three-dimensional tests. The general lower bounds are unchanged.

### Three routes to the restricted list

| Route | Candidate generation | Further checks |
|---|---|---|
| 1. [Original C++](../perfiles.cpp) | Short line completed to a basis of path rows. 426 two- or three-size profiles, including 16 at 47. | [Section hulls and stacks](../verificar.py) leave 87, then 37. At 47 the corresponding counts are four and zero. |
| 2. [Divisor and determinant](../three-sizes/README.md) | Three sizes only. E uses a short line and an independent path. D uses the determinant bound. They give 203 and 243 profiles, including nine and fourteen at 47. | Both give 54 after one projection and 25 after recursion. At 47 the corresponding counts are three and zero. The [nine-row calculation](../three-sizes/short47.log) also excludes 47 directly. |
| 3. [Straight lines only](straight.py) | Projected rank two uses the same upper set as E. Rank one gives two candidates already in it. | Equality of the unions transfers the finite exclusions from route 2. The separate affine test classifies which profiles admit deficient placements. |

These routes share necessary conditions, arithmetic tests and witnesses. Their agreement checks coverage and implementation. Several stages use the same inputs. The 37 profiles in route 1 consist of the same 12 two-size and 25 three-size profiles as in route 2. Adding the three uniform grids gives 40. The second reading of b59afa also reported the same restricted totals by a separate calculation. That report is distinct from these repository checks.

## 1. Which assertion needs correction?

A geometric line keeps its transverse coordinates fixed. An endpoint-graph path may switch transverse coordinates at every successive vertex. The family of all line rows can have smaller rank than the number of sizes. Any assertion giving that family full rank must be withdrawn. A proof by a common continuation would fail for that family because two incoming lines need not share a geometric continuation.

The original Spanish proof is in [§5 of informe.txt, lines 76–85](https://github.com/Ivaj1/erdos-769-cube-dissection/blob/676b35a5f9f83935ef2f7706aecb931242b09b9c/informe.txt#L76-L85), on physical page 6 of the ten-page PDF. Its wording introduces a path by following a generic line and subsequently discusses paths. It failed to make the necessary change of row family explicit. The files are identical to the Spanish text and PDF in [the earlier revision](https://github.com/Ivaj1/erdos-769-cube-dissection/tree/30ecd0e056ec1555bc4bd72f2b88ffd31f0f47f9). The correction explicitly defines all admissible graph paths and separates rationality from the rank argument.

The [six-page English manuscript, §§1, 4 and 5](https://github.com/Ivaj1/erdos-769-cube-dissection/blob/676b35a5f9f83935ef2f7706aecb931242b09b9c/three-sizes/Manuscript.txt#L8-L49) pools all source-to-sink paths and calls for a second path. The [independent verifier's coverage note](https://github.com/Ivaj1/erdos-769-cube-dissection/blob/676b35a5f9f83935ef2f7706aecb931242b09b9c/three-sizes/independent/README.md) already explicitly allows a second path that no physical line realizes. In the revised text we add a direct proof of rationality, the precise role of the two kinds of row, and a second enumeration that never needs full path rank. In the verifier note we also clarify that sides other than the largest divisor side may themselves divide the board.

## 2. Short replacement proof for the original argument

Let a finite dissection of a unit d-cube, d ≥ 2, have positive sides parallel to the coordinate axes. Write r for the number of distinct side lengths and n(s) for their multiplicities. Take V to be the finite-dimensional rational vector space spanned by 1, all side lengths and all endpoint coordinates. For any rational-linear map f from V to the reals with f(1) = 0, assign a box of lengths t₁,…,t_d the product of f(t₁), f(t₂) and the remaining ordinary lengths. Additivity in every argument makes the sum invariant under subdivision on the full finite coordinate refinement. All relevant differences belong to V. Thus

    0 = ∑ n(s) f(s)² s^(d−2).

Every summand is nonnegative, so f kills each s. If s were irrational, a rational basis extending {1,s} would permit f(s) = 1. This proves rationality without any rank assumption. An axial line through a generic interior point of a tile expresses each of its two endpoint coordinates in that axis as a partial sum of sides. Coordinates are therefore rational as well. After scaling the sides to positive integers of gcd 1, all coordinates and the outer side Q are integers.

For each axis make one directed multigraph on the endpoint coordinate values, identifying equal coordinates even across distinct transverse positions. Each tile supplies an edge from the lower to the upper endpoint, labelled by its size. Every edge belongs to a complete path along some line. Take **all directed paths** from 0 to Q in each graph. Every such path has a nonnegative integer count row p with p·S = Q by telescoping. The path need not be straight. The coordinates strictly increase, so no tile edge repeats.

If u annihilates all these rows, the sum of u on any prefix to a vertex is independent of the prefix. Append any one directed suffix from that vertex to Q to both prefixes. These two concatenations are among the expressly permitted paths. This defines a potential in each axis, zero at both endpoints. On a box in the common coordinate refinement use the product of the increments of two potentials times the remaining ordinary lengths. Telescoping gives zero on the whole board, hence

    0 = ∑ n(s) u(s)² s^(d−2).

All sides are positive. Therefore u = 0 and the pooled path rows span r dimensions. The argument does not assert that the geometric line rows span r dimensions.

For k ≤ 47 in dimension three the average line count is at most k^(1/3) < 4 by Hölder. A geometric line supplies a nonzero row p of length 2 or 3 for a proper dissection. Extend it to a basis with arbitrary complete path rows. The side bounds Q < 4A and Q < 9B apply to any path by its total length. The third count is at most 45 by nonrepetition of edges, as at least two tiles have other sizes. The total path count is at most k. These are precisely the safe row bounds used by the original C++ calculation.

## 3. Why the actual enumerators are complete

**Original [perfiles.cpp](https://github.com/Ivaj1/erdos-769-cube-dissection/blob/676b35a5f9f83935ef2f7706aecb931242b09b9c/perfiles.cpp).** All bounded nonnegative rows of total 2 to 47 are tried, with the short first row. No geometric line-realizability test occurs. For three sides a basis p,q,r gives two independent differences q−p,r−p. Both are perpendicular to S, so their nonzero cross product determines the unique ray. The two-size analogue uses one perpendicular. The common gcd also divides Q. The absolute cross-product components are at most 720,270,48, hence the unscaled outer side at most 2160. The integer volumes and multiplicity products fit signed 64-bit arithmetic. On replay there are 1,522 possible rows, 16 short rows, 426 profiles, 87 after section hulls and 37 after layer compatibility. The 37 consist of the 12 two-size and 25 three-size profiles. The 3D filters in [verificar.py](https://github.com/Ivaj1/erdos-769-cube-dissection/blob/676b35a5f9f83935ef2f7706aecb931242b09b9c/verificar.py#L1-L76) test actual sections only after side generation. Convex hulls of dimension zero or one are allowed. The exact planar search and the relaxed vertical stack do not require independent line directions.

**Restricted English proof.** Write X for the largest side dividing Q, and Y>Z for the other two. Existence of a divisor follows from the separated exponential integral in §1. The short equation iY+jZ=kX with 1≤i+j≤3 comes from a genuine line. When r=Q/X≤3 the projection estimate on the union of Y and Z tiles ensures a nonzero pair, even if an all-X line is short. For r>3 a short full line is enough. Projection of the spanning path family onto the Y,Z columns spans the plane. Hence a complete path supplies (u,v) independent of (i,j). Its X-count lies between 0 and r−1. The bounds on coefficients use only total path length and edge multiplicities. The determinant calculation and the bound X≤max(i MZ,j MY) remain valid.

**Published [independent/verify.py](https://github.com/Ivaj1/erdos-769-cube-dissection/blob/676b35a5f9f83935ef2f7706aecb931242b09b9c/three-sizes/independent/verify.py).** The following checks refer to the unchanged source at the pinned revision.

| Lines | Reason for coverage |
|---|---|
| 19–32 | One-size grids and the complete two-size bound Q≤24 use volume and a divisor. |
| 33–85 | The function normals ranges over every permitted second row, with both determinant signs. The function one_plane uses only the determinant bound, including a free variable when a coefficient vanishes. The order and divisor checks are necessary. |
| 86–119 | Given A-count i and residual volume R, a remaining multiplicity allowance L implies b(B³−C³)≥R−LC³. The minimum last count supplies the upper bound. Integer division and volume recover the last count. An independent formula fixes the total at 47. |
| 120–166 | Sections are actual layer histograms. An expiration jump is safe because no new start can enter an already full intermediate layer. Every allowable histogram is tried. Mean filters are componentwise necessary, including identical or collinear options. |
| 167–239 | Residue sums, one plane inequality and weighted covers of consecutive layer pairs give a separate check at 47. The eligible-start maxima are 11, 16 and 9 against 13, 20 and 12 required. |
| 240–end | Both candidate sets pass through the recursive tests. Failed positive constructions raise an error. Volume, nonoverlap and containment certify placements. |

The companion audit.py and short47.py calculations use the same safe bounds with different tests. The Lean source encodes E, the finite section predicate and explicit integer witnesses. A fresh run with Lean 4.9.0 (Linux x86-64, 8f9843a4a5fe) reproduced [lean.log](../three-sizes/lean.log) byte for byte. All ten printed axiom reports include `Lean.ofReduceBool` via `native_decide`. Some also include `propext` or `Quot.sound`. This is a finite computation with a native-code trust dependency. The real-geometric reduction, coverage arguments and new line-rank results in §§11–18 are written mathematics supplemented by exact checks. They have not been formalized in Lean.

## 4. A genuinely different treatment of deficient ranks

The new straight.py uses no previously generated profile data. The argument in §§13–14 proves coverage by separating the **projected** straight-line rank on Y,Z. In rank two a second physical line exists. In rank one the primitive positive projected direction must be (1,1), (1,2) or (2,1). The projected area means force

    Y²/Z² = i n(Z) / [j n(Y)].

Rationality by the first argument makes this an exact square test in lowest terms. Its numerator and denominator are at most 90. One calculation loops through multiplicities, another through coprime ratios a/b with a≤9. The exceptional branch gives precisely two preliminary rows, both already in E. Only the 43-piece row survives. The union equals the published 203 rows before section tests, also covering the nine preliminary cases at 47.

The separate audit of **unprojected** straight-line deficiency uses exact means. It finds eleven possible three-size families and one two-size family before geometric exclusions. The proof and all rows are on pages 9–10 of the revision. The 47-piece candidate with sides 3,2,1 and multiplicities 23,12,12 would force every axial line either entirely into the side-3 region or entirely outside it. Such a region has an indicator constant on the connected grid, a contradiction. This last argument addresses only deficient placements. The full exclusion at 47 uses the nine-row check.

Precisely the following profiles admit a deficient placement. Both pre-existing sets of positive certificates used full-rank placements even for these profiles.

| Q | Sizes | Multiplicities | Total | Line rank | Path rank |
|---:|---|---|---:|---:|---:|
| 4 | 2,1 | 4,32 | 36 | 1 | 2 |
| 8 | 4,2,1 | 4,31,8 | 43 | 2 | 3 |
| 8 | 4,2,1 | 7,4,32 | 43 | 2 | 3 |

The separate 84-piece construction supplied in the review has counts (4,4,76) and exactly the straight-line types (1,1,1) and (1,0,3). The frequencies in each axis are 16 and 20. The complete path family includes (2,0,0), giving rank three. The new tests also include an in-range example with projected rank one. The [new placement data](rank-witnesses.json) give lower corners and lengths, line histograms per axis and all path types. [rank_checks.py](rank_checks.py) verifies coverage and rank, rejects overlapping mutations, and compares the two square-ratio enumerations. See [straight.log](straight.log), [straight.json](straight.json) and [rank.log](rank.log).

[verify_fibres.py](verify_fibres.py) checks these results separately without importing the other implementations. It starts with the 426 C++ profiles and retains 365 with A+B ≤ Q. Dropping the last coordinate on the hyperplane of line rows is injective, so centred determinants in the first two coordinates suffice for the three-size case. This gives exactly the same twelve candidate families. For each new or archived placement it sorts intervals on every axial fibre, checks endpoints, gaps and overlaps and propagates possible count rows forward through the coordinate graphs. The [output](fibres.log) confirms the deficient witnesses and verifies all 40 full-rank witnesses in each of two archived sets. These checks use the geometric implications proved in §17.

At 47 the only deficient candidate has Q = 9 and counts (23,12,12) for sides (3,2,1). Its mean line row is (23/9,16/27,4/27). Some line has three side-3 cubes, hence row (3,0,0). Under deficiency all rows (a,b,c) are collinear with this row and the mean, so 3b = 4(3−a). The only possible rows are (3,0,0) and (0,4,1). The full-fibre obstruction above excludes this family. Without any rank assumption the side-2 capacity on this board is at most 9, below the required 12. Five of the other eight candidates fail layer residues, one fails a section area inequality and two fail the bounds 11 < 13 and 16 < 20.

## 5. Conclusion

The restricted totals through 47 are exactly

    1 8 15 20 22 27 29 34 36 38 39 41 43 45 46

A 47-piece dissection would require at least four distinct side lengths. No search with four or more sizes was undertaken. This revision makes no change to the two earlier lower-bound arguments. OpenAI Codex assisted Ivaj with the reasoning, writing, implementation and verification. No human review of this correction is claimed.