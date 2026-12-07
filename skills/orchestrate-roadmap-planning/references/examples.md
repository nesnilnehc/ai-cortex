# Roadmap planning examples

## Example 1: pulling in newly prioritized items (mainstream case)

- **Context**: `review-roadmap` findings show a complete structure, but 3 scored items are unpromoted → mode = `intake`
- **Schedule**: step 0 → skip 1 and 2 (governance documents complete) → skip 3 (no unregistered input) → skip 4 (no unset items) → step 5 (dependency evidence needs checking) → step 6 → skip 7 and 8
- **Step 5 output**: 1 candidate has an unresolved prerequisite and is marked as not admissible to Now
- **Step 6**: the other 2 are promoted to Now; the blocked one goes to Next
- **Aggregation**: Report the tier decisions and hand off the existing Now records for the next authorized planning or delivery work.

## Example 2: cold start without strategic goals

- **Context**: The project has intake and a policy for urgent defects. It has no roadmap or strategic goal source. The missing roadmap selects `bootstrap`.
- **Schedule**: After review, report the strategy gap, prepare the roadmap structure, capture unregistered defects, apply priority policy, check readiness, and present supported tier decisions for confirmation.
- **If the user also requests goal design and declines the proposed goals**: keep the gap in the report. Continue with decisions supported by the policy and readiness evidence. Hold any decision that the project explicitly requires to have a verified goal link.
- **If the roadmap already exists and the only review finding is missing strategy**: use the intake route when the request includes an unregistered defect. Capture the defect before applying any relevant priority policy.

## Example 3: a cycle affects some candidates

- **Context**: mode = `intake`, 5 promotion candidates
- **Step 5 fails**: `map-item-dependencies` detects a dependency cycle and halts
- **Handling**: step 5 sits at the **default** tier, so the orchestration is not terminated; record the failure and carry on
- **Step 6**: Pass the known cycle and any unchecked evidence to promotion. Hold the cyclic candidates and compare independently verified candidates using the usual criteria.
- **Aggregated report**: retain the cycle `#12 → #19 → #25 → #12`, affected candidates and the limitation. Suggest resolving the cycle before reconsidering those candidates; do not describe them as unchecked but executable.
