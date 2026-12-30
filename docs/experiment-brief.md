# Experiment brief | [Change being considered]

Copy this brief for a new test. Complete the first three sections before enrolment, then keep the original plan alongside the results. The [course card plan](experiment.md) is a worked example.

## Is a test the right next step?

**Product owner:** [Name or role]

**Decision and date:** [What can we change, by when, and who decides?]

**Uncertainty:** [What do we need to learn that existing usage data can't tell us?]

If the question is whether a click is recorded, validate the event. If the question is why customers struggle, observe them using the feature. Use a randomised comparison when the decision depends on the effect of a change and both versions can run safely.

## What would change the decision?

| Agree before launch | Fill in |
| --- | --- |
| Hypothesis | [For which users should B change which outcome, and why?] |
| Versions | [What differs between A and B? What stays the same?] |
| Population | [Eligibility event, assignment unit, allocation, exclusions and repeat visits] |
| Primary outcome | [Numerator, denominator, follow-up window and minimum worthwhile improvement] |
| Outcome to protect | [What could become harder? What is the largest acceptable loss, and who accepts that limit?] |
| Evidence required | [Interval or test for each condition, direction, error level and how multiple comparisons are handled] |
| Duration | [Baseline and where it comes from, detectable change, power, sample per version, traffic, enrolment dates and last follow-up date. Show how often the decision rule would be met for a range of true effects.] |
| Diagnostic cuts | [Which segments explain the result? Which, if any, have their own pre-planned release decisions?] |

Write down the action for each outcome. For the course card, a positive completion result didn't override the limit on lost resource access.

| Result | Agreed action |
| --- | --- |
| Primary criterion and protection criterion both pass | [Release scope, owner and monitoring period] |
| Primary criterion passes but the acceptable loss can't be ruled out | [Keep A, investigate uncertainty or revise B] |
| Evidence indicates harm beyond the limit | [Stop or revert under the agreed safety rule, notify the affected team and record the issue] |
| Primary criterion fails or the test is inconclusive | [Keep A or specify the next decision. Don't extend the test just to get a different result.] |

## Can we trust the implementation?

| Owner | Evidence to record before the main comparison |
| --- | --- |
| Engineering | [Assignment persists across visits. Both layouts work on supported devices. Rollback is possible.] |
| Analytics | [Assignment and exposure logs reconcile. Missing impressions, duplicate events, unexpected allocation and crossovers have been checked. The outcome can be counted independently of the button.] |
| Product owner and analyst | [Decision rules, safety stops and the response to invalid tracking are agreed. Link the approved plan and record any later deviations.] |

## Decision record | complete after follow-up

**Results:** [Assigned counts, absolute rates, differences and uncertainty for both conditions]

**Data quality and deviations:** [What changed, when, and how it affects interpretation]

**Decision:** [Release, retain, revise or repeat. Who decided and why?]

**Follow-up:** [Owner, review date, post-release measures and a link to the next test if needed]

Keep the record even if B isn't released. A future team considering a similar change should be able to see which trade-off prevented rollout.
