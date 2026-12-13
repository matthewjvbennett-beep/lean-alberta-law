import AbLaw.Rules.BcaApprovalsDirectors

/-!
# bca-approvals, wave 2: properties

Facts proved about the director-level model for every set of numbers
and documents, not only the worked examples. They are facts about the
model, not legal conclusions.
-/

namespace AbLaw.Rules.BcaApprovals.Directors

open AbLaw.Rules AbLaw.Rules.Vote AbLaw.Rules.BcaApprovals

/-! ## The rules -/

/-- `Power.all` lists every power. -/
theorem Power.all_complete (p : Power) : p ∈ Power.all := by
  cases p <;> simp [Power.all]

/-- Every clause the model relies on for a delegation limit is an
    encoded rule. -/
theorem restriction_rules_encoded :
    Power.all.all (fun p => match p.restrictionRule with
      | some id => rules.any (fun r => r.id == id)
      | none => true) = true := by
  decide

/-- Every s. 115(3) clause that is encoded limits some power: none is
    left unused. -/
theorem every_restriction_rule_is_used :
    ["bca-115-3-a", "bca-115-3-b", "bca-115-3-b1", "bca-115-3-c", "bca-115-3-d",
     "bca-115-3-e", "bca-115-3-f", "bca-115-3-g", "bca-115-3-h", "bca-115-3-i"].all
      (fun id => Power.all.any (fun p => p.restrictionRule == some id)) = true := by
  decide

/-- Every conflict exception names an encoded rule. -/
theorem exception_rules_encoded (e : ConflictException) :
    rules.any (fun r => r.id == e.ruleId) = true := by
  cases e <;> decide

/-- Which documents may displace each director-level default, as the
    quoted words allow: quorum by the articles or bylaws but not a USA
    (s. 114(2)); the bylaw power and written resolutions by all three
    (ss. 102(1), 117(1)); the conflict rule by a USA only (s. 120(10)). -/
theorem default_sources :
    allows variations "bca-114-2" .articles .displace = true ∧
    allows variations "bca-114-2" .bylaws .displace = true ∧
    allows variations "bca-114-2" .usa .displace = false ∧
    [Source.articles, .bylaws, .usa].all (fun s =>
      allows variations "bca-102-1" s .displace &&
      allows variations "bca-117-1" s .displace) = true ∧
    allows variations "bca-120-6" .articles .displace = false ∧
    allows variations "bca-120-6" .bylaws .displace = false := by decide

/-- s. 6(3): the articles or a USA, and no other document, may raise
    each wave 2 vote of shareholders or directors, except s. 211(1),
    which already needs all the directors. -/
theorem raise_sources :
    ["bca-27.1-2", "bca-102-2-confirm", "bca-180-2-b", "bca-211-2",
     "bca-27.1-1", "bca-102-1", "bca-180-2-a", "bca-187-4"].all (fun r =>
      allows variations r .articles .raiseOnly && allows variations r .usa .raiseOnly &&
      !allows variations r .bylaws .raiseOnly) = true ∧
    allows variations "bca-211-1" .articles .raiseOnly = false := by decide

/-! ## Quorum (s. 114(2), s. 114(8)) -/

/-- With no document, a quorum is exactly more than half of the
    seats: the directors in office plus the vacancies. -/
theorem quorum_default (vac appointed present : Nat) :
    quorumMet {} vac appointed present =
      some (decide (present ≤ appointed) && decide (appointed + vac < 2 * present)) := by
  unfold quorumMet
  split
  · rename_i h
    simp at h
    obtain ⟨ha, hv⟩ := h
    subst ha; subst hv
    match present with
    | 0 => decide
    | 1 => decide
    | m + 2 => simp <;> omega
  · rfl

/-- Exactly half is never a quorum by default. -/
theorem half_is_not_quorum (n : Nat) : quorumMet {} 0 (2 * n) n = some false := by
  simp [quorum_default]

/-- All the directors are always a quorum by default. -/
theorem all_present_is_quorum (n : Nat) (h : 0 < n) : quorumMet {} 0 n n = some true := by
  rw [quorum_default]; simp; omega

