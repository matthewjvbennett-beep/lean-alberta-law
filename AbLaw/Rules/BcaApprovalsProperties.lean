import AbLaw.Rules.BcaApprovalsEffective

/-!
# bca-approvals: properties

Facts proved about the encoding for every matter, every set of
documents and every set of facts, not only the worked examples. They
are facts about the model, not legal conclusions. Each theorem states
its assumptions; the provision it reflects is named in its comment.
-/

namespace AbLaw.Rules.BcaApprovals

open AbLaw.Rules AbLaw.Rules.Vote

/-! ## The matters and the rules -/

/-- `Matter.all` lists every matter. -/
theorem Matter.all_complete (m : Matter) : m ∈ Matter.all := by
  cases m <;> simp [Matter.all]

/-- Every matter's requirement names a rule that is encoded. -/
theorem every_matter_has_a_rule :
    Matter.all.all (fun m => rules.any (fun r => r.id == (required m).ruleId)) = true := by
  decide

/-- Every rule that states an adoption test or a board-level power
    is the rule of some matter: none is left unused. -/
theorem every_approval_rule_is_used :
    ["bca-173-1", "bca-183-5", "bca-184-1", "bca-189-4", "bca-190-6", "bca-109-1",
     "bca-103-1", "bca-106-4"].all
      (fun id => Matter.all.any (fun m => (required m).ruleId == id)) = true := by
  decide

/-- s. 191(1): every matter that gives a dissent right requires a
    special resolution. -/
theorem dissent_implies_special (m : Matter) (h : (required m).dissent = true) :
    (required m).level = .special := by
  cases m <;> simp [required] at h ⊢

/-- The converse fails: an amendment outside s. 191(1), such as a
    change of name, needs a special resolution and gives no dissent
    right. -/
theorem special_without_dissent :
    (required .amendOther).level = .special ∧ (required .amendOther).dissent = false := by
  decide

/-- ss. 184, 191(1)(c): a short-form amalgamation needs no
    shareholder resolution and gives no dissent right, whatever the
    documents provide. -/
theorem short_form_no_shareholder_vote (d : Docs) :
    (effective .amalgamationShort d).body ≠ .shareholders ∧
    (effective .amalgamationShort d).thresholds = [] ∧
    (effective .amalgamationShort d).req.dissent = false := by
  refine ⟨?_, rfl, rfl⟩
  simp only [effective]
  split <;> simp [required]

/-! ## Where every share votes (ss. 183(3), 189(3), 190(4)) -/

/-- Where the Act gives every share a vote, whether a class votes by
    its own terms makes no difference to the count. -/
theorem votesByTerms_irrelevant (r : Requirement) (h : r.allSharesVote = true)
    (cs : List ClassTally) (b : Bool) :
    generalTally r (cs.map (fun c => { c with votesByTerms := b })) = generalTally r cs := by
  have hf : ∀ (l : List ClassTally), l.filter (fun _ => true) = l := by
    intro l
    induction l <;> simp_all [List.filter]
  simp [generalTally, h, hf, List.map_map, Function.comp_def]

/-- The matters on which every share votes. -/
theorem all_shares_vote_matters :
    Matter.all.filter (fun m => (required m).allSharesVote) =
      [.amalgamationLong, .continuanceOut, .saleOfProperty] := by
  decide

/-! ## Class votes (ss. 176(4), 183(4), 190(5)-(6)) -/

/-- If a class or series entitled to vote separately fails the
    threshold, the matter is not adopted at that threshold, whatever
    the other shareholders did. -/
theorem class_veto (r : Requirement) (th : Threshold) (cs : List ClassTally)
    (t : Tally) (hmem : t ∈ separateTallies r cs) (hfail : passes th t = false) :
    adoptedAt r th cs = false := by
  simp [adoptedAt, one_failure_fails th _ t hmem hfail]

/-- s. 189: a continuance has no separate class vote, so the
    `separateVote` input is ignored. -/
theorem continuance_no_class_vote (cs : List ClassTally) :
    separateTallies (required .continuanceOut) cs = [] := by
  rfl

/-! ## What the documents can and cannot change -/

/-- With no documents, the effective requirement is the Act's: same
    body, and the Act's threshold alone. -/
theorem empty_docs_statutory (m : Matter) :
    (effective m Docs.empty).body = (required m).body ∧
    (effective m Docs.empty).thresholds = (levelThreshold (required m).level).toList := by
  cases m <;> decide

/-- The documents do not change the Act's requirement record (who
    votes under the Act, the class-vote rule, the s. 191(1) dissent
    right). Share terms set by the articles enter as inputs
    (`votesByTerms`), not here. -/
theorem docs_leave_requirement (m : Matter) (d : Docs) :
    (effective m d).req = required m := rfl

/-- A shareholder matter stays with the shareholders whatever the
    documents provide. (A USA's own rule for removing directors is
    outside this: there the model gives no answer, see
    `usa_removal_rule_no_answer`.) -/
theorem shareholder_matter_stays (m : Matter) (d : Docs)
    (h : (required m).body = .shareholders) :
    (effective m d).body = .shareholders := by
  cases m <;> simp [required] at h <;> simp [effective, required]

/-- The Act's threshold is always the first test: the documents add
    tests, they never remove the Act's (no lowering). -/
theorem statutory_threshold_remains (m : Matter) (d : Docs) (th : Threshold)
    (h : levelThreshold (required m).level = some th) :
    (effective m d).thresholds = th :: docThresholds m d := by
  simp [effective, h]

/-- A document's own rule in place of the Act's gives no answer,
    not an approval. -/
theorem approved_some (m : Matter) (d : Docs) (f : Facts) (b : Bool)
    (h : approved m d f = some b) : approvedCore m d f = some b := by
  unfold approved at h
  split at h
  · cases h
  · exact h

/-- s. 109(1): where a USA states its own rule for removing
    directors, the model gives no answer. -/
theorem usa_removal_rule_no_answer (d : Docs) (f : Facts)
    (h : d.usaRemovalRule = true) : approved .removeDirector d f = none := by
  have hv : allows variations "bca-109-1" .usa .displace = true := by decide
  simp [approved, unanswerable, hv, h]

/-- s. 103(1): where the articles or bylaws restrict borrowing, the
    model gives no answer. -/
theorem borrowing_restriction_no_answer (d : Docs) (f : Facts)
    (h : d.borrowingRestricted = true) : approved .borrow d f = none := by
  have hv : allows variations "bca-103-1" .articles .displace = true := by decide
  simp [approved, unanswerable, hv, h]

/-- So a shareholder matter approved under any documents is also
    adopted on the Act's own test (s. 6(3) raises, nothing lowers). -/
theorem approved_meets_statutory (m : Matter) (d : Docs) (f : Facts) (th : Threshold)
    (hb : (required m).body = .shareholders)
    (hl : levelThreshold (required m).level = some th)
    (ha : approved m d f = some true) :
    adoptedAt (required m) th f.classes = true := by
  have hbody := shareholder_matter_stays m d hb
  have hth := statutory_threshold_remains m d th hl
  have hreq := docs_leave_requirement m d
  have hc := approved_some m d f true ha
  simp only [approvedCore, hbody, hth, hreq, List.all_cons, Option.some.injEq,
    Bool.and_eq_true] at hc
  exact hc.1

/-- s. 6(4): a clause in the articles on the vote to remove a
    director changes nothing. -/
theorem articles_cannot_raise_removal (d : Docs) (x : List (Matter × Threshold)) :
    docThresholds .removeDirector { d with articlesVotes := x } =
      docThresholds .removeDirector d := by
  have h : allows variations "bca-109-1" .articles .raiseOnly = false := by decide
  simp [docThresholds, required, h]

/-- A USA clause on the vote to remove a director does add a test
    (s. 6(3); s. 109(1) is subject to a USA). -/
theorem usa_can_raise_removal :
    docThresholds .removeDirector { usaVotes := [(.removeDirector, ⟨3, 4, false⟩)] } =
      [⟨3, 4, false⟩] := by
  decide

