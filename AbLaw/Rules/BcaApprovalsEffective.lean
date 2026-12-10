import AbLaw.Rules.Vote
import AbLaw.Rules.BcaApprovals

/-!
# bca-approvals: which approval a matter needs, and what the documents change

Hand-written model over the generated rules (`BcaApprovals.lean`).

- `Matter` lists the decisions this block covers.
- `required` gives the Act's own requirement for each matter and names
  the rule it comes from.
- `Docs` is what the corporation's articles, bylaws and unanimous
  shareholder agreement (USA) provide, as typed fields.
- `effective` is the requirement once the documents are applied. It
  applies a document only where the generated variation table records
  that the Act's words allow that kind of change to that rule.
- `approved` evaluates a set of facts against the effective requirement.

Readings adopted (the lawyer approved them on 10 Dec 2026; MODEL.md
lists them):

- No document lowers a shareholder threshold the Act sets. A document
  threshold is an additional test, so the Act's test always remains.
- Where several documents each require more votes, all must be met.
- A clause in a USA raising the vote to remove a director takes
  effect; the same clause in the articles does not (s. 6(4)).
- The articles may set a quorum, as the bylaws may (s. 6(2)); if both
  do and they differ, the model gives no answer.
- When a USA takes a power from the directors, the shareholders decide
  by the rule the USA states; if it states none, the model gives no
  answer.
- The written route of s. 141(2.1) is a separate way to pass a
  resolution. Where a document requires more votes for the matter, the
  model accepts only a resolution signed by all (the Act does not say
  how s. 141(2.1) and s. 6(3) interact).

Inputs the model does not decide: whether property is "all or
substantially all", whether a sale is in the ordinary course, whether
a class or series is entitled to a separate vote, whether a directors'
resolution was validly passed, and what the documents mean.
-/

namespace AbLaw.Rules.BcaApprovals

open AbLaw.Rules AbLaw.Rules.Vote

/-- The decisions this block covers. The four `amend…` matters are
    all amendments of the articles under s. 173(1); they differ in
    whether s. 191(1) gives a dissent right. Limits, also in MODEL.md:
    `amendTransferRestriction` gives the right to every holder,
    though s. 191(1)(a) gives it to holders "of that class";
    `amalgamationShort` is s. 184(1) or (2), not s. 187;
    `removeDirector` is a director elected by the shareholders
    generally, at a special meeting (not s. 109(2) or (4)); the
    directors' own change of a number name (s. 173(3)) is not a matter. -/
inductive Matter where
  | amendOther
  | amendTransferRestriction
  | amendBusinessRestriction
  | amendUnlimitedLiability
  | amalgamationLong
  | amalgamationShort
  | continuanceOut
  | saleOfProperty
  | removeDirector
  | borrow
  | appointAdditionalDirectors
  deriving DecidableEq, Repr

def Matter.all : List Matter :=
  [.amendOther, .amendTransferRestriction, .amendBusinessRestriction,
   .amendUnlimitedLiability, .amalgamationLong, .amalgamationShort,
   .continuanceOut, .saleOfProperty, .removeDirector, .borrow,
   .appointAdditionalDirectors]

/-- Who decides. -/
inductive Body where
  | shareholders
  | directors
  | usaShareholders
  deriving DecidableEq, Repr

/-- The level of approval. `board` is a resolution of the directors;
    the sections encoded state no voting majority for it. -/
inductive Level where
  | ordinary
  | special
  | board
  deriving DecidableEq, Repr

/-- Whether classes or series may vote separately, and on what test. -/
inductive ClassVote where
  | none
  | s176
  | affectedDifferently
  deriving DecidableEq, Repr

/-- The Act's requirement for a matter. `ruleId` names the encoded
    rule that states the approval. `dissent` is the right under
    s. 191(1) only; the class right under s. 191(2) is `classMayDissent`. -/
structure Requirement where
  body : Body
  level : Level
  allSharesVote : Bool
  classVote : ClassVote
  dissent : Bool
  ruleId : String
  deriving DecidableEq, Repr

