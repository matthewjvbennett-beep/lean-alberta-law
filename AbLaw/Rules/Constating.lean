import AbLaw.Rules

/-!
# AbLaw.Rules.Constating: where a rule is only a default

Many provisions state a default that a corporation's own documents
may change: "unless the bylaws otherwise provide", "subject to any
unanimous shareholder agreement", "if the articles so provide". This
file records, as data, which document may change which rule and in
which way. A rules block lists its variations; each is backed by the
qualifying words quoted from the Act.

The kinds of variation:

- `raiseOnly`: the document may require more votes than the Act.
- `raiseBarred`: the document may not require more votes.
- `displace`: the Act's rule yields to what the document provides.
- `transfer`: the document moves a power from one body to another.
- `enable`: the thing is unavailable unless the document provides it.

A rule with no variation recorded is treated as mandatory: nothing
in the quoted text lets a document change it. Whether a particular
clause in a document is valid, and what it means, is outside the
model.
-/

namespace AbLaw.Rules

/-- The documents that may vary a rule. -/
inductive Source where
  | articles
  | bylaws
  | usa
  | otherGoverning
  deriving DecidableEq, Repr

/-- What a document may do to a rule. -/
inductive VariationKind where
  | raiseOnly
  | raiseBarred
  | displace
  | transfer
  | enable
  deriving DecidableEq, Repr

/-- One permitted variation of one rule. `words` quotes the
    qualifying words. When the words sit in the varied rule itself,
    `viaRule` is empty and the rule carries an override edge with the
    same words. When they sit in another provision (a general rule
    about what the articles may do), `viaRule` is that rule's id. -/
structure Variation where
  ruleId : String
  source : Source
  kind : VariationKind
  words : String
  viaRule : String := ""
  deriving DecidableEq, Repr

/-- Every variation names an encoded rule and is backed: by an
    override edge with the same words on that rule, or by an encoded
    `viaRule`. -/
def variationsBacked (rules : List Rule) (vs : List Variation) : Bool :=
  vs.all (fun v =>
    rules.any (fun r => r.id == v.ruleId) &&
      (if v.viaRule == "" then
        rules.any (fun r => r.id == v.ruleId &&
          r.overrides.any (fun o => o.words == v.words))
       else rules.any (fun r => r.id == v.viaRule)))

/-- The names an override edge uses when its target is a document,
    not a provision. -/
def documentTargets : List String :=
  ["the articles", "the bylaws", "a unanimous shareholder agreement"]

/-- Every override edge aimed at a document is classified by some
    variation of the same rule with the same words. -/
def documentEdgesClassified (rules : List Rule) (vs : List Variation) : Bool :=
  rules.all (fun r => r.overrides.all (fun o =>
    !documentTargets.contains o.target ||
      vs.any (fun v => v.ruleId == r.id && v.words == o.words)))

/-- Whether the table lets `source` vary rule `ruleId` in way `kind`. -/
def allows (vs : List Variation) (ruleId : String) (source : Source)
    (kind : VariationKind) : Bool :=
  vs.any (fun v => v.ruleId == ruleId && v.source == source && v.kind == kind)

end AbLaw.Rules
