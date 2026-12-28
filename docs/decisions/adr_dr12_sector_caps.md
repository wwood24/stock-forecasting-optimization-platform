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

| risk level | sector |assets | sector cap | n * max_asset_weight | effective_cap | limit |
| -------- | --------- | -----| ----- | -------- | --------- | ------ |
| conservative | Healthcare | 2 | 0.55 | 0.40 | 0.40 | max asset weight |
| conservative | Energy | 2 | 0.20|  0.40 | 0.20 | sector cap | 
| conservative | Financial | 2 | 0.40 | 0.40 | 0.40 | sector cap (tie) |
| conservative | Technology | 3 | 0.30 | 0.6 | 0.3 | sector cap | 
| balanced |  Healthcare | 2 | 0.30 | 0.50 | 0.30 | sector cap |
| balanced | Energy | 2 | 0.30 | 0.50 | 0.30 | sector cap | 
| balanced | Fianacial | 2 | 0.30 | 0.50 | 0.30 | sector cap |
| balanced | Technology | 3 | 0.30 | 0.75 | 0.30 | sector cap |
| aggressive | Healthcare | 2 | 0.20 | 0.70 | 0.20 | sector cap |
| aggressive | Energy | 2 | 0.45 | 0.70 | 0.45 | sector cap |
| aggressive | Finacial | 2 | 0.35 | 0.70 | 0.35 | sector cap |
| aggressive | Technology | 3 | 0.60 | 1.05 | 0.60 | sector cap | 

if one changes the max_asset_weight by 0.05 then nothing changes between effective_cap and limit in any row but the effective caps do rise for conservative healthcare. if for conservative one changes max_asset_weight from .20 to .30 then healthdcare effective_cap would change and use the sector cap value as that would be the min and thus cause the sector cap be an active limit. Now if the max_asset was lowered for converstaive then Financial would be opposite as healcare and now max_asset would be the limit.

| risk_level | sector | min_weights(s) | max_weight(s) |
| ------ | -------- | -------------- | ---------- |
| conservative | Healthcare | 0.10 | 0.40 |
| conservative | Energy | 0 | 0.2 |
| conservative | Financial | 0.10 | 0.4 |
| conservative | Technlogy | 0 | 0.3 |
| balanced | Healthcare | 0.10 | 0.3 |
| balanced | Energy | 0.10 | 0.30 |
| balanced | Financial | 0.10 | 0.30 |
| balanced | Technlogy | 0.10 | 0.30 |
| aggressive | Healthcare | 0 | 0.20 |
| aggressive | Energy | 0 | 0.45 |
| aggressive | Financial | 0 | 0.35 |
| aggressive | Technlogy | 0 | 0.60 | 

For forecasting the aggressive is the one they can move the most as tech can go between 0 and .60, financial can change between 0 and .35 energy can change between 0 and .45 and healthcare can change between 0 and .2. Conservative 3 of the 4 sectores cand change between .3 difference while balanced can only change the least .2 this makes the order incorrect as balanced should move somewhare between conservative and aggressive.

1. each level except conservative health was choosen as the healthcare one is just arithmetic
2. yes for the other 2 levels Tech max can be up to the max sector cap set for this sector. Plus each one the effective cap is less then N*max_asset_weight thus if the forecast is negative then it its effective cap will be lower and thus weights made up in the other sectors.
3. Currently its based opn philsophy 2 but I want to use philsophy 1 thus I need to make some updates to the nubmers before closing O18 as need the cap changed on conserative healthcare so its not just a number that is never used and based on the variance balanced is has the least variance but need conserative to have the least variance.
4. no I don't.

