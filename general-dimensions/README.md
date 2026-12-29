# The first gaps in cubical dissections

**Ivaj · 29 December 2026 · Research preprint on Erdős #769**

[Paper (PDF)](output/pdf/E769-general-gap.pdf) · [Text source](Manuscript.txt) · [Proof checks and limitations](AUDIT.md) · [Checksums](SHA256SUMS)

For finite dissections of the unit cube into positive homothetic cubes, let $c(d)$ be the least integer such that every count $K\ge c(d)$ is attainable. Include the trivial count 1. Put $b=2^d$ and $G=3^d$.

**Theorem A, written proof.** For $d\ge 2048$,

$$c(d)\ge 3^d+2^d-1.$$

The complete list **below** $G+b-1$ consists of $1+j(b-1)$ in range for nonnegative integers $j$, together with $G-b+1$ and $G$. The first three distinct counts allowing a side other than a reciprocal power of two are $G-b+1$, $G$ and $G+b-1$. The first forces a grid of thirds with one block of $2^d$ cells merged. The missing count immediately before the third gives the cutoff bound. Here *binary* means exactly $2^{-i}$ for an integer $i\ge0$. A side such as $3/4$ is nonbinary in this terminology.

**Theorem B, computer-assisted proof.** For $d\ge2$, if a prime $p\ge5$ divides the **least** common denominator $Q$ of the sides, then $K\ge 11^{(d-2)/2}$. The arithmetic consequence below that bound concerns the number $Z$ of **tiles** whose reduced numerator is divisible by a prime $p\ge5$ with $p-1\mid d$. Then $Z\equiv K-1\pmod{p^{1+v_p(d)}}$. A restriction to denominators supported on 2 and 3 still permits other primes in numerators.

Theorem A improves the [earlier bound](https://github.com/Ivaj1/erdos-769-cube-dissection/tree/4f4565859d1b8fc33e2d70772e3c6db16c37f970) of $\lceil3^d/18\rceil$ for large dimensions. The unconditional exponential base remains 3. Theorem B applies only to the stated class. The growth of the general cutoff and Erdős's separate question for prime $d+1$ remain open here. Both proofs are independent of the [dimension-three argument](../SOLUTION.md).

OpenAI Codex assisted with the research, writing, implementation and checks, including a second implementation in a separate session. Neither human peer review nor a proof-assistant verification is claimed.

## Reproduce from this directory

Use CPython 3.10 or newer with assertions enabled. The first two commands need no Python packages outside the standard library. The third uses Bash, a C++20 compiler with the undefined-behaviour sanitizer and the same Python prerequisites. All checks run offline. The verification environment used CPython 3.12.14 and GCC 14.2.

```sh
sha256sum -c SHA256SUMS
python3 -B replay.py
bash verifier/replay.sh
```

The two programs use temporary directories. A failed command, failed comparison or interrupted run provides no exclusion. The manuscript is the proof of A. The endpoint checks illustrate and check constants in that proof. They do not replace the uniform inequalities. For B, the paper proves the geometric reductions, and the programs check the finite assertion in Sections 16–18.

### Original Python calculation

* [constants.py](constants.py) checks rational bounds on exponential series, tail ratios, the final count alternatives, cell coverage and modular controls. Its reference is [constants.txt](constants.txt).
* [projscan.py](projscan.py) enumerates endpoint events. [inspectres.py](inspectres.py) solves the grounded Laplacian systems. [sieve.py](sieve.py) tests masks, pairs the two projections and checks forced equalities. Its [output](sieve.txt) lists all 63 retained axes. Each record gives the ordered intervals, prime, normalized differences, translated residues and allowed masks, in that order.
* [witnesses.py](witnesses.py) shares the matching generator and reconstructs exact equalities by rational elimination. Each of the 1,268 lines in [certs.jsonl](certs.jsonl) is an array `[i,j,f,a,b,k,c]` with zero-based indices. For records i and j, f permutes the second axis into the first axis order. The coefficients c combine rows of $[X\mid -Y_f]$ into $k[X_a-X_b\mid0]$, where $k>0$ and the first-axis residues differ at a and b.
* [crosscheck.py](crosscheck.py) reads these data, verifies the integer identities and enumerates all compatible labelled matches on the 63 records without the symmetry reduction. Its reference is [labelled.txt](labelled.txt).

The driver compares fresh outputs byte for byte. To run the underlying commands separately, use a scratch directory for the outputs.

```sh
python3 -B constants.py
python3 -B sieve.py > fresh.txt
python3 -B witnesses.py fresh.txt > fresh.jsonl
python3 -B crosscheck.py fresh.txt fresh.jsonl
```

The optional `python3 -B sieve.py --full` omits the early width check on closed intervals. The final width test always applies. The second implementation below traverses all orders before testing widths.

### Separate calculation

[orders.cpp](verifier/orders.cpp) enumerates multigraphs by start-rank multiplicities and counts spanning forests directly. [pairs.cpp](verifier/pairs.cpp) visits all 5,425,808 residue-compatible permutations on those fresh records, without checking partial strips. [identities.py](verifier/identities.py) compares orders and masks, verifies the exact orbit multiplicities and checks the endpoint equations by two methods. [estimates.py](verifier/estimates.py) encloses logarithms by rational series and checks the tail estimates. [Recorded outputs](verifier/evidence/) are compared on every run.

### Optional typesetting

Run `python3 render.py` in a copy with ReportLab and DejaVu Sans, Sans Bold, Sans Oblique and Serif Bold. Set `DEJAVU_DIR` to their directory if necessary. The shipped PDF used ReportLab 4.4.9. Other font or renderer versions can change the PDF checksum. Typesetting is separate from both checks.
