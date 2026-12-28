# Independent computation for the three-size restriction

**Ivaj · AI-assisted verification note** · [Mathematical specification](../E769-Specification.md) · [Manuscript](../output/pdf/E769-three-sizes.pdf)

The independent implementation was written in a separate OpenAI Codex session using the mathematical specification, including its disclosed reference outputs, before opening the review kit or its programs. The original task and earlier discussion identified the claim at 47. This is independence of implementation within the same AI-assisted project. It is not a blind prediction of the counts, independent external refereeing or human certification.

[verify.py](verify.py) uses only standard Python, exact integers and no input files. Its [source and output hashes](precomparison.sha256) were recorded before comparison. The hashes identify the files and do not authenticate chronology. [crosscheck.py](crosscheck.py) is a later comparison against the other calculation. Run here with Python 3.10+ in a disposable copy, as the first program writes results.json.

```sh
set -e
sha256sum -c precomparison.sha256
python3 -B verify.py > fresh.txt
cmp run.txt fresh.txt
sha256sum -c precomparison.sha256
python3 -B crosscheck.py
```

[Run summary](run.txt) · [All candidates, tests and coordinate witnesses](results.json)

## Coverage

1. **Real to integer.** In the manuscript's endpoint graphs every edge lies on a generic full-line path. A path-count annihilator gives well-defined coordinate potentials by using a common continuation. Additivity on the common refinement turns the zero value of the outer box into a sum of squares weighted by positive lengths. Thus the original real sides and endpoints are rational after normalization. Projecting the spanning set of count vectors onto two coordinates still spans the plane. The second row in §5 can be a directed path even if it is not realized by one straight line.
2. **Choice of the short row.** The product integral gives a divisor. The packing lattice counts each tile using a distinct grid point. For a nondividing largest side, the smaller tiles project onto the whole transverse square up to a null set. In the dividing case the two endpoint denominators are 320 and 567, both below 729. These give the bounds for the second side. When the divisor ratio is at most three, a short line made entirely of the divisor would be useless. The projection estimate in §4 instead gives a mean count of tiles of sizes Y and Z at most the cube root of their total multiplicity, strictly below four on a projection of their union. Here X is the largest divisor side, and Y or Z may also divide Q. This ensures a nonzero row with at most three nondivisor entries counted with multiplicity.
3. **Enumeration.** One size is immediate. For two sizes, the divisor is at most three by coprimality and the volume congruence, so the outer side is at most 24. We solve for the second count for every ordered side pair. For three sizes we run both enumerations. In D, when i is positive, the strict bound (i+j)Z < kX includes every possible Z. If i vanishes we instead determine Z and run through all larger Y. In E we orient the cross product and divide by its gcd. Both enumerations check the ordering, the designated largest divisor and the packing and area conditions. Given a first count, the remaining volume R and a remaining count limit L imply b(B³−C³) ≥ R−LC³. The minimum admissible last count gives the opposite bound on b. Integer division then recovers the last count. At 47 a second calculation fixes the total and solves directly for b.
4. **Necessary section tests.** A state stores unused counts and a sorted list of expiration times with sizes and multiplicities. At an event, all permitted section histograms are tried and the active counts uniquely determine new starts. Until the next expiration the section stays full, so every intervening start must be zero. Jumping to that event loses no solution. Every tile of side s contributes to exactly s sections, justifying the test on the mean. Recursing once checks line histograms in every plane. Sections need not have compatible placements for this necessary test.
5. **Sufficiency for this finite list.** A separate constructive search scans corners, tries grid complements, and allows uniform refinement of different grid cells at different scales. Failure to construct a witness stops the calculation. It never eliminates a candidate. All 40 profiles have witnesses. Containment, histogram, pairwise separation and volume certify each one. The later comparison also counted each unit cell in both sets of witnesses. Different placements of one profile have no effect on the count.

## Exactly 47

The two-equation search E gives nine rows. Five fail a residue equation. At Q = 15 all four allowed section histograms obey 2j ≤ k, which on summation would give 24 ≤ 17. In the remaining rows each side-2 tile meets a selected vertex of a path cover. The minimum weight of a cover is computed by remembering whether the last vertex is selected. An omitted vertex requires a selected predecessor. A selected vertex may follow either state. Maximizing over the side-3 starts in both dimensions gives these bounds.

| Q | Eligible final start vectors | Upper bound on side-2 count | Required |
|---|---:|---:|---:|
| 6 | 20 | 11 | 13 |
| 7 | 61 | 16 | 20 |
| 9 | 490 | 9 | 12 |

The larger D search separately leaves 14 rows at 47 before section tests, three after the single projection and none after recursion. Both searches retain the same 25 three-size profiles at totals up to 47. The other 15 profiles use one or two sizes.

The controls rejected all 1,398 one-tile removals, 40 out-of-bounds placements, 39 coincident same-size pairs and one wrong-volume input. The one-tile profile has no pair to duplicate. The path-cover routine also agreed with explicit subset enumeration on all 243 weight vectors of length five over {0,1,4}.

The conclusion concerns **at most three distinct sides**. Neither existence at 47 with more lengths nor the unrestricted threshold follows from this calculation.
