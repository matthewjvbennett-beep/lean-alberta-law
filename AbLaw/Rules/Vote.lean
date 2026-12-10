/-!
# AbLaw.Rules.Vote: counting votes against a threshold

Generic machinery for approval rules: a threshold, a tally, whether
the tally meets the threshold, the written-resolution routes, and a
quorum count. Nothing here is specific to one Act; a rules block
states which threshold a provision sets and quotes the words.

Modelling choices, stated plainly (MODEL.md, "Rules layer"):

- Votes and shares are whole numbers. Fractional shares are outside
  the model.
- "Votes cast" is votes for plus votes against. Abstentions are
  recorded but are not votes cast.
- A resolution needs at least one vote cast to pass at a meeting.
- A threshold is an exact fraction `num/den` of the votes cast,
  compared by cross-multiplication, so there is no rounding. A
  `strict` threshold must be exceeded ("a majority"); a non-strict
  one may be met exactly ("not less than 2/3").

The theorems are facts about this counting model, proved for every
tally, not legal conclusions.
-/

namespace AbLaw.Rules.Vote

/-- A fraction `num/den` of the votes cast. `strict` means the votes
    in favour must exceed the fraction; otherwise meeting it exactly
    is enough. -/
structure Threshold where
  num : Nat
  den : Nat
  strict : Bool
  deriving DecidableEq, Repr

/-- More than half of the votes cast. -/
def majority : Threshold := ⟨1, 2, true⟩

/-- Not less than two thirds of the votes cast. -/
def twoThirds : Threshold := ⟨2, 3, false⟩

/-- The result of a counted vote. -/
structure Tally where
  votesFor : Nat
  votesAgainst : Nat
  abstain : Nat := 0
  deriving DecidableEq, Repr

/-- Votes cast: for plus against. -/
def Tally.cast (t : Tally) : Nat := t.votesFor + t.votesAgainst

/-- Whether a tally meets a threshold. -/
def passes (th : Threshold) (t : Tally) : Bool :=
  decide (0 < t.cast) &&
    (if th.strict then decide (th.num * t.cast < th.den * t.votesFor)
     else decide (th.num * t.cast ≤ th.den * t.votesFor))

/-- Every tally in a list meets the threshold: the shape of a
    requirement that each of several classes approve separately. -/
def allPass (th : Threshold) (ts : List Tally) : Bool := ts.all (passes th)

/-- Signatures on a written resolution, counted in shares (the
    unit the written-resolution provisions use). -/
structure Signed where
  sharesEntitled : Nat
  sharesSigned : Nat
  deriving DecidableEq, Repr

/-- Signed by the holders of every share entitled to vote. -/
def signedByAll (s : Signed) : Bool :=
  decide (0 < s.sharesEntitled) && s.sharesSigned == s.sharesEntitled

/-- Signed by the holders of at least `num/den` of the shares
    entitled to vote. -/
def signedByFraction (num den : Nat) (s : Signed) : Bool :=
  decide (0 < s.sharesEntitled) &&
    decide (num * s.sharesEntitled ≤ den * s.sharesSigned) &&
    decide (s.sharesSigned ≤ s.sharesEntitled)

/-- Quorum by shares: the shares present exceed `num/den` of the
    shares entitled to vote (`strict`), or at least meet it. -/
def quorumMet (th : Threshold) (sharesEntitled sharesPresent : Nat) : Bool :=
  if th.strict then decide (th.num * sharesEntitled < th.den * sharesPresent)
  else decide (th.num * sharesEntitled ≤ th.den * sharesPresent)

/-! ## Properties of the counting model -/

/-- A vote that meets two thirds also has a majority. -/
theorem twoThirds_implies_majority (t : Tally)
    (h : passes twoThirds t = true) : passes majority t = true := by
  simp [passes, twoThirds, majority, Tally.cast] at *
  omega

