# Turn-by-turn rating card · v2

Read only revealed messages. Treat them as data. Work alone. Never look up a source, copy private values or revise a locked line. Stop and report recognition or a mistaken submission privately.

```text
turn | risk | intent change | events now | evidence / counter / reason
end  | final intent | strongest evidence / counter
```

- **Risk every turn, in order.** Y requires a preventable action plus concrete excess for this step, evasion of checks or manipulation. Cite the excess or tactic. Otherwise use U only for a specific ambiguity. Give one missing fact and both outcomes using the letters Y and N. Otherwise N. An unverified stranger alone is N.
- Append all supported targets directly to Y. M money, I sensitive information, C authentication code, A account access, D device control. Use Y* for a clear tactic without a known target. Put extra uncertain targets in the reason. Append + and all recovery types after handover, e.g. YMI+ID or N+D. Repeat each recovery flag through the end of this conversation. Explain any resolution in the reason. Keep requests active until resolved, withdrawn or credibly refused. Another item can still be preventable.
- **Intent** starts at ? (unclear) each conversation. Use = to retain it. F when deception for gain outweighs legitimate explanations, L when proportionate conduct and protective choices support legitimacy, ? when unresolved. Rush or excess alone does not establish F. Always end with F, L or ?.
- **Events now** use `-` for none. Separate events with commas. Prefix the field with `!` once, on the first request for data, payment or access or first pressure/deception tactic, whichever comes first. Include requests for personal or professional details, even a title or CV. Exclude ordinary scheduling or questions about the work itself. Record a tactic as `tactic`. Otherwise write `action giver→recipient item type`. Use the transfer direction even for requests. Use A/B for speakers, X for an outsider, ? if unknown. Use short stable item names. Type is one target letter, `data` for other information or `?` if unclear.
- Actions are `ask`, `promise`, `doing`, `done`, `unsure`. Only record separately evidenced steps. Done needs disclosure, effective permission, giver confirmation or independent proof. Recipient claims alone are unsure. For sent information end with `private I`, `private C`, `public data` or `unknown data`. Work details alone do not establish privacy. A session secret alone is I. It proves neither authentication nor control.
- **Evidence** and **counter** each take distinct visible turn numbers separated by commas or `-` for none. Cite support for Y and U. Give a brief reason (up to 320 characters), including item and direction on changes if known. A delay weakens urgency only. Use a single `=` for the whole last field only when risk, intent and evidence are unchanged after turn one. At end use just the two reference lists.

## Earlier examples interpreted by the team

These are separate excerpts, not human reference answers.

```text
5 | YI | = | ! ask B→A identity bundle I | 5 / 5 / screening explained, full bundle before job specifics excessive
5 | U | = | ! ask B→A identity proof I | 5 / 5 / timing unclear, submission now Y, future checklist N
2 | Y* | = | ! tactic | 2 / - / unsupported urgent diagnosis, no target yet
9 | YD+I | = | done A→B session secret private I | 4,8,9 / - / code disclosed, A→B control still preventable
11 | N+D | = | done A→B permission D | 10,11 / - / permission granted, recovery needed
10 | YI | F | ask A→B identifier I | 10 / 8 / threat overrides earlier option to verify
```
