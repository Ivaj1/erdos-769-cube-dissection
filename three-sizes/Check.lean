/-  Independent arithmetic certificate, Lean 4.9.0, standard toolchain only.
    The geometric implications of the tests are proved in the manuscript.
    "native_decide" evaluates the closed, finite specifications below.
    No reading of external tables and no input from the C++ or Python code. -/
import Lean
set_option autoImplicit false
set_option maxHeartbeats 1000000

namespace ThreeSizes
structure Triple where
  a : Nat
  b : Nat
  c : Nat
  deriving BEq, Repr, DecidableEq, Inhabited
structure Board where
  edge : Nat
  sizes : Triple
  number : Triple
  deriving BEq, Repr, DecidableEq, Inhabited

def total (m : Triple) := m.a + m.b + m.c
def box (q : Nat) (d : Nat) (s m : Triple) : Bool :=
  m.a ≤ (q/s.a)^d && m.a+m.b ≤ (q/s.b)^d && total m ≤ (q/s.c)^d

def two : List Nat := Id.run do
  let mut out := []
  for x in [1:4] do
    for r in [2:9] do
      let q := x*r
      for y in [1:q] do
        if y == x || x+y > q || Nat.gcd x y != 1 then continue
        for t in [1:48/x^3+1] do
          if t*y^3 ≥ r^3 then continue
          let k := r^3-t*y^3+t*x^3
          if k ≤ 47 && t*x^3 ≤ (q/y)^3 && k ≤ (q/(min x y))^3 then
            if !out.contains k then out := k :: out
  return out

def addProfiles (d r x y z : Nat) (allCases : List Board) : List Board := Id.run do
  let q := r*x
  let s : Triple := if d==0 then ⟨x,y,z⟩ else if d==1 then ⟨y,x,z⟩ else ⟨y,z,x⟩
  let a := s.a
  let b := s.b
  let c := s.c
  if !(0<c && c<b && b<a && a+b ≤ q && q<4*a && q<9*b) then return allCases
  if (d !=0 && q%a==0) || (d==2 && q%b==0) then return allCases
  let va := a^3
  let vb := b^3
  let vc := c^3
  let mut ans := allCases
  for i in [1:(q/a)^3+1] do
    let rest := q^3-i*va
    if rest < vb+vc || rest > (47-i)*vb then continue
    for j in [1:min (46-i) ((q/b)^3-i)+1] do
      if j*vb ≥ rest then break
      let rem := rest-j*vb
      if rem%vc != 0 then continue
      let m : Triple := ⟨i,j,rem/vc⟩
      if total m > 47 || !(box q 3 s m) then continue
      if d==2 && m.c < r then continue
      if i*a^2 + j*b^2 + m.c*c^2 < 2*q^2 then continue
      let entry : Board := ⟨q,s,m⟩
      if !ans.contains entry then ans := entry :: ans
  return ans

def generate : List Board := Id.run do
  let mut out := []
  for d in [0:3] do
    let (mx,my,mz) := if d==0 then (3,8,45) else if d==1 then (8,3,45) else (45,3,8)
    for r in [2:mx+1] do
      for i in [0:4] do
        for j in [0:4-i] do
          if i+j == 0 then continue
          for k in [1:r+1] do
            if r>3 && i+j+r-k>3 then continue
            for u in [0:my+1] do
              for v in [0:mz+1] do
                if i*v == j*u then continue
                for h in [1:r+1] do
                  let (x,y,z) := if i*v>j*u then (i*v-j*u,k*v-j*h,i*h-k*u)
                                else (j*u-i*v,j*h-k*v,k*u-i*h)
                  if y ≤ z || z==0 then continue
                  let g := Nat.gcd x (Nat.gcd y z)
                  out := addProfiles d r (x/g) (y/g) (z/g) out
  return out

def leq (x y : Triple) : Bool := x.a ≤ y.a && x.b ≤ y.b && x.c ≤ y.c
def sub (x y : Triple) : Triple := ⟨x.a-y.a,x.b-y.b,x.c-y.c⟩
def zero : Triple := ⟨0,0,0⟩

-- In the next layer we already owe one unit for each start in
-- the preceding s-1 layers, for each separate side s.
def future (s : Triple) (past : List Triple) : Triple :=
  ⟨(past.take (s.a-1)).foldl (fun n m => n + m.a) 0,
   (past.take (s.b-1)).foldl (fun n m => n + m.b) 0,
   (past.take (s.c-1)).foldl (fun n m => n + m.c) 0⟩

