# E769 · Mathematical interface for a fresh verification

This document defines a finite calculation without reference to the implementation of any earlier submission. The geometric lemmas justifying its relevance are proved in §§1–5 of the accompanying manuscript. A reviewer can start with just that proof and this specification. No certificates, published tables or coordinate lists are required as inputs.

## 1. Problem and return values

The input is fixed. The ambient dimension is 3, the allowed number of distinct positive side lengths is at most 3 and the upper limit on the number of pieces is 47, inclusive. A dissection is a partition of a cube into axis-parallel cubes up to shared boundaries. Treat boxes as half open. All sizes and coordinates are real in the question. Path rank implies the primitive integer normalization used below.

Use exact integer arithmetic. All integer ranges include both endpoints. An empty range contributes nothing. The notation floor(q/s) and ceil(q/s) has its mathematical meaning. Divisibility includes equality.

A **profile** is a tuple (Q,S,N). Q is the outer side, S is the strictly decreasing list of the positive integer inner sides actually used and N is the list of their positive integer multiplicities in the same order. The gcd of S is 1. For example, (6,(3,2,1),(6,3,30)) has 39 pieces. Do not identify different profiles with the same total. Identify duplicate tuples regardless of the order of enumeration or the path producing them.

Return the following sets.

* P1, P2 and P3 contain all realizable profiles of each length-list size within the limit.
* K contains the distinct sums of multiplicities of these profiles.
* For the 47-only check, return the set of feasible profiles at that total, with the intermediate candidate set and a reason to reject each discarded row.

One can run the special check in §6 instead of the full calculation if only the exclusion at 47 is wanted. Testing a fixed grid without the reduction is insufficient.

## 2. One and two sizes

P1 consists of (Q,(1),(Q³)) for positive Q with Q³ at most 47.

For P2 loop over a divisor side X in 1..3, r in 2..8, Q = rX and Y in 1..Q−X with gcd(X,Y) = 1 and X ≠ Y. For each t in 1..floor(46/X³), assign X multiplicity r³−tY³ and Y multiplicity tX³. Sort the pairs by decreasing side to obtain sides A,B and counts a,b. Require a,b > 0, a+b ≤ 47, a ≤ floor(Q/A)³ and a+b ≤ floor(Q/B)³. Remove duplicates. One can equivalently try all 2 ≤ Q ≤ 24, A>B>0 with gcd(A,B)=1, A+B≤Q and A or B dividing Q, and solve the volume equation with these packing bounds. Verify realizations as in §7.

## 3. Generating three sides

Attach the limits (3,8,45) in this order to (A,B,C). Pick the position of X, the largest side dividing Q, in each of the three possible ways. In decreasing order the two remaining sides are Y,Z. The tuples of limits (MX,MY,MZ) and the reassembly rule are

| X | Limits | (A,B,C) |
|---|---|---|
| A | (3,8,45) | (X,Y,Z) |
| B | (8,3,45) | (Y,X,Z) |
| C | (45,3,8) | (Y,Z,X) |

For each choice take all integers r in 2..MX, i,j ≥ 0 with 1 ≤ i+j ≤ 3 and k in 1..r. If r>3 impose i+j+r−k ≤ 3. The two following generators are alternatives. Both cover every genuine tiling. It is useful to implement one without consulting the other.

**E, two independent equations.** Take every u in 0..MY, v in 0..MZ and h in 1..r. Compute

    D = i v − j u
    E1 = k v − j h
    E2 = i h − k u

Require all three values strictly positive or all three strictly negative. Divide their absolute values by their common gcd. The results in order are X,Y,Z.

**D, determinant bound only.** Take X from 1 to max(i MZ, j MY). For Q=rX take all positive integers Z < Y < Q satisfying iY+jZ=kX and gcd(X,Y,Z)=1. If either coefficient is zero, only the other variable is determined and all legal values of the free variable must be included. This generator deliberately drops the second equation.

For either generator set Q=rX and restore (A,B,C) by the indicated rule. Require A>B>C>0, A+B≤Q, Q<4A, Q<9B and no side larger than X dividing Q. Deduplicate (Q,A,B,C). No further cutoff on Q is needed.

## 4. Testing multiplicities

Try all positive triples (a,b,c) with a+b+c≤47. Use exactly these tests for both generators.

    a A³ + b B³ + c C³ = Q³
    a ≤ floor(Q/A)³
    a+b ≤ floor(Q/B)³
    a+b+c ≤ floor(Q/C)³
    a A² + b B² + c C² ≥ 2 Q²
    if neither A nor B divides Q, require c C ≥ Q

Call the distinct surviving profiles E or D according to the generator. For the special check at 47 restrict a+b+c to 47. The volume equation then gives b uniquely once a is chosen.

    b = [Q³ − 47 C³ − a(A³−C³)] / (B³−C³)
    c = 47 − a − b

The quotient must be integral and the positivity and remaining tests still apply.

## 5. A recursive test for the whole spectrum

For fixed Q,S=(A,B,C) and a nonnegative integer vector N of length three define T(d,N). Zero components are allowed in sections. For d=1 return whether the dot product S·N equals Q. For d=2 or 3 the result is true exactly when an array x satisfying all the following conditions exists.

