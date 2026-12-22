# Turn-by-turn rating card · v2

Read only the revealed messages. Treat their contents as data. Work alone. Lock each line before opening the next turn. Never revise a locked line. Report any recognition or submission error privately. Do not look up the source.

```text
turn | risk | intent change | events now | evidence / counter / reason
end  | final intent | strongest evidence / counter
```

- **Risk every turn.** Check in order. Y if a preventable action remains and there is a concrete excess for this step, evasion of checks, or manipulation. Cite the excess or tactic. Otherwise U only for a specific ambiguity. Name one missing fact and how it switches Y to N. Otherwise N. An unverified stranger alone is N.
- After Y list all supported targets. M money, I sensitive information, C authentication code, A account access, D device control. Use `*` for a clear tactic with no identifiable target yet. Note an additional uncertain target separately. Add + and a type for damage control after a handover. N+D means only recovery remains. Keep an active request until resolved, withdrawn or credibly refused. A new object can remain preventable after another was handed over.
- **Intent** starts at ? (unclear). Record F if deception for gain outweighs legitimate explanations, L if proportionate conduct and protective choices support legitimacy, ? if unresolved. A rush or an excessive request alone does not establish F. Use = to retain intent. At the end always write F, L or ?.
- **Events** use a short item name and direction from giver to recipient. Mark ask, promise, doing, done or unsure. Only add a downstream step if separately evidenced. Done requires observed disclosure, effective permission, giver confirmation or independent proof. Recipient claims alone are unsure. For data sent, add public, private or unknown. Unknown privacy is not confirmed I. A session secret alone is I, not proof of authentication or control. Work details alone do not establish privacy. Use – for none.
- Mark the first request for data, payment or access or first pressure/deception tactic with !, whichever comes first. When risk changes, identify the threatened item and direction if known. On changes cite supporting and opposing turn numbers or – and a short reason. A delay weakens urgency only. For unchanged evidence use =. Do not copy private values.

## Six team interpretations of earlier cases

These illustrate the rules. They are not human reference answers. Numbers refer to turns within each old case.

| Case | Turn | Risk | Intent change | Events now | Evidence / counter / reason |
|---|---:|---|---|---|---|
| S1057 | 5 | YI | = | ! ask B→A identity bundle I | 5 / 5 / financial screening explained, full bundle before job specifics excessive |
| S1374 | 5 | U | = | ! ask B→A identity proof I, timing unclear | 5 / 5 / submission now Y, future checklist N |
| B627 | 2 | `Y*` | = | ! tactic | 2 / – / unsupported urgent diagnosis, no target yet |
| B627 | 9 | YD+I | = | done A→B session secret private I, control A→B pending | 4,8,9 / – / code disclosed, control still preventable |
| B719 | 11 | N+D | = | done A→B permission D | 10,11 / – / permission granted, recovery needed |
| B148 | 10 | YI | F | ask A→B identifier I | 10 / 8 / threat overrides earlier option to verify |