/-- The directors' matters carry no vote threshold from the
    documents in this model. -/
theorem board_matters_have_no_threshold (m : Matter) (d : Docs)
    (h : (required m).level = .board) : (effective m d).thresholds = [] := by
  simp [effective, h, levelThreshold]

/-! ## Unanimous shareholder agreement (ss. 101(1), 146(1)(c), 146(7)) -/

/-- If a USA restricts a directors' power over a matter, the
    approving body is the shareholders under the USA. -/
theorem usa_transfers_directors_power (m : Matter) (d : Docs)
    (hb : (required m).body = .directors) (hr : d.usaRestricts.contains m = true) :
    (effective m d).body = .usaShareholders := by
  have h : allows variations "bca-101-1" .usa .transfer = true := by decide
  have hr' : m ∈ d.usaRestricts := by simpa using hr
  simp [effective, hb, hr', h]

/-- Then a directors' resolution alone never approves the matter. -/
theorem board_resolution_insufficient_under_usa (m : Matter) (d : Docs) (f : Facts)
    (hb : (required m).body = .directors) (hr : d.usaRestricts.contains m = true)
    (hv : f.usaVote = none) :
    approved m d f ≠ some true := by
  have hbody := usa_transfers_directors_power m d hb hr
  intro ha
  have hc := approved_some m d f true ha
  simp only [approvedCore, hbody, hv] at hc
  cases hd : d.usaDecision <;> simp [hd] at hc

/-- A power the USA does not restrict stays with the directors. -/
theorem unrestricted_power_stays (m : Matter) (d : Docs)
    (hr : d.usaRestricts.contains m = false) :
    (effective m d).body = (required m).body := by
  have hr' : m ∉ d.usaRestricts := by simpa using hr
  simp [effective, hr']

/-! ## Enabling and displacing -/

/-- s. 106(4): without the clause in the articles, the directors
    cannot appoint additional directors. -/
theorem additional_directors_need_articles (d : Docs) (f : Facts)
    (h : d.articlesAdditionalDirectors = false)
    (hr : d.usaRestricts.contains .appointAdditionalDirectors = false) :
    approved .appointAdditionalDirectors d f = some false := by
  have hbody := unrestricted_power_stays .appointAdditionalDirectors d hr
  simp [approved, unanswerable, approvedCore, hbody, required, h]

/-- s. 138(1): with no quorum clause, the quorum is a majority of
    the shares entitled to vote. -/
theorem quorum_default (n p : Nat) :
    quorum Docs.empty n p = some (quorumMet majority n p) := by
  have h1 : allows variations "bca-138-1" .bylaws .displace = true := by decide
  have h2 : allows variations "bca-138-1" .articles .displace = true := by decide
  simp [quorum, Docs.empty, h1, h2]

/-- s. 138(1): a quorum set by the bylaws, the articles being
    silent, is the bylaw figure. -/
theorem quorum_bylaws (d : Docs) (b : Threshold) (n p : Nat)
    (hb : d.bylawsQuorum = some b) (ha : d.articlesQuorum = none) :
    quorum d n p = some (quorumMet b n p) := by
  have h1 : allows variations "bca-138-1" .bylaws .displace = true := by decide
  have h2 : allows variations "bca-138-1" .articles .displace = true := by decide
  simp [quorum, hb, ha, h1, h2]

/-! ## Written resolutions (s. 141) -/

/-- A resolution signed by all is sufficient for any matter, for any
    corporation, under any documents. -/
theorem signed_by_all_always_sufficient (m : Matter) (d : Docs) (ri : Bool) (s : Signed)
    (h : signedByAll s = true) : writtenSufficient m d ri s = true := by
  simp [writtenSufficient, h]

/-- s. 141(2.1): for a reporting issuer, nothing short of all
    signatures is sufficient. -/
theorem reporting_issuer_needs_all (m : Matter) (d : Docs) (s : Signed) :
    writtenSufficient m d true s = signedByAll s := by
  simp [writtenSufficient]

end AbLaw.Rules.BcaApprovals
