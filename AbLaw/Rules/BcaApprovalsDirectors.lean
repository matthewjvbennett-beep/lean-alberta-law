import AbLaw.Rules.Vote
import AbLaw.Rules.BcaApprovals

/-!
# bca-approvals, wave 2: approvals at the director level

Hand-written model for the director-level provisions of the Business
Corporations Act (RSA 2000, c B-9): quorum and voting at a meeting of
directors, written resolutions, bylaws, delegation, conflicted
directors, and the matters the directors may approve alone. The
quoted rules are in the generated `AbLaw/Rules/BcaApprovals.lean`.

Readings adopted here were approved by the lawyer on 11 Dec 2026
(golden/rules/bca-approvals-directors.md, "Your call") and are listed
in MODEL.md. Two matter most:

- The Act states no majority rule for a directors' resolution. The
  model assumes: more votes for than against at a meeting with a
  quorum; a tie fails; no casting vote. This is an assumption, not a
  quote.
- A director barred from voting by s. 120(6) still counts toward the
  quorum (reading of s. 120(8)(a)).

Changes after the independent second reading (11 Dec 2026): the
quorum is counted on the number of seats, vacancies included (the
lawyer's decision, 11 Dec 2026: ss. 106(8) and 111(2) contemplate
directors in office who are not a quorum); a count that includes a barred
director's vote gives no answer instead of "fails"; an officer's
authority under s. 121(a) for the qualified clauses 115(3)(c) and (e)
gives no answer; and s. 6(3) (more votes required by the articles or a
USA) gives no answer.

Where a document displaces a default the model gives no answer
(`none`): it does not construe the document.
-/

namespace AbLaw.Rules.BcaApprovals.Directors

open AbLaw.Rules AbLaw.Rules.Vote

/-- What the articles, bylaws or a unanimous shareholder agreement
    say about the directors. Each field exists because quoted words
    in the Act let a document change the default (the variation table
    in `BcaApprovals.lean`). -/
structure BoardDocs where
  /-- s. 114(2), "Subject to the articles or bylaws": the number of
      directors the document fixes as a quorum. -/
  quorum : Option Nat := none
  /-- A document states its own rule for how directors vote on the
      matter: the articles or a USA require a greater number of votes
      of directors (s. 6(3)), or a document gives a casting vote or
      another rule. The model's assumed rule then gives no answer. -/
  votingRule : Bool := false
  /-- s. 6(3): the articles or a USA require a greater number of votes
      of shareholders for the shareholder vote in question. The model
      then gives no answer for that vote (wave 2 does not carry the
      document's threshold). -/
  shareholderVotesRaised : Bool := false
  /-- s. 121, "Subject to the articles, the bylaws or any unanimous
      shareholder agreement": a document speaks to what the directors
      may delegate to officers. -/
  officerPowersVaried : Bool := false
  /-- s. 117(1): a document restricts written resolutions. -/
  writtenRestricted : Bool := false
  /-- s. 102(1): a document provides otherwise on who makes bylaws. -/
  bylawPowerVaried : Bool := false
  /-- s. 120(10): a USA changes the conflict rules. -/
  usaConflictRule : Bool := false
  /-- ss. 101(1), 146(7): a USA has taken the power in question from
      the directors. The shareholders then decide under the USA (wave
      1), and nothing the directors or their delegates do suffices. -/
  usaRestrictsPower : Bool := false
  deriving DecidableEq, Repr

/-! ## Quorum (s. 114(2), s. 114(8)) -/

/-- Whether the directors present are a quorum. `appointed` is the
    number of directors in office and `vacancies` the unfilled seats.

    - s. 114(8): a sole director, with no vacancy, may constitute a
      meeting whatever a document says.
    - A document's number governs where the articles or bylaws fix one.
    - Otherwise: more than half of the seats, that is, of the
      directors in office plus the vacancies. "A majority of the
      number of directors appointed" is read as the number of seats,
      because ss. 106(8) and 111(2) contemplate directors in office
      who are not a quorum. Where the articles give a minimum and a
      maximum, which number is the number of seats is an input. -/
def quorumMet (d : BoardDocs) (vacancies appointed present : Nat) : Option Bool :=
  if appointed == 1 && vacancies == 0 then some (present == 1)
  else match d.quorum with
    | some q =>
        some (decide (0 < present) && decide (present ≤ appointed) && decide (q ≤ present))
    | none =>
        some (decide (present ≤ appointed) && decide (appointed + vacancies < 2 * present))

/-! ## Conflicted directors (s. 120) -/

/-- The exceptions in s. 120(6)(a) to (d). -/
inductive ConflictException where
  | obligationForCorporation
  | remuneration
  | indemnityOrInsurance
  | affiliate
  deriving DecidableEq, Repr

/-- The rule that states each exception. -/
def ConflictException.ruleId : ConflictException → String
  | .obligationForCorporation => "bca-120-6-a"
  | .remuneration => "bca-120-6-b"
  | .indemnityOrInsurance => "bca-120-6-c"
  | .affiliate => "bca-120-6-d"

/-- Whether a director may vote on a resolution to approve a contract
    or transaction. `interested`: the director is one referred to in
    s. 120(1) (materiality is an input). `exc`: the exception that
    applies, if any. No answer where a USA changes the rule, or where
    the exception is s. 120(6)(a), which lets the director vote "only
    to the extent that" the director undertakes an obligation for the
    corporation. -/
def mayVote (d : BoardDocs) (interested : Bool) (exc : Option ConflictException) :
    Option Bool :=
  if d.usaConflictRule && interested then none
  else if interested && exc == some .obligationForCorporation then none
  else some (!interested || exc.isSome)

/-- Whether the board can approve by a vote at all: at least one
    director is free to vote. -/
def boardCanVote (appointed barred : Nat) : Bool := decide (barred < appointed)

/-! ## Voting at a meeting -/

/-- A vote at a meeting of directors. `barredPresent` counts the
    directors present who may not vote on the resolution (s. 120(6)). -/
structure BoardVote where
  appointed : Nat
  vacancies : Nat := 0
  present : Nat
  barredPresent : Nat := 0
  votesFor : Nat
  votesAgainst : Nat
  deriving DecidableEq, Repr

/-- The numbers are consistent: no more directors present than
    appointed, and no vote by a director who is barred. -/
def BoardVote.wellFormed (v : BoardVote) : Bool :=
  decide (v.present ≤ v.appointed) &&
    decide (v.votesFor + v.votesAgainst + v.barredPresent ≤ v.present)

/-- Whether a directors' resolution passes at a meeting. Assumed rule:
    a quorum is present and more directors vote for than against.
    No answer where a document has its own voting rule, where the
    quorum has no answer, or where the count is not well formed (for
    example it includes the vote of a barred director: s. 120(6) bars
    the vote but does not say the resolution fails). -/
def boardPasses (d : BoardDocs) (v : BoardVote) : Option Bool :=
  if d.votingRule || (d.usaConflictRule && decide (0 < v.barredPresent)) || !v.wellFormed
  then none
  else match quorumMet d v.vacancies v.appointed v.present with
    | none => none
    | some q => some (!d.usaRestrictsPower && q && decide (v.votesAgainst < v.votesFor))

/-! ## Written resolutions (s. 117(1)) -/

/-- Directors entitled to vote on a resolution: those appointed less
    those barred by s. 120(6). -/
def entitledToVote (appointed barred : Nat) : Nat := appointed - barred

/-- A written resolution is valid when every director entitled to vote
    on it has signed. `signed` counts only signatures of directors
    entitled to vote. No answer where a document restricts written
    resolutions. Written resolutions of a committee are not modelled. -/
def writtenValid (d : BoardDocs) (entitled signed : Nat) : Option Bool :=
  if d.writtenRestricted then none
  else some (!d.usaRestrictsPower && decide (0 < entitled) && signed == entitled)

/-! ## Bylaws (s. 102) -/

/-- Where a directors' bylaw stands with the shareholders. -/
inductive BylawStage where
  /-- The next meeting of shareholders has not been held. -/
  | beforeNextMeeting
  /-- The directors did not submit it to that meeting. -/
  | notSubmitted
  /-- The shareholders voted on it. -/
  | voted (t : Tally)
  deriving DecidableEq, Repr

/-- Whether a bylaw the directors resolved to make is in effect.
    `barred`: an earlier bylaw to substantially the same purpose or
    effect was rejected or not submitted (s. 102(4)), so this one waits
    for the shareholders. Confirmation "as amended" is not modelled,
    and a vote that does not confirm is treated as a rejection. No
    answer where a document varies the bylaw power, or where s. 6(3)
    raises the shareholders' vote and they have voted. -/
def bylawInEffect (d : BoardDocs) (directorsResolved barred : Bool) (s : BylawStage) :
    Option Bool :=
  if d.bylawPowerVaried then none
  else if d.shareholderVotesRaised && (match s with | .voted _ => true | _ => false) then none
  else some (!d.usaRestrictsPower && directorsResolved &&
    (match s with
     | .beforeNextMeeting => !barred
     | .notSubmitted => false
     | .voted t => passes majority t))

/-- Whether s. 102(4) now bars a later directors' bylaw to the same
    purpose or effect until the shareholders confirm it. -/
def repeatBarred : BylawStage → Bool
  | .beforeNextMeeting => false
  | .notSubmitted => true
  | .voted t => !passes majority t

/-! ## Delegation (s. 115, s. 121(a)) -/

/-- The powers s. 115(3) names, and two it does not. -/
inductive Power where
  | submitToShareholders
  | fillVacancy
  | appointAdditionalDirectors
  | issueSecurities
  | declareDividends
  | acquireOwnShares
  | payCommission
  | approveProxyCircular
  | approveFinancialStatements
  | bylaws
  | borrow
  | other
  deriving DecidableEq, Repr

def Power.all : List Power :=
  [.submitToShareholders, .fillVacancy, .appointAdditionalDirectors, .issueSecurities,
   .declareDividends, .acquireOwnShares, .payCommission, .approveProxyCircular,
   .approveFinancialStatements, .bylaws, .borrow, .other]

/-- The clause of s. 115(3) that limits a power, if any. -/
def Power.restrictionRule : Power → Option String
  | .submitToShareholders => some "bca-115-3-a"
  | .fillVacancy => some "bca-115-3-b"
  | .appointAdditionalDirectors => some "bca-115-3-b1"
  | .issueSecurities => some "bca-115-3-c"
  | .declareDividends => some "bca-115-3-d"
  | .acquireOwnShares => some "bca-115-3-e"
  | .payCommission => some "bca-115-3-f"
  | .approveProxyCircular => some "bca-115-3-g"
  | .approveFinancialStatements => some "bca-115-3-h"
  | .bylaws => some "bca-115-3-i"
  | .borrow => none
  | .other => none

/-- Who the directors delegate to: s. 115(1) or s. 121(a). -/
inductive Delegate where
  | managingDirector
  | committee
  | officer
  deriving DecidableEq, Repr

/-- Whether a power can be exercised by a delegate. `onBoardTerms`:
    the directors authorized the manner and terms (clauses (c), (e)). -/
def delegable (p : Power) (onBoardTerms : Bool) : Bool :=
  match p with
  | .issueSecurities | .acquireOwnShares => onBoardTerms
  | .borrow | .other => true
  | _ => false

/-- Whether a delegate has authority to exercise a power.

    For officers, s. 121(a) excepts "powers to do anything referred to
    in section 115(3)" and is subject to the articles, bylaws or a USA.
    Where a document speaks, no answer. For clauses (c) and (e), which
    are qualified for committees ("except in the manner and on the
    terms authorized by the directors"), the text does not say whether
    the qualification carries over to officers: no answer. -/
def delegateAuthorized (d : BoardDocs) (who : Delegate) (p : Power)
    (delegated onBoardTerms : Bool) : Option Bool :=
  if d.usaRestrictsPower || !delegated then some false
  else if who == .officer && d.officerPowersVaried then none
  else if who == .officer && (p == .issueSecurities || p == .acquireOwnShares) then none
  else some (delegable p onBoardTerms)

/-! ## Matters the directors may approve alone -/

/-- A special resolution of the shareholders, or no answer where
    s. 6(3) raises the vote. -/
def specialPasses (d : BoardDocs) (t : Tally) : Option Bool :=
  if d.shareholderVotesRaised then none else some (passes twoThirds t)

/-- Each issued class passes a special resolution: one tally per
    class. No answer where s. 6(3) raises the vote. -/
def eachClassPasses (d : BoardDocs) (classesIssued : Nat) (classVotes : List Tally) :
    Option Bool :=
  if d.shareholderVotesRaised then none
  else some (decide (0 < classesIssued) && classVotes.length == classesIssued &&
    allPass twoThirds classVotes)

/-- s. 27.1: a share split. One class issued: a directors' resolution.
    More than one: each class votes separately on a special resolution.
    `classVotes` has one tally per issued class. Whether the split fits
    within a maximum number of shares in the articles is not modelled. -/
def splitApproved (d : BoardDocs) (classesIssued : Nat) (boardResolution : Bool)
    (classVotes : List Tally) : Option Bool :=
  if classesIssued == 0 then some false
  else if classesIssued == 1 then some (!d.usaRestrictsPower && boardResolution)
  else eachClassPasses d classesIssued classVotes

/-- s. 180(2): restated articles. `boardLevel`: the restatement only
    consolidates previous amendments, or accompanies an amendment the
    directors may make without a special resolution. Clause (a) says
    such a restatement "may be done" by the directors; a special
    resolution is not excluded, so either route is accepted. -/
def restatementApproved (d : BoardDocs) (boardLevel boardResolution : Bool)
    (shareholders : Option Tally) : Option Bool :=
  if boardLevel && !d.usaRestrictsPower && boardResolution then some true
  else match shareholders with
    | some t => specialPasses d t
    | none => some false

/-- s. 187: amalgamation with an extra-provincial corporation: whether
    the Alberta corporation's own approval (s. 187(4)(a)) is given. The
    other body's approval and compliance (s. 187(4)(b), (c)) and the
    terms of the agreement (s. 187(3)) are not modelled. No answer
    where s. 187 is not available: s. 187(1)(a), (1)(b), (2). -/
def extraProvincialAmalgamationApproved (d : BoardDocs)
    (authorizedByForeignLaw whollyOwned professionalCorporation directorsApprove : Bool) :
    Option Bool :=
  if !authorizedByForeignLaw || !whollyOwned || professionalCorporation then none
  else some (!d.usaRestrictsPower && directorsApprove)

/-- s. 211(1): dissolution by resolution of all the directors. -/
def dissolvedByDirectors (d : BoardDocs) (sharesIssued hasProperty hasLiabilities : Bool)
    (appointed resolved : Nat) : Bool :=
  !d.usaRestrictsPower && !sharesIssued && !hasProperty && !hasLiabilities &&
    decide (0 < appointed) && resolved == appointed

/-- s. 211(2): dissolution by special resolution, or by special
    resolutions of each class. `classVotes` has one tally per issued
    class, counting every share whether or not it otherwise votes. -/
def dissolvedByShareholders (d : BoardDocs) (hasProperty hasLiabilities : Bool)
    (classesIssued : Nat) (classVotes : List Tally) : Option Bool :=
  if hasProperty || hasLiabilities then some false
  else eachClassPasses d classesIssued classVotes

end AbLaw.Rules.BcaApprovals.Directors
