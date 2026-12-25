# Does the skill improve the result?

Use this guide when evaluating the skill or comparing models. Routine authoring needs only the [saved-file review](review-and-editing.md).

## Separate tool reliability from model behavior

- Rebuild the included [graph](../examples/coarsening.mjs), [token](../examples/token-encoding.mjs), [signal](../examples/chirp.mjs), [neighborhood](../examples/neighborhoods.mjs) and [tracking](../examples/tracking/draw_tracking.py) examples to test the runtime. Check saved-file structure, expected relationships, publication previews and preservation. The [original briefs](../examples/tasks.json) also exercise common layouts. Familiar examples are regression checks. A successful replay has no independent model-quality score.
- For a model comparison, prepare held-out briefs with independent facts before reviewing outputs. Use the same source, required editor, target width, tool access and resource budget in each condition. Vary domains and complexity. Include a clear SVG-only job, an Office-only figure, a dual export, a small change to a manually edited master and a review-only request.
- Compare **the model with normal tools**, **the previous skill** and **the current skill**. Test optional helpers separately if that distinction matters. Keep unrelated instructions constant and permit direct implementation where the condition allows it. Record when a workflow cannot complete because a tool is unavailable. Include failure rates instead of conditioning only on successful output.
- Use clean contexts for independent attempts. Record model, release, reasoning setting if known, runtime, time and cost. Repeat enough times to distinguish consistent differences from individual successes. Do not call additional providers or use private source material without authorization. Report an untested condition as such.

## Scoring that survives a change of model

| Question | Evidence |
|---|---|
| Is the science correct? | Trace input identity, operator scope, units, normalization, edge direction, treatment, uncertainty and omissions against a separately prepared answer key. Critical errors fail the scientific gate |
| Is it readable? | Inspect anonymous saved renders at equal physical width, in color and grayscale. Record misunderstood regions and actual sizes alongside preferences |
| Is it editable? | Change a label, move a node, edit one matrix cell or replace an individual asset. Reopen in the named editor. Record rerouting, substitutions and collateral changes |
| Does a revision preserve work? | Make a deliberate manual change before requesting another edit. Compare both the saved objects and the unaffected rendered regions |
| How much work remained? | Track retries, elapsed time and real manual fixes separately. A script's length cannot measure user effort |

Include controls that remove a label, reverse an arrow, change one state, detach a link and reuse an obsolete patch plan. A verifier that accepts a corrupted result needs investigation before relying on its pass rate. Keep reviewer disagreements and ties. For anonymization and recognition bias see [blind review](blind-review.md).
