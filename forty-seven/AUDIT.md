# Specification for a separate implementation

Read the lemmas in the paper before implementing these steps. The list of 21,942 profiles is the output of particular *necessary* screens. A looser implementation can return more profiles and still prove the same exclusion by rejecting all its candidates.

## File conventions and target

The mathematical input is exactly 47 cubes in a real unit cube, at most five distinct positive side lengths, translations only and no overlaps of interiors. The main program receives no geometric input. It must determine whether any profile remains after necessary conditions. It is not a decision procedure for the realizability of a surviving profile.

A catalog line is Q followed by distinct decreasing integer sides. A profile line is Q followed by adjacent pairs of side and multiplicity, again in decreasing side order. All values are base-10 integers and whitespace separated. The gcd of Q and all listed sides is 1. In a main candidate each multiplicity is positive, their sum is 47 and the volume is Q cubed. An empty survivor list is the target output. All profiles use their own primitive grid.

The witness JSON maps a decimal count to an array [Q, cubes]. Each cube has four integers [x, y, z, s], its lower corner and side. Check positivity, containment, disjoint interiors on at least one axis per pair, exact sum of volumes and the specified number of entries. These tests are sufficient by finite additivity and the common grid.

## A mathematically sufficient generator

1. Start with the one empty prefix of scale 1. Process prefixes by increasing number j of labels through 4. For every prefix and every possible batch size e between 1 and 5−j, generate all residual lengths by subtracting up to 46 old sides with repetition from q and keeping positive integers.
2. Pair each remainder with every nonnegative e-vector with entry sum from 1 through 6. Select all e-element sets whose vector matrix is nonsingular and contains a row of sum at most 3. Exact rational Gaussian elimination suffices. Interpret a solved component as q times its unit length. Require positive, strictly decreasing new sides below q, different from every old side.
3. For each such union, use the lcm of unit-side denominators for its primitive scale. Record the sorted union in the set indexed by j+e. To control runtime, use the section tests on pp. 6–7. They are necessary, and their omission only adds candidates. Use the actual 47−j budget for the reference run. The bounds Q < 4A and Q < 9B belong to completed states only. The pair inequality applies also to prefixes.
4. For every state of size 2 through 5 regarded as complete, enumerate all positive multiplicities summing to 47 with exact volume and threshold packing. In a nontrivial tiling, the sum of squared sides with multiplicity is at least twice the board area. For one length a regular grid would require a cubical number.
5. The completeness invariant is existential. At least one choice of fresh section and basis must survive for every true prefix of a solution. It is harmless for row columns, area counts and compatible section choices in the relaxed enumeration to refer to different witnesses. It would be unsafe to insist that every possible section pass a test justified for only one section.

The reference generation uses the separate lower bounds from column maxima, the capacity of a witness area, the two-largest-sides inequality and downward-rounded reciprocal costs. In the skyline test a remaining placement must cover the leftmost lowest open cell. An exhausted budget keeps the candidate. At five labels obtained with older labels present the skyline test is skipped. Unbounded area coins just test whether the minimum number of old squares with the prescribed total area fits the remaining count.

## A sufficient rejection procedure

For dimension d = 3 or 2 and a given stock, list every componentwise subvector of the stock whose (d−1)-power sum is the board's (d−1)-power. Apply threshold packing in d−1 dimensions. For each label, a tile contributes to exactly one layer of each residue modulo its side. Apply the class-sum and mean tests in the paper, allowing a repeated choice of a vector. When d = 3, recursively reject each impossible square layer by applying the same procedure with d = 2. Repeat the class and mean tests on the remaining list.

A direct scheduling implementation can use a calendar of Q rows of zeros, each a vector of counts, and a stock of unused tiles. To process row t, try every listed vector v dominating that calendar row. The excess v minus the row must be available in the stock. For each new side s, record all newly started tiles in the s consecutive rows beginning at t. Do not cross Q. After filling t, advance to t+1. A solution must exhaust the stock at Q. Memoization may identify states with identical remaining calendars and identical stock. This ignores horizontal alignment between layers, so a failed schedule proves impossibility and a successful one is inconclusive.

For the reference stage counts, apply residue sums and means first. Second, filter planes by the line tests including scheduling, then apply residue sums and means again. Third, try the cube schedule. Any resource cutoffs in the reference checks return possible, never impossible. The 244 profiles surviving the second stage are in residual.txt. The separate calendar replay omits packing and uses a weaker componentwise class test with no node limits. It still rejects all 244.

## Independent checks to prioritize

* Check the path-potential argument on a plane without assuming that paths are single lines. The 84-piece example in defect.py is a guard against that error.
* Check that the projector P is the largest measure of a single-axis projection of the full fresh union. This bounds both the width of a mixed path and the area of its fresh section.
* Verify that extending a prefix scales **all** old labels and the outer side by the same factor. The primitive grid is not determined by one chosen length.
* Audit the partial-state guards before reusing a catalog for more than five labels. The five-label catalog is not valid for that purpose. The proof of the six-label scale bound uses only earlier catalogs.
* Verify the graph multiplier by constructing the two incidence matrices from a section and identifying endpoint coordinates of the old integral edges. Orthogonality follows by telescoping the outer products. The argument does not assert that every combinatorial graph is attainable by a physical tiling.
* The small-board calculation uses the direct integer equation with excess costs s³−1. It is a different search domain. The full-cut and pinwheel closure is also separate and does not justify restricting a general dissection to either grammar.

The reference run has no positive candidate at 47. Its geometric tests include 17 nontrivial attainable counts and the trivial one-piece witness. The two additional numerical bounds are recalculated with exact integer operations. No program checks that the prose lemmas have been transcribed into code without error.