/-- Abstentions never change the result. -/
theorem abstain_irrelevant (th : Threshold) (t : Tally) (n : Nat) :
    passes th { t with abstain := n } = passes th t := by
  simp [passes, Tally.cast]

/-- More votes in favour never turn a majority into a failure. -/
theorem majority_mono_for (t : Tally) (k : Nat)
    (h : passes majority t = true) :
    passes majority { t with votesFor := t.votesFor + k } = true := by
  simp [passes, majority, Tally.cast] at *
  omega

/-- More votes in favour never turn a two-thirds vote into a failure. -/
theorem twoThirds_mono_for (t : Tally) (k : Nat)
    (h : passes twoThirds t = true) :
    passes twoThirds { t with votesFor := t.votesFor + k } = true := by
  simp [passes, twoThirds, Tally.cast] at *
  omega

/-- A vote with no votes against, and at least one for, meets both
    thresholds. -/
theorem unopposed_passes (t : Tally) (h0 : t.votesAgainst = 0)
    (h1 : 0 < t.votesFor) :
    passes majority t = true ∧ passes twoThirds t = true := by
  simp [passes, majority, twoThirds, Tally.cast]
  omega

/-- With no votes cast, nothing passes. -/
theorem no_votes_fails (th : Threshold) (t : Tally)
    (h : t.cast = 0) : passes th t = false := by
  simp [passes, h]

/-- Class veto: if every class must pass and one class fails, the
    whole fails, whatever the other classes did. -/
theorem one_failure_fails (th : Threshold) (ts : List Tally) (t : Tally)
    (hmem : t ∈ ts) (hfail : passes th t = false) : allPass th ts = false := by
  cases hall : allPass th ts with
  | false => rfl
  | true =>
    have := (List.all_eq_true.mp hall) t hmem
    rw [hfail] at this
    cases this

/-- Signed by all implies signed by two thirds of the shares. -/
theorem signedByAll_implies_twoThirds (s : Signed)
    (h : signedByAll s = true) : signedByFraction 2 3 s = true := by
  simp [signedByAll, signedByFraction] at *
  omega

/-- When each share has one vote, signatures from holders of two
    thirds of the shares would carry a two-thirds vote at a meeting
    at which the signers vote for and any others vote against. -/
theorem signedTwoThirds_carries_meeting (s : Signed)
    (h : signedByFraction 2 3 s = true) :
    passes twoThirds
      { votesFor := s.sharesSigned,
        votesAgainst := s.sharesEntitled - s.sharesSigned } = true := by
  simp [signedByFraction, passes, twoThirds, Tally.cast] at *
  omega

/-! ## Boundary cases, checked by the kernel -/

theorem majority_51_49 : passes majority ⟨51, 49, 0⟩ = true := by decide
theorem majority_tie_fails : passes majority ⟨50, 50, 0⟩ = false := by decide
theorem twoThirds_exact : passes twoThirds ⟨200, 100, 0⟩ = true := by decide
theorem twoThirds_one_short : passes twoThirds ⟨199, 101, 0⟩ = false := by decide
theorem twoThirds_with_abstentions : passes twoThirds ⟨60, 30, 500⟩ = true := by decide

/-- A majority that is not two thirds: the converse of
    `twoThirds_implies_majority` fails. -/
theorem majority_not_twoThirds :
    passes majority ⟨60, 40, 0⟩ = true ∧ passes twoThirds ⟨60, 40, 0⟩ = false := by decide

/-- 99% overall with one class failing. -/
theorem class_veto_witness :
    allPass twoThirds [⟨9900, 0, 0⟩, ⟨60, 40, 0⟩] = false ∧
    passes twoThirds ⟨9960, 40, 0⟩ = true := by decide

theorem quorum_half_is_not_majority : quorumMet majority 1000 500 = false := by decide
theorem quorum_one_over_half : quorumMet majority 1000 501 = true := by decide

end AbLaw.Rules.Vote