/-- The Act's own requirement, before any document is applied. -/
def required : Matter → Requirement
  | .amendOther => ⟨.shareholders, .special, false, .s176, false, "bca-173-1"⟩
  | .amendTransferRestriction => ⟨.shareholders, .special, false, .s176, true, "bca-173-1"⟩
  | .amendBusinessRestriction => ⟨.shareholders, .special, false, .s176, true, "bca-173-1"⟩
  | .amendUnlimitedLiability => ⟨.shareholders, .special, false, .s176, true, "bca-173-1"⟩
  | .amalgamationLong => ⟨.shareholders, .special, true, .s176, true, "bca-183-5"⟩
  | .amalgamationShort => ⟨.directors, .board, false, .none, false, "bca-184-1"⟩
  | .continuanceOut => ⟨.shareholders, .special, true, .none, true, "bca-189-4"⟩
  | .saleOfProperty => ⟨.shareholders, .special, true, .affectedDifferently, true, "bca-190-6"⟩
  | .removeDirector => ⟨.shareholders, .ordinary, false, .none, false, "bca-109-1"⟩
  | .borrow => ⟨.directors, .board, false, .none, false, "bca-103-1"⟩
  | .appointAdditionalDirectors => ⟨.directors, .board, false, .none, false, "bca-106-4"⟩

/-- The threshold a level sets on votes cast. -/
def levelThreshold : Level → Option Threshold
  | .ordinary => some majority
  | .special => some twoThirds
  | .board => none

/-- What the corporation's documents provide. Every field defaults
    to "silent". -/
structure Docs where
  /-- Articles: a vote threshold for a matter. -/
  articlesVotes : List (Matter × Threshold) := []
  /-- USA: a vote threshold for a matter. -/
  usaVotes : List (Matter × Threshold) := []
  /-- Bylaws: the quorum, as a fraction of shares entitled to vote. -/
  bylawsQuorum : Option Threshold := none
  /-- Articles: the quorum. -/
  articlesQuorum : Option Threshold := none
  /-- USA: directors' powers it restricts, by matter. -/
  usaRestricts : List Matter := []
  /-- USA: how the shareholders decide when exercising those powers. -/
  usaDecision : Option Threshold := none
  /-- Articles: the directors may appoint additional directors. -/
  articlesAdditionalDirectors : Bool := false
  /-- USA: it states its own rule for removing directors (s. 109(1)
      is subject to a USA). The model does not evaluate such a rule. -/
  usaRemovalRule : Bool := false
  /-- Articles or bylaws: they restrict the directors' power to
      borrow without the shareholders (s. 103(1)). The model does
      not evaluate such a restriction. -/
  borrowingRestricted : Bool := false
  deriving Repr

/-- Documents that say nothing. -/
def Docs.empty : Docs := {}

/-- The document thresholds that apply to a matter: only from a
    source the variation table lets raise the vote on that rule. -/
def docThresholds (m : Matter) (d : Docs) : List Threshold :=
  let id := (required m).ruleId
  (if allows variations id .articles .raiseOnly then
      (d.articlesVotes.filter (fun p => p.1 == m)).map (fun p => p.2) else []) ++
  (if allows variations id .usa .raiseOnly then
      (d.usaVotes.filter (fun p => p.1 == m)).map (fun p => p.2) else [])

/-- The requirement once the documents are applied. `thresholds`
    lists every test on votes cast that must be met: the Act's first,
    then any the documents add. -/
structure Effective where
  body : Body
  thresholds : List Threshold
  req : Requirement
  deriving Repr

def effective (m : Matter) (d : Docs) : Effective :=
  let r := required m
  let transferred := r.body == .directors &&
    allows variations "bca-101-1" .usa .transfer && d.usaRestricts.contains m
  { body := if transferred then .usaShareholders else r.body,
    thresholds := match levelThreshold r.level with
      | some th => th :: docThresholds m d
      | none => [],
    req := r }

/-- One class or series at a meeting. `tally` is in votes.
    `votesByTerms` says the shares carry a vote by their own terms.
    `separateVote` is an input: the class or series is entitled to
    vote separately on this matter. `onlyS176a` is an input: its
    separate vote arises only under s. 176(1)(a). -/
structure ClassTally where
  name : String
  tally : Tally
  votesByTerms : Bool := true
  separateVote : Bool := false
  onlyS176a : Bool := false
  deriving Repr

def sumTallies : List Tally → Tally
  | [] => ⟨0, 0, 0⟩
  | t :: rest =>
    let s := sumTallies rest
    ⟨t.votesFor + s.votesFor, t.votesAgainst + s.votesAgainst, t.abstain + s.abstain⟩

/-- The vote of the shareholders together: every share where the
    Act says every share votes, otherwise the shares that vote by
    their terms. -/
def generalTally (r : Requirement) (cs : List ClassTally) : Tally :=
  sumTallies ((cs.filter (fun c => r.allSharesVote || c.votesByTerms)).map (fun c => c.tally))

/-- The separate class or series votes the matter calls for. -/
def separateTallies (r : Requirement) (cs : List ClassTally) : List Tally :=
  match r.classVote with
  | .none => []
  | _ => (cs.filter (fun c => c.separateVote)).map (fun c => c.tally)

/-- Adopted at a meeting against one threshold: the shareholders
    together meet it, and so does each class or series voting
    separately. -/