1. For each side s and t in 0..Q−s, x(s,t) is a nonnegative integer. Extend by zero at all other indices. For each s require the sum over t to equal N(s).
2. For each layer ℓ in 0..Q−1 set Hℓ(s) to the sum of x(s,t) for ℓ−s+1 ≤ t ≤ ℓ.
3. For each layer require the sum of Hℓ(s) times s raised to d−1 to equal Q raised to d−1. Also require T(d−1,Hℓ).

The weaker W test is T(3,N) with the recursive T(2,Hℓ) conditions omitted. The lower-dimensional test at d=2 already checks the one-dimensional length equality.

Finite search can scan layer indices in ascending order. All earlier starts are fixed, and later starts cannot affect the current layer. At each step loop over all nonnegative new starts bounded by the unused counts, excluding each start that would end past Q. Keep only choices filling the current layer exactly and satisfying its lower test. Restore state on backtracking. At the end require zero unused pieces. A safe optional filter for allowed section vectors H is that for each s the minimum and maximum of Q H(s) over the section options straddle s N(s), since this is their required average in a solution.

Keep the profiles passing T(3,N) and check witnesses for all of them. The arithmetic predicate alone is a necessary condition on a geometric arrangement. Its sufficiency for the profiles retained in this particular calculation comes from the witnesses.

## 6. Alternative examination of the nine E profiles at 47

This calculation avoids the recursion of §5. The one-size and two-size checks of §2 still apply.

For each selected side r in S let s,t be the other two sides. For each distinct m in {floor(Q/r),ceil(Q/r)} check existence of nonnegative integers x,y with

    r² N(r) + s² x + t² y = m Q²
    floor(s/r) N(s) ≤ x ≤ ceil(s/r) N(s)
    floor(t/r) N(t) ≤ y ≤ ceil(t/r) N(t).

The test sums the areas of layers with a common residue modulo r. If any equation has no solution, reject the profile. Five of the nine fail. For Q=15, S=(5,3,1), N=(26,4,17), enumerate all triples 0≤(i,j,k)≤N with 25i+9j+k=225. All obey 2j≤k. A complete stack would give 24≤17, impossible.

The remaining Q values are 6,7,9 and S=(3,2,1). Write n=N(3). Set F1(j)=floor((Q−3j)/2) for 0≤j≤floor(Q/3). To obtain F(d+1,n) from Fd, take every nonnegative vector x of length Q−2 summing to n. Its indices run from 0 through Q−3, with zeros elsewhere. Put j(t)=x(t)+x(t−1)+x(t−2) for t from 0 through Q−1. Discard the vector if any j(t) exceeds floor(Q/3) raised to d. For each retained vector form the minimum of the sum of Fd(j(t)) over all selected sets of indices t meeting every adjacent pair of indices. Equivalently try the binary strings of length Q with no consecutive zeros, picking the ones. Take the maximum of these minima over the retained vectors.

Calculate F2 for every input from 0 through floor(Q/3)², then F3 only at n. Reject when F3(n)<N(2). Proof of the upper bound uses the fact that every side-2 tile spans exactly one adjacent pair and hence is counted at least once in the selected layers. If an unlisted profile survives the previous tests, report it as unresolved. Never discard it for missing a target table.

## 7. Positive certificates and error controls

A witness consists of Q and a list of (s,(x,y,z)) with positive integer s and nonnegative integer coordinates. Require x+s, y+s, z+s ≤ Q for each piece. The histogram must equal the claimed S,N exactly. For every distinct pair, require their intervals to be separated in at least one coordinate, allowing equality of the earlier end and later start. Require the sum of the tile volumes to be Q³. Equivalently verify exact multiplicity one on each unit cell, with containment and the histogram checked separately.

The manuscript gives constructors for every row. Example positive controls include Q=6, S=(3,2,1), N=(6,2,38) and (6,3,30), and Q=9, S=(4,3,2), N=(1,19,19). The first two give 46 and 39 pieces. The last gives a different 39-piece profile. Negative controls include removing any piece, moving a lower corner to Q, and duplicating the position of another piece of the same size. The last mutation preserves volume and multiplicities.

## 8. Reference outputs for comparison after implementing

These figures are outputs and should never be used to prune a search.

| Quantity | E | D |
|---|---:|---:|
| Profiles after §4 | 203 | 243 |
| At 47 after §4 | 9 | 14 |
| After T(3,N) | 25 | 25 |
| At 47 after T(3,N) | 0 | 0 |

D gives 90,528 side tuples before §4. W retains 54 of the 243 profiles, of which three have total 47. The full surviving sets from E and D agree. Every one of the 25 has a geometric witness. The three capacity tests at Q=6,7,9 have 20,61,490 eligible final start vectors, respectively. The upper bounds are 11,16,9 against required counts 13,20,12.

The sizes of P1, P2, P3 are 3, 12, 25. The union of the distinct totals is

    1 8 15 20 22 27 29 34 36 38 39 41 43 45 46

For portable interchange encode a profile as the array [Q,[sides],[multiplicities]] in descending side order. Compare sets lexicographically after eliminating duplicates. The special output at 47 is the empty set for the restricted problem. No conclusion about four or more sizes follows from an empty set here.
