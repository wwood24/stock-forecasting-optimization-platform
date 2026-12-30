# ADR-D12: Sector weights as upper limit difference moved to other sectors: Caps adding up to more than one

# Status
Accepted 2026-12-19

# Context
Currently every risk level sector caps all add up to 1 Thus this causes them to act as a fixed target.  Which leads to can a forcast  have the abiliyt to change sector mixes.  Say its forecasted that tech is going to be bad istead of just picking the least bad stock should it its left over move to other sectors.

## Decision
Sector limits now act as upper limist <= and the total can add up to more than 1 per risk level.
The portfolilo will still stay full invested optimizer holds no cash.

## Alternatives

- Fixed targets was rejected as that does not allow the forecast to adjust sector limits
- Optimizer holding cash lost as that would have cash drag against a fully invested portfolio and make additional work on keep track of cash.

## Consequences
- have the ability to lossen caps allows the optimizer to to foecast on the sector with the best forcast but give up control of the sector weights.