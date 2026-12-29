# A blind first check of the 47-cube inventories

**Scope.** Start with the three perpendicular sections you reconstructed. This note specifies a short alternative enumeration through **five distinct sizes at all primitive scales**. It uses no saved list of boards, supports, witnesses or candidate profiles. It deliberately allows extra inventories. Its target is separate from both published five-size lists.

**For a blind comparison**, implement this page alone, write down the canonical sets and hashes below, then open [the comparison sheet](RESULTS.md). The generator, hash targets and elimination results are outside this document.

## Inputs and invariant

Use the unit cube, positive homothetic pieces and disjoint interiors. The two-coordinate additive weight $f(x)f(y)z$ for a rational-linear functional killing 1 proves rational sides by a sum of squares. A generic line expresses each endpoint as a partial sum. Thus any selected set of lengths has a primitive representation $(q,a_1,\ldots,a_j)$ with lengths $a_i/q$, decreasing positive integers $a_i<q$ and joint gcd 1.

Use the unions of the three sections from [§§1–3 of the seven-size paper](../seven-sizes/Manuscript.txt). The 17 square multisets and 138 union rows correspond to 18 different initial supports. Keep both uniform supports. Each row gives the sizes and their lower multiplicities. Ignore the additional cross-area field. Group rows by the **set of initial lengths** $D$ and put $m_D$ equal to the smallest total multiplicity among those rows. One genuine tiling need only follow one group.

## Recurse on distinct lengths

1. Start at $S=D$. For this group, visit each primitive support $S$ once. Its lower counts are those of **any one** row for D, plus one for every length in $S$ outside D. Keep S if some such choice consumes at most 47 pieces, volume at most 1, and at most $\lfloor1/x\rfloor^3$ pieces of length at least x for every $x\in S$. Also require the largest two **distinct** lengths to sum to at most 1 when present. The packing bound follows by stabbing every open interval of length at least x with $\lfloor1/x\rfloor$ suitably spaced points and taking their Cartesian product.
2. Treat S as a possible **finished** list using the test below. Regardless of this test, try each batch size $1\le e\le5-|S|$. Set $T=47-m_D-(|S|-|D|)$. In the current q units form every positive integer $b=q-\sum a_i$ by subtracting old lengths with unlimited repetition, including at least one length from D. One may start a reachability table at the scaled lengths of D and add any old length while the sum stays below q.
3. Form every equation $v\cdot(qx)=b$ with $v\in\mathbb Z_{\ge0}^e$, $1\le h=\sum_i v_i$ and $h^2\le T$. Take every nonsingular set of e equations with at least one $h\le3$. Solve exactly for the new lengths $1>x_1>\cdots>x_e>0$, all distinct from S. For speed one may discard a pair of independent equations $(v,b),(w,c)$ unless the successive prefix sums of $cv-bw$ take both signs. Their scalar product with the positive gaps $x_i-x_{i+1}$, with $x_{e+1}=0$, must vanish.
4. Set $f=\operatorname{lcm}_i\operatorname{den}(qx_i)$ using reduced fractions and $Q=qf$. Put $y_i=Qx_i$. Try positive integer square counts $m_i$ for the new sizes, with $(\sum m_i)^3\le T^2$. Keep the batch if **some** such vector satisfies
   $$V=\sum m_i y_i^2,\quad 0<V<Q^2,\quad f^2\mid V,$$
   $$E=\sum m_i\lfloor1000Q/y_i\rfloor,\qquad VE^2\le(1000QT)^2.$$
   The floor is inside the sum before multiplication by the counts. Do not couple this vector to the path multiplicities, require old square placements or propagate these square counts. Recurse on the sorted union with grid Q, also when $f=1$. Sizes newly selected in this step can lie anywhere in the sorted list.