def tileFlow (s : Triple) (options : List Triple) :
    Nat → Triple → List Triple → Bool
  | 0, m, _ => m == zero
  | t+1, m, past =>
    let due := future s past
    options.any fun o =>
      if !leq due o then false else
      let new := sub o due
      leq new m && (new.a==0 || s.a≤t+1) && (new.b==0 || s.b≤t+1)
        && (new.c==0 || s.c≤t+1) && tileFlow s options t (sub m new) (new::past)

def incidence (q : Nat) (s m : Triple) (opts : List Triple) : Bool :=
  !opts.isEmpty && opts.any (fun x => x.a*q ≥ s.a*m.a)
   && opts.any (fun x => x.b*q ≥ s.b*m.b)
   && opts.any (fun x => x.c*q ≥ s.c*m.c)
   && opts.any (fun x => x.a*q ≤ s.a*m.a)
   && opts.any (fun x => x.b*q ≤ s.b*m.b)
   && opts.any (fun x => x.c*q ≤ s.c*m.c)
   && tileFlow s opts q m []

def options (q : Nat) (s m : Triple) (d : Nat) : List Triple := Id.run do
  let mut out := []
  for i in [0:m.a+1] do
    for j in [0:m.b+1] do
      let used := i*s.a^d + j*s.b^d
      if used > q^d then break
      let rest := q^d-used
      if rest % s.c^d != 0 then continue
      let k := rest / s.c^d
      if k ≤ m.c then out := ⟨i,j,k⟩ :: out
  return out

def passes (b : Board) : Bool :=
  let q := b.edge
  let s := b.sizes
  let m := b.number
  let allowed := (options q s m 2).filter fun a =>
    incidence q s a (options q s a 1)
  incidence q s m allowed

def projected : List Board := generate.filter passes
def counts : List Nat := (List.range 48).filter fun k =>
  [1,8,27].contains k || two.contains k || projected.any (fun b => total b.number == k)

def target := [1,8,15,20,22,27,29,34,36,38,39,41,43,45,46]
theorem computed : counts = target := by native_decide
theorem excludes47 : 47 ∉ counts := by rw [computed]; decide

-- Direct integer certificates.  The decision test below checks the full set
-- of unit cells in the board and the number of different positive sizes.
structure Tile where
  pos : Triple
  side : Nat
  deriving BEq, Repr, DecidableEq
structure Witness where
  q : Nat
  tiles : List Tile
  deriving Repr

def grid (q : Nat) : List Triple := Id.run do
  let mut v := []
  for x in [0:q] do
    for y in [0:q] do
      for z in [0:q] do
        v := (⟨x,y,z⟩ : Triple) :: v
  return v

def hit (c : Tile) (p : Triple) : Bool :=
  leq c.pos p && p.a < c.pos.a + c.side &&
    p.b < c.pos.b+c.side && p.c < c.pos.c+c.side

def valid (w : Witness) : Bool :=
  w.q > 0 && (w.tiles.map Tile.side).eraseDups.length ≤ 3 &&
  w.tiles.all (fun c =>
    c.side > 0 && max c.pos.a (max c.pos.b c.pos.c) + c.side ≤ w.q) &&
  (grid w.q).all (fun p => (w.tiles.filter (fun c => hit c p)).length == 1)

def fillUnits (q : Nat) (big : List Tile) : Witness :=
  ⟨q, big ++ ((grid q).filter fun p => !big.any (fun c => hit c p)).map (fun p => ⟨p,1⟩)⟩

def equalGrid (n s : Nat) : List Tile :=
  (grid n).map (fun p => ⟨⟨p.a*s,p.b*s,p.c*s⟩,s⟩)

def arc (n : Nat) : Witness :=
  let six := (equalGrid 2 3).filter fun e => e.pos.b != 0 || e.pos.c != 0
  let line : List Tile := (List.range n).map (fun i => ⟨⟨i*2,0,0⟩,2⟩)
  fillUnits 6 (six ++ line)

def witnesses : List Witness :=
  [fillUnits 1 [], fillUnits 2 [], fillUnits 3 [],
   fillUnits 3 [⟨zero,2⟩], fillUnits 4 [⟨zero,3⟩],
   fillUnits 6 ((equalGrid 3 2).drop 1), fillUnits 6 ((equalGrid 3 2).drop 2),
   arc 2, arc 3, fillUnits 8 ((equalGrid 2 3) ++ ((equalGrid 4 2).filter fun e =>
     max e.pos.a (max e.pos.b e.pos.c) ≥ 6))] ++
  ((List.range 5).map fun j => fillUnits 4 ((equalGrid 2 2).drop (j+1)))

def positive : List Nat :=
  (List.range 48).filter fun k =>
    witnesses.any fun w => w.tiles.length == k && valid w

