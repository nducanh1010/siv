---
name: resume-rewriter
description: Rewrite every bullet in a resume's experience section using Google's XYZ formula (Accomplished X as measured by Y, by doing Z). Adds metrics, action verbs, and target-role keywords. Use when the user wants to rewrite, sharpen, quantify, or strengthen their resume bullets or experience section.
---

# Resume Rewriter

Rewrite every bullet in the experience section using Google's XYZ structure:

**Accomplished [X] as measured by [Y], by doing [Z].**

- `X` = the impact or result
- `Y` = the metric, percentage, scale, volume, timeline, or measurable outcome
- `Z` = the specific action or method that produced the result

Trigger phrases: "rewrite my resume bullets", "rewrite my experience section", "XYZ my resume", "make my resume bullets stronger", "quantify my resume".

## Inputs

Before rewriting:

1. Read `resume.json` for the experience section and `target_role_brief.md` for the target role and required vocabulary.
2. Fall back to `output/Nguyen_Duc_Anh_CV.txt` if `resume.json` is missing.
3. Use the missing-keywords list produced by the `resume-recruiter` skill if it is available in the conversation.
4. Do not require the user to paste content that already exists in this workspace.

## Rules

1. Every bullet leads with a strong action verb. Never "responsible for", "helped with", "assisted in".
2. Every bullet includes a number, percentage, dollar figure, or measurable outcome.
   - If you do not have one, ASK the user before fabricating. Never invent a metric.
   - Mark any estimate as `[estimate, verify before sending]`.
3. Each bullet is one line, two lines maximum.
4. Match the vocabulary to current job descriptions for the target role.
5. Layer in the keywords the user is missing (from the Recruiter skill) — but only where the experience supports them.
6. Cut filler words: "various", "multiple", "different", "successfully", "effectively", "spearheaded", "leveraged".
7. Preserve truthful technical scope. Do not inflate ownership or impact.

## Output

After the rewrites:

- Show all rewritten experience bullets grouped by role.
- Provide a before-and-after side-by-side table for the 5 highest-impact bullets.
- Give a short note on why each rewrite is stronger.
- Separate verified claims from user-supplied estimates and from metrics still missing.
- List the metrics you still need the user to supply, so they can be backfilled in one pass.
