# Writing an ADR — checklist

Use `adr_template.md` for the headings. Use this before and while filling in Context and Consequences.

## Context — name the fork in the road, not the system

An ADR's Context is broken if it would read the same no matter which way you decided. Before writing it, answer these in order:

1. **What forced a decision right now?** Not "we need a ledger" — "benchmarks and strategies both need daily valuation; do they share tables or get their own?"
2. **What's the alternative being rejected?** If you can't name a concrete alternative, you haven't understood the decision yet — you're just describing what you did.
3. **What forces are actually in tension?** Not "best practice" — concrete pressures: cost, testability, a hard rule already in CLAUDE.md, a risk already in the risk register, Free Edition quotas.

**Cite something concrete, don't paraphrase.** Pull the exact schema column, the actual source code, the exact config value, the exact design-plan line number. "Cite the metric, not the vibe" — same instinct as reporting a model's actual accuracy instead of saying it "did well."

## Decision — one clear, active statement

State the action taken, not the menu of options considered. The alternatives belong in Context (what was rejected) or Consequences (what it cost), not here.

## Consequences — every bullet is a pair, never only upside

For each consequence, check:

1. **Concrete benefit, not an adjective.** "Easier to test" is weak. "Testable with no cluster, no Spark session" is checkable.
2. **What are you giving up?** Technical debt, performance cost, scope not covered, a rule this now makes harder to change later.
3. **Is there a risk you're accepting rather than solving?** Say so explicitly — "known risk, accepted for now, revisit when X" — instead of burying it inside a benefit bullet. This is the single highest-value habit: it's what makes the ADR useful six months later when someone asks "didn't we know about this?"

## A data-science bridge, if the above feels unfamiliar

This maps onto something already familiar from modeling work: justifying a model choice against a **baseline**, and naming the forces in tension (latency vs. accuracy, interpretability vs. performance). A promotion rule like D10's "beat naive," "beat plain Prophet for 3 consecutive rebalances" *is* this pattern — it's a model-promotion policy, not a special "architecture" skill. If Context/Consequences feel abstract, try first writing them the way you'd justify a model choice to yourself, then translate.

## Before you call it done

- Could someone reading only Context guess there was a real choice, and roughly which way it could have gone?
- Does every Consequences bullet have a cost paired with its benefit somewhere in the section?
- Is there a known risk named explicitly, or is it hiding inside an optimistic bullet?
- Did you cite a file, line, schema, or config value instead of a paraphrase?