def adoptedAt (r : Requirement) (th : Threshold) (cs : List ClassTally) : Bool :=
  passes th (generalTally r cs) && allPass th (separateTallies r cs)

/-- The facts of a decision. -/
structure Facts where
  classes : List ClassTally := []
  /-- Input: the directors passed a resolution approving the matter. -/
  boardResolution : Bool := false
  /-- The shareholders' vote under a USA, where it has taken the power. -/
  usaVote : Option Tally := none
  deriving Repr

/-- The documents displace the Act's rule for this matter with a
    rule of their own that the model does not evaluate: a USA's own
    rule for removing directors, or a restriction on borrowing in the
    articles or bylaws. Read from the variation table, so it applies
    only where the Act's words let that document displace the rule. -/
def unanswerable (m : Matter) (d : Docs) : Bool :=
  (m == .removeDirector && allows variations "bca-109-1" .usa .displace && d.usaRemovalRule) ||
  (m == .borrow &&
    (allows variations "bca-103-1" .articles .displace ||
      allows variations "bca-103-1" .bylaws .displace) && d.borrowingRestricted)

/-- Approval where the Act's rule, as raised or transferred by the
    documents, is the rule that applies. For one corporation: an
    amalgamation needs this of each amalgamating corporation
    (s. 183(5)). Where a USA has taken the power and states its rule,
    a directors' resolution counts for nothing: without a shareholder
    decision the matter is not approved. A USA "restriction" is
    treated as a full transfer; a USA that requires the directors'
    resolution and the shareholders' consent together is not modelled. -/
def approvedCore (m : Matter) (d : Docs) (f : Facts) : Option Bool :=
  let e := effective m d
  match e.body with
  | .shareholders => some (e.thresholds.all (fun th => adoptedAt e.req th f.classes))
  | .directors =>
    some (f.boardResolution &&
      (m != .appointAdditionalDirectors ||
        (allows variations "bca-106-4" .articles .enable && d.articlesAdditionalDirectors)))
  | .usaShareholders =>
    match d.usaDecision with
    | none => none
    | some th =>
      match f.usaVote with
      | some t => some (passes th t)
      | none => some false

/-- Whether the matter is approved on these facts. `none` means the
    model gives no answer: the documents put their own rule in place
    of the Act's (`unanswerable`), or leave a decision rule unstated. -/
def approved (m : Matter) (d : Docs) (f : Facts) : Option Bool :=
  if unanswerable m d then none else approvedCore m d f

/-- s. 106(4): the additional directors, counting those already
    appointed since the last annual meeting ("at any time"), do not
    exceed 1/3 of the number in office at the end of that meeting.
    `approved` does not apply this cap; it is checked separately. -/
def additionalWithinCap (inOffice alreadyAppointed additional : Nat) : Bool :=
  decide (3 * (alreadyAppointed + additional) ≤ inOffice)

/-- s. 190(1) applies: both judgments are inputs. -/
def saleNeedsApproval (substantiallyAll outsideOrdinaryCourse : Bool) : Bool :=
  substantiallyAll && outsideOrdinaryCourse

/-- A written resolution suffices: signed by all, or, for a
    corporation that is not a reporting issuer and a matter on which
    no document requires more votes, by holders of 2/3 of the shares. -/
def writtenSufficient (m : Matter) (d : Docs) (reportingIssuer : Bool) (s : Signed) : Bool :=
  signedByAll s ||
    (!reportingIssuer && (docThresholds m d).isEmpty && signedByFraction 2 3 s)

/-- Quorum at a meeting of shareholders. The bylaws displace the
    Act's majority; the articles may do what the bylaws may. If both
    speak and differ, no answer. -/
def quorum (d : Docs) (sharesEntitled sharesPresent : Nat) : Option Bool :=
  let byl := if allows variations "bca-138-1" .bylaws .displace then d.bylawsQuorum else none
  let art := if allows variations "bca-138-1" .articles .displace then d.articlesQuorum else none
  match byl, art with
  | some b, some a =>
    if b == a then some (quorumMet b sharesEntitled sharesPresent) else none
  | some b, none => some (quorumMet b sharesEntitled sharesPresent)
  | none, some a => some (quorumMet a sharesEntitled sharesPresent)
  | none, none => some (quorumMet majority sharesEntitled sharesPresent)

/-- s. 191(2): a class or series that votes separately under s. 176,
    other than only under s. 176(1)(a), may dissent from an amendment. -/
def classMayDissent (m : Matter) (c : ClassTally) : Bool :=
  (required m).ruleId == "bca-173-1" && c.separateVote && !c.onlyS176a

end AbLaw.Rules.BcaApprovals