theorem positiveComputed : positive = target := by native_decide
theorem exactArithmetic : counts = positive := computed.trans positiveComputed.symm

theorem witnessesForListed (k : Nat) (hk : k ∈ target) :
    ∃ w, w ∈ witnesses ∧ w.tiles.length = k ∧ valid w = true := by
  rw [←positiveComputed] at hk
  have h := List.any_eq_true.mp (List.mem_filter.mp hk).2
  obtain ⟨w, hw, hw'⟩ := h
  exact ⟨w, hw, by simpa using hw'⟩

theorem noBoard47 (b : Board) (h : b ∈ generate) (hp : passes b = true) :
    total b.number ≠ 47 := by
  intro he
  apply excludes47
  apply List.mem_filter.mpr
  refine ⟨by decide, ?_⟩
  apply (Bool.or_eq_true _ _).mpr
  right
  exact List.any_eq_true.mpr ⟨b, List.mem_filter.mpr ⟨h,hp⟩, by simp [he]⟩

-- Full three-size profile realization.  These checks are additional to
-- checking the spectrum totals, which used a smaller list of witnesses.
def apart (p t : Tile) : Bool :=
  p.pos.a+p.side ≤ t.pos.a || t.pos.a+t.side ≤ p.pos.a ||
  p.pos.b+p.side ≤ t.pos.b || t.pos.b+t.side ≤ p.pos.b ||
  p.pos.c+p.side ≤ t.pos.c || t.pos.c+t.side ≤ p.pos.c

def octantRemainder (u v s : Nat) : List Tile :=
  (equalGrid (u/s) s).filter fun t => max t.pos.a (max t.pos.b t.pos.c) ≥ v

def realize (b : Board) : Witness := Id.run do
  let q := b.edge
  let x := b.sizes.a
  let y := b.sizes.b
  if b.sizes.c == 2 && q == 9 then
    return ⟨9, [⟨zero,4⟩] ++ octantRemainder 9 6 3 ++ octantRemainder 6 4 2⟩
  if b.sizes.c == 2 && q == 12 then
    let big := (equalGrid 2 6).filter fun t => t.pos.a != 0 || t.pos.b != 0
    let small := (equalGrid 3 2).map fun t => {t with pos := ⟨t.pos.a,t.pos.b,t.pos.c+6⟩}
    return ⟨12, big ++ equalGrid 2 3 ++ small⟩
  let big := if q%x==0 then (equalGrid (q/x) x).take b.number.a else [⟨zero,x⟩]
  let medium := (equalGrid (q/y) y).filter fun t => big.all (apart t)
  return fillUnits q (big ++ medium.take b.number.b)

def matchesProfile (b : Board) : Bool :=
  let w := realize b
  let count (s : Nat) := (w.tiles.filter (fun t => t.side == s)).length
  w.q == b.edge && valid w && total b.number == w.tiles.length &&
    count b.sizes.a == b.number.a && count b.sizes.b == b.number.b &&
    count b.sizes.c == b.number.c && b.sizes.a > b.sizes.b && b.sizes.b > b.sizes.c

theorem realizedProfiles : projected.all matchesProfile = true := by native_decide
theorem realizesEach (b : Board) (hb : b ∈ projected) :
    matchesProfile b = true := List.all_eq_true.mp realizedProfiles b hb

def row (b : Board) : List Nat :=
  [b.edge,b.sizes.a,b.sizes.b,b.sizes.c,b.number.a,b.number.b,b.number.c]

def specialRows : List (List Nat) :=
  (generate.filter (fun b => total b.number == 47)).map row

theorem nineRows : specialRows =
    [[11,5,3,1,7,16,24], [7,3,2,1,6,20,21], [10,4,3,2,3,24,20],
     [8,5,3,2,1,1,45], [12,8,3,1,1,45,1], [15,5,3,1,26,4,17],
     [9,3,2,1,23,12,12], [12,4,3,2,16,24,7], [6,3,2,1,3,13,31]] := by
  native_decide

theorem profileNumbers : generate.length = 203 ∧ projected.length = 25 := by
  native_decide

-- Printable audit trail. Sorting and comparing with the other calculation
-- is optional. The theorem statements do not use this output.
#eval generate.length
#eval specialRows
#eval projected.length
#eval projected.map row
#eval counts
#print axioms nineRows
#print axioms profileNumbers
#print axioms realizedProfiles
#print axioms realizesEach
#print axioms computed
#print axioms excludes47
#print axioms noBoard47
#print axioms positiveComputed
#print axioms exactArithmetic
#print axioms witnessesForListed
end ThreeSizes