/-- s. 114(8): a sole director is a meeting, whatever a document says. -/
theorem sole_director (d : BoardDocs) : quorumMet d 0 1 1 = some true := by
  simp [quorumMet]

/-- A quorum fixed by the articles or bylaws is the number they fix,
    vacancies or not (more than one director). -/
theorem quorum_document (d : BoardDocs) (q vac appointed present : Nat)
    (hd : d.quorum = some q) (h : appointed ≠ 1) :
    quorumMet d vac appointed present =
      some (decide (0 < present) && decide (present ≤ appointed) && decide (q ≤ present)) := by
  simp [quorumMet, hd, h]

/-- A vacancy never makes a quorum easier to reach: a quorum with a
    vacancy is also a quorum without it. -/
theorem vacancy_never_helps (vac appointed present : Nat)
    (h : quorumMet {} vac appointed present = some true) :
    quorumMet {} 0 appointed present = some true := by
  rw [quorum_default] at h ⊢
  simp at h ⊢
  omega

/-- ss. 106(8), 111(2): the directors in office can all attend and
    still not be a quorum, once half or more of the seats are vacant. -/
theorem directors_in_office_may_lack_quorum (vac appointed : Nat) (h : appointed ≤ vac) :
    quorumMet {} vac appointed appointed = some false := by
  rw [quorum_default]
  simp
  omega

/-! ## Voting at a meeting (assumed rule) -/

/-- A resolution that passes had a quorum, a well-formed count, and
    more votes for than against. -/
theorem board_pass_needs_quorum_and_majority (d : BoardDocs) (v : BoardVote)
    (h : boardPasses d v = some true) :
    quorumMet d v.vacancies v.appointed v.present = some true ∧ v.wellFormed = true ∧
      v.votesAgainst < v.votesFor := by
  unfold boardPasses at h
  split at h
  · cases h
  · rename_i hc
    split at h
    · cases h
    · rename_i q hq
      simp at h hc
      rw [hq, h.1.2]
      exact ⟨rfl, hc.2, h.2⟩

/-- A tie fails. -/
theorem board_tie_fails (d : BoardDocs) (v : BoardVote) (h : v.votesFor = v.votesAgainst) :
    boardPasses d v ≠ some true := by
  intro hp
  have := (board_pass_needs_quorum_and_majority d v hp).2.2
  omega

/-- s. 120(6): the model passes no resolution on a count that includes
    a barred director's vote. In any resolution it passes, the votes
    cast fit within the directors present who are free to vote. (A
    count that does include such a vote gives no answer, not "fails".) -/
theorem no_pass_on_a_barred_vote (d : BoardDocs) (v : BoardVote)
    (h : boardPasses d v = some true) :
    v.votesFor + v.votesAgainst ≤ v.present - v.barredPresent := by
  have hw := (board_pass_needs_quorum_and_majority d v h).2.1
  simp [BoardVote.wellFormed] at hw
  omega

/-- A count that is not well formed gives no answer. -/
theorem ill_formed_no_answer (d : BoardDocs) (v : BoardVote) (h : v.wellFormed = false) :
    boardPasses d v = none := by
  simp [boardPasses, h]

/-- If every director present is barred, the resolution does not pass. -/
theorem all_barred_cannot_pass (d : BoardDocs) (v : BoardVote)
    (h : v.barredPresent = v.present) : boardPasses d v ≠ some true := by
  intro hp
  have h1 := no_pass_on_a_barred_vote d v hp
  have h2 := (board_pass_needs_quorum_and_majority d v hp).2.2
  omega

/-- A document with its own voting rule gives no answer. -/
theorem voting_rule_no_answer (d : BoardDocs) (v : BoardVote) (h : d.votingRule = true) :
    boardPasses d v = none := by
  simp [boardPasses, h]

/-! ## Conflicts (s. 120(6), s. 120(10)) -/

/-- A director with no interest may always vote. -/
theorem disinterested_may_vote (d : BoardDocs) (e : Option ConflictException) :
    mayVote d false e = some true := by
  simp [mayVote]

/-- An interested director may vote exactly when an exception applies
    (the partial exception in s. 120(6)(a) aside, which gives no answer). -/
theorem interested_votes_iff_exception (d : BoardDocs) (e : Option ConflictException)
    (h : d.usaConflictRule = false) (he : e ≠ some .obligationForCorporation) :
    mayVote d true e = some e.isSome := by
  simp [mayVote, h, he]

/-- An interested director with no exception may not vote. -/
theorem interested_barred (d : BoardDocs) (h : d.usaConflictRule = false) :
    mayVote d true none = some false := by
  simp [mayVote, h]

/-- s. 120(10): the conflict rule is one a USA may displace. -/
theorem conflict_rule_displaceable :
    allows variations "bca-120-6" .usa .displace = true := by decide

/-! ## Written resolutions (s. 117(1)) -/

/-- A written resolution is valid only if every director entitled to
    vote has signed. -/
theorem written_needs_all (d : BoardDocs) (entitled signed : Nat)
    (h : writtenValid d entitled signed = some true) : signed = entitled ∧ 0 < entitled := by
  unfold writtenValid at h
  split at h
  · cases h
  · simp at h
    exact ⟨h.2, h.1.2⟩

/-- One signature short is never enough, whatever the size of the
    board (contrast s. 141(2.1) for shareholders). -/
theorem written_one_short_fails (d : BoardDocs) (n : Nat) :
    writtenValid d (n + 1) n ≠ some true := by
  intro h
  have := (written_needs_all d (n + 1) n h).1
  omega

/-! ## Bylaws (s. 102) -/

/-- s. 102(4): a bylaw the shareholders did not confirm is not in
    effect once the meeting has passed, and a repeat is barred. -/
theorem unconfirmed_bylaw_ceases (d : BoardDocs) (r b : Bool) (s : BylawStage)
    (h : repeatBarred s = true) : bylawInEffect d r b s ≠ some true := by
  cases s <;> simp_all [repeatBarred, bylawInEffect] <;> split <;> simp_all

/-- No bylaw is in effect under s. 102 without a directors' resolution. -/
theorem bylaw_needs_directors (d : BoardDocs) (b : Bool) (s : BylawStage) :
    bylawInEffect d false b s ≠ some true := by
  simp [bylawInEffect]

/-- A barred repeat is not in effect until the shareholders confirm it. -/
theorem barred_repeat_waits (d : BoardDocs) (r : Bool) :
    bylawInEffect d r true .beforeNextMeeting ≠ some true := by
  simp [bylawInEffect]

/-! ## Delegation (s. 115(3), s. 121(a)) -/

/-- A power that s. 115(3) lists without qualification is never shown
    to be exercisable by a delegate; and with no document on officers'
    powers, the answer is a definite no. -/
theorem undelegable (d : BoardDocs) (w : Delegate) (p : Power) (a b : Bool)
    (h : p ∈ [Power.submitToShareholders, .fillVacancy, .appointAdditionalDirectors,
      .declareDividends, .payCommission, .approveProxyCircular,
      .approveFinancialStatements, .bylaws]) :
    delegateAuthorized d w p a b ≠ some true ∧
      (d.officerPowersVaried = false → delegateAuthorized d w p a b = some false) := by
  simp at h
  rcases h with h | h | h | h | h | h | h | h <;> subst h <;>
    cases w <;> cases a <;> cases hu : d.usaRestrictsPower <;>
    cases ho : d.officerPowersVaried <;> simp [delegateAuthorized, delegable, hu, ho]

/-- s. 121(a): the model never says yes for an officer where it would
    not for a committee. -/
theorem officer_no_more_than_committee (d : BoardDocs) (p : Power) (a b : Bool)
    (h : delegateAuthorized d .officer p a b = some true) :
    delegateAuthorized d .committee p a b = some true := by
  cases a <;> cases hu : d.usaRestrictsPower <;> cases ho : d.officerPowersVaried <;>
    cases p <;> simp_all [delegateAuthorized, delegable]

/-- A power is undelegable to a committee only where a quoted clause of
    s. 115(3) says so. -/
theorem no_limit_without_a_clause (p : Power) (h : p.restrictionRule = none) (b : Bool) :
    delegable p b = true := by
  cases p <;> simp_all [Power.restrictionRule, delegable]

/-- Nothing is authorized that the directors did not delegate. -/
theorem needs_delegation (d : BoardDocs) (w : Delegate) (p : Power) (b : Bool) :
    delegateAuthorized d w p false b = some false := by
  simp [delegateAuthorized]

/-! ## Matters the directors may approve alone -/

/-- s. 27.1(2): with more than one class, a directors' resolution
    changes nothing. -/
theorem split_multi_class_ignores_board (d : BoardDocs) (n : Nat) (h : 2 ≤ n) (b : Bool)
    (ts : List Tally) : splitApproved d n b ts = splitApproved d n false ts := by
  unfold splitApproved
  have h0 : (n == 0) = false := by simp; omega
  have h1 : (n == 1) = false := by simp; omega
  simp [h0, h1]

/-- ss. 27.1(2), 211(2): one class below 2/3 means the class votes are
    not shown to pass. -/
theorem class_veto (d : BoardDocs) (n : Nat) (ts : List Tally) (t : Tally) (ht : t ∈ ts)
    (hf : passes twoThirds t = false) : eachClassPasses d n ts ≠ some true := by
  unfold eachClassPasses
  split
  · simp
  · simp [allPass]
    intro _ _
    exact ⟨t, ht, hf⟩

/-- A class with no tally means the class votes are not shown to pass:
    every issued class must vote. -/
theorem every_class_votes (d : BoardDocs) (n : Nat) (ts : List Tally) (h : ts.length ≠ n) :
    eachClassPasses d n ts ≠ some true := by
  unfold eachClassPasses
  split
  · simp
  · simp
    intro _ hl
    exact absurd hl h

/-- s. 6(3): where a document raises the shareholders' vote, wave 2
    gives no answer on that vote, never a yes on the Act's threshold. -/
theorem raised_votes_no_answer (d : BoardDocs) (h : d.shareholderVotesRaised = true) :
    (∀ t, specialPasses d t = none) ∧ (∀ n ts, eachClassPasses d n ts = none) := by
  constructor
  · intro t; simp [specialPasses, h]
  · intro n ts; simp [eachClassPasses, h]

/-- s. 211(1): dissolution by the directors needs every director, and
    is not available once shares are issued. -/
theorem director_dissolution_needs_all (d : BoardDocs) (s p l : Bool) (a r : Nat)
    (h : dissolvedByDirectors d s p l a r = true) : r = a ∧ s = false := by
  simp [dissolvedByDirectors] at h
  exact ⟨h.2, h.1.1.1.1.2⟩

/-- ss. 101(1), 146(7): where a USA has taken the power from the
    directors, nothing the directors or a delegate do suffices. -/
theorem usa_restriction_blocks_board (d : BoardDocs) (h : d.usaRestrictsPower = true) :
    (∀ v, boardPasses d v ≠ some true) ∧
    (∀ e s, writtenValid d e s ≠ some true) ∧
    (∀ w p a b, delegateAuthorized d w p a b = some false) ∧
    (∀ b ts, splitApproved d 1 b ts = some false) ∧
    (∀ b, restatementApproved d true b none = some false) ∧
    (∀ s p l a r, dissolvedByDirectors d s p l a r = false) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro v; unfold boardPasses; split
    · simp
    · split <;> simp [h]
  · intro e s; unfold writtenValid; split <;> simp [h]
  · intro w p a b; simp [delegateAuthorized, h]
  · intro b ts; simp [splitApproved, h]
  · intro b; simp [restatementApproved, h]
  · intro s p l a r; simp [dissolvedByDirectors, h]

end AbLaw.Rules.BcaApprovals.Directors
