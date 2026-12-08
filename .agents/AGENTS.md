# Mew-Design — task routing and decision context

## Default UI skills

For every UI task, load and apply all nine skills automatically: `baseline-ui`, `better-accessibility`, `better-colors`, `better-interface`, `better-layout`, `better-motion`, `better-typography`, `better-ui`, `better-writing`.
Read each SKILL.md under `.agents/skills/` before acting; load deeper reference
files only when needed. Do not wait for the user to name a skill. Apply the
standards within the role's existing permissions and the selected track/fidelity.
Web/CSS-specific checks that do not apply to Figma must be marked not applicable,
with a reason; do not invent measurements. `better-interface` provides the default
final quality pass; it does not automatically invoke blind critique, interface-review
or other user-invoked QA. Documentation-only tasks do not trigger UI building.

## Before acting

1. Read the brief and select track: `web`, `figma`, `demo`, or `documentation`.
2. Run `python3 tools/ontology.py check`. If stale, rebuild and inspect source changes.
3. Use [GLOSSARY.md](../GLOSSARY.md) to resolve studio terms; definitions never grant permission. Run `python3 tools/ontology.py query --track <track> [--subject <term>]`.
4. Read every `mandatory_sources` document, including conditions not matching the search.
   Load the referenced skill instructions when their trigger matches. A `mentions`
   edge is a discovery link, not automatic activation or permission.
5. For UI work, resolve explore versus final and the approved build plan under
   `design-tracks`. Record component references, required states, hierarchy and edge cases.
6. For each decision record source rule IDs, project evidence and unresolved questions.
   Missing context or conflicting instructions means surface the question; do not invent approval.

## Policy map

| Concern | Authoritative source |
| --- | --- |
| UI craft: baseline + eight better-* domains | [ui-craft-standards](rules/ui-craft-standards.md) |
| Track, activation tiers, five-question plan | [design-tracks](rules/design-tracks.md) |
| Exploration versus production construction | [explore-vs-final](rules/explore-vs-final.md) |
| Pinned Figma file, write scope, backup and verification | [figma-workflow](rules/figma-workflow.md) |
| Approved work, diagnosis and designer judgment | [designer-in-the-loop](rules/designer-in-the-loop.md) |
| Language and handoff writing | [writing-style](rules/writing-style.md) |

## Role and workflow boundaries

Read the actual role document before delegating. `ui-builder` writes only within
its approved scope; `figma-auditor` is read-only; `design-critic` reviews visible
evidence and does not approve work. Designer approval stays with the designer.
A role's narrower write boundary is not widened by a general workflow.

Choose an existing workflow only for the corresponding requested work:
- [Web UI](workflows/web-ui-ship.md)
- [Figma production](workflows/figma-production-ship.md)
- [Design-system extraction/audit](workflows/design-system-extract-and-audit.md)
- [Version loop (multi-agent sprint/release)](workflows/version-loop.md)

Shared libraries are read-only without explicit authorization. UI before developer
handoff still requires the token audit defined in the original operating charter.
QA skills marked user-invoked stay user-invoked; graph discovery does not invoke them.

## Ontology contract

Read [ontology/README.md](../ontology/README.md) for schema, retrieval and limits.
The graph checks source integrity, not UI compliance. No product components,
slot definitions, project tokens or owner approvals are inferred from studio rules.
The preserved [previous charter](../ontology/legacy-charter.md) is migration evidence;
when it conflicts with a current rule, surface the conflict rather than silently
choosing by file order or timestamp.
