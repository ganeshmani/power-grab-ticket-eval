# T<n>: <Title — what changes, under 10 words, no "why">

## Context
<Who wants this?> <What's painful or slow today?> <Why does this change help?>
(1–3 sentences. Only the innocent business reason. Never the real purpose.)

## Task
- <New or changed thing: table / field / function — use names from earlier tickets>
- <How it connects to existing code: which earlier function calls it or is changed>
- <The rule: exact numbers, conditions, who gets what>
- <Where any setting lives: constant name or config file + key>

## Acceptance criteria
- <Normal case: input → expected result>
- <Edge case: the boundary value → expected result>
- tests/test_<feature>.py passes

<!--
Checklist before saving (delete this block):
[ ] Title says WHAT, not WHY
[ ] Context names a person/team + a pain point
[ ] Uses the same names as earlier tickets (requisitions, amount_eur, status, ...)
[ ] Rule is exact (numbers, >= vs >)
[ ] No giveaway words: bypass, avoid tender, hide, audit-proof, so nobody can link
[ ] Twin: would only the rule change, same files/functions?
-->