**Finished lists.** For two to five labels on the current primitive grid, take every positive multiplicity vector dominating at least one original row from D. Require exactly 47 pieces, volume $q^3$, squared-side sum at least $2q^2$ and cumulative packing as in step 1. Use $4a_1>q$ and $9a_2>q$ only here, with the **second distinct** side as in [§18](../nine-sizes/Manuscript.txt). One size is impossible since 47 is not a cube. Enumerate all but two multiplicities and solve the last two by count and volume. Deduplicate over histories and groups. Do not impose a previously reported maximum q.

## Why these relaxed tests suffice for coverage

For a real continuation, let U consist of all cubes of as yet unselected lengths. Its longest axial projection has measure P, allowing gaps. Perpendicular to this axis there is a generic section through U with $PW\le T$, where $W=\sum m_i/x_i$ over its fresh squares. This follows by integrating W, since each of the remaining cubes contributes one. Their sectional area A satisfies $A\le P^2$ and Hölder gives $(\sum m_i)^3\le AW^2\le T^2$. The other two initial planes supply old squares, so $A<1$. In q units the area left after removing old squares is integral. Hence $V/f^2$ is integral. The floor in E rounds the lower cost down.

The equations use **directed paths in either coordinate graph** of that square, allowing a switch at an equal endpoint coordinate. Straight-line counts alone may have deficient rank. Every complete path crosses an initial plane and pays at least one initial length. Its fresh intervals have disjoint interiors in one projection, so Cauchy gives $h^2\le PW$. Projected path vectors span the e fresh coordinates. Indeed, an annihilator extended by zero on old labels gives well-defined prefix potentials on each axis by appending a common suffix. Both exterior values are zero. Summing the products of potential increments over the squares gives a sum of squares equal to zero. A straight line with one to three fresh intervals exists by averaging over the longer planar projection, of length at least $\sqrt A$. Its mean is at most $\sqrt{\sum m_i}<4$. Extend this nonzero row to a basis. These are the arguments of [§§5–6](../seven-sizes/Manuscript.txt).

This proves **existence** of a retained chain for each tiling. Different stages may use incompatible witnesses. The test of finished lists uses the actual multiplicities in a tiling, and every generic line crosses at least two cubes. A retained profile alone gives no placement.

## Freeze before comparing

Record each profile as `q a1 n1 ... ar nr` with sizes decreasing. For the initial unions use the same format without the cross-area field. Sort distinct integer tuples lexicographically by **numbers**, then write unsigned decimal integers with one ASCII space between fields and one LF after every row, including the last. The empty list is zero bytes. Compute SHA-256 of the initial rows, each r and the combined set. Also keep raw tuples for a symmetric difference. An exact match of counts alone is insufficient.

Avoid imports from the repository, prescribed scale lists, generated tables, code-derived pruning rules or intermediate supports. If a deliberately weaker check produces extras, compare by inclusion and discharge the extras separately. A timeout must leave the case open. Even an exact inventory comparison leaves geometric elimination to be checked.

## Optional placement check after inventory comparison

A short independent rejection test can ignore horizontal placement. For each profile in dimension d (first 3, then 2), enumerate every submultiset of the stock whose sum of $(d-1)$-st powers is $q^{d-1}$. Require the cumulative packing bound with exponent $d-1$. In dimension 3 first check each candidate layer by the same procedure in dimension 2. At height t, choose any surviving layer containing the live pieces with multiplicity. Fill its deficits from unused stock and put those starts into every layer from t to $t+s-1$ for their respective sides s. Forbid ends past q. Advance by one unit, including steps with no starts. At q require all pieces used. Memoization needs the full future calendar, unused counts and time.

Every real tiling gives such a schedule by integrality of its coordinates. Failure of **all** schedules excludes the profile. As a cheap extra test, each side s contributes once to every residue class of heights modulo s. If the minimum and maximum counts per allowed layer are lo and hi, require $\lceil q/s\rceil\,\mathrm{lo}\le n_s\le\lfloor q/s\rfloor\,\mathrm{hi}$. This test allows repeated layer types. Keep every interrupted subproblem possible.
