# Audit of the seven-size extension

**Scope.** The base revision is [2c7d286](https://github.com/Ivaj1/erdos-769-cube-dissection/tree/2c7d2863cf0b6552535a0033fd2029f742d82171/forty-seven). The new proof works for arbitrary positive real side lengths in homothetic cube dissections. Arbitrarily offset faces and T-junctions are allowed. There is no assumption that straight lines have full rank. The real-to-integer reduction, directed path argument, uniform deletions and sufficiency of the search domains are mathematical arguments in the [paper](../output/pdf/E769-seven.pdf). The finite computations rely on those arguments.

## Checks run

The source package was unpacked into a clean directory and its original manifest checked. The main numerical sources and reference data are preserved byte for byte. The paper, rendering template, README and manifest were adapted for this public version. The run used GCC 14.2, Python 3.12.14 and assertions. The main replay used signed-integer-overflow instrumentation, both complete-square solvers, both six-size eliminations, all primary and auxiliary profile searches and both multigraph enumerations. The [run log](main-replay.log) omits the temporary path. All 91 files with a counterpart in the replay directory matched the supplied reference bytes, including the three earlier catalog inputs. The two intermediate hashes were checked separately. The same profile generation code underlies the main and alternative eliminations.

The separately written filter ran in batches on the saved inventories, with a byte comparison to the regenerated inputs. The first pass used the basic budgets and the additional residual check allowed early failure on missing triples. The [first-pass log](pass1.log) collects the final lines for each file without local paths or progress messages. The packaged `bash independent-audit/replay.sh refine` ran the [table checks and second pass](refine.log) together. The full script provides the commands to repeat both passes in sequence.

| Inputs | Processed | Kept for refinement |
|---|---:|---:|
| 47 pieces, 2–5 lengths | 1,169 | 12 |
| 47 pieces, 6 lengths | 26,296 | 36 |
| Uniform reductions at 7 lengths, 28/6, 28/7, 40/6 | 5,760 | 1 |
| Additional uniform reductions at 8 lengths, 28/8, 40/7 | 108,489 | 7 |
| Direct 47/7 cases through Q = 55 | 211,151 | 289 |
| Direct 47/7 cases above Q = 55 | 218,037 | 4 |
| Residuals of all seven-half cases in the nonuniform lists | 30,395 | 1 |
| Total across routes | 601,297 | 350 |

The [350 entries](round2.txt) contain 349 distinct profiles. A 40/6 profile occurs through both its own inventory and the extra seven-half check. The second pass rejected every entry, including that repetition. The two passes retained all 13 positive filter controls. Visit limits count conservative acceptances of individual subtests, including many tentative layer shapes. A profile can still fail a different test. Only the final empty output is used for exclusion.

## Search coverage

The selected planes have at most 12, 11 and 9 squares at 47, 40 and 28 pieces respectively. The cost bound and the contracted incidence rank bound supply the finite graph domain. The ordered-triple check reproduced all 138 initial inventories from 17 plane multisets. The two uniform supports and the 16 other supports cover the selected triples. A nonuniform support may still arise from a triple containing one uniform plane.

Every fresh batch has a basis of complete directed paths pooled from both axes of a section. In the generator, every such path crosses one original section at an interior point of an initial tile, even when its transverse coordinate changes. Thus subtracting one initial label in the right-side enumeration is necessary. The new grid incorporates every old length as well as the fresh solution. A single new denominator factor f imposes a multiple of f² for the number of new squares by the integer remaining area. The remaining tests use lower bounds on counts, costs rounded down and upper bounds on widths. Merging count bounds by componentwise minima relaxes the restrictions. Grid assertions abort an out-of-range replay. No sweep over a fixed range of final grids is used.

In particular, the last seven-size branch with uniform thirds uses both 28/6 and 28/7. Uniform halves use 40/6. All these searches include uniform initial sets. Removing a uniform section works on each normal fibre, without requiring any two cut cubes to start at the same height. The other seven-size inputs are checked here even before the main preliminary line screen. Exactly eight sizes still admit unexamined cases. The two new auxiliary searches exclude a full triple of perpendicular uniform sections there, together with the earlier 28/7 run and the ten-piece argument for quarters.

## Scale calculations

For the unrestricted bound, the integer-edge contractions leave no fresh loops. Width balance gives a positive circulation, excluding degree one. The two incidence row spaces are orthogonal, so the smaller rank is at most half the number of fresh squares. In this connected graph a reduced Laplacian G has positive determinant. The integer width balances imply that the denominator needed for the new lengths divides the least positive E with E G⁻¹ integral. At four fresh squares a factor of two suffices by equality in the projection inequalities.

For 4 to 11 fresh squares the local bounds are 2, 8, 13, 24, 40, 69, 130, 210. Maximizing over the possible decreases in fresh count gives F(37) = 1,198,080. The half-size branch gives 540,800 after rescaling. The largest other bound is 4 F(37) = 4,792,320, at an initial grid of 4 and ten cubes. Only this calculation and the initial-section list are needed for the unrestricted upper bound.

For exactly eight sizes, prefix maxima come from the generator before its volume search. The two terminal largest-side guards are automatically satisfied on each of the 16 nonuniform initial sets. The separate modular calculation reproduces maxima 12, 36 and 52 for the exceptional final matrices with two, three and four columns. Of the 21, 634 and 2,048 matrices above the proposed cutoffs, only six survive the area criterion. All fail the necessary line conditions. The two five-column boxes both have maximum determinant 64. The resulting bound is 1,296. This is a bound on the grid, with no exhaustive decision for that remaining domain.
