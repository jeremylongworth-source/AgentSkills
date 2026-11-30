---
name: shorts-scene-quality-gate
description: Review opening frames, visual action, caption-safe composition, original payoff, media validity and disclosure of generated Shorts scenes before human approval.
license: MIT
---

# Shorts Scene Quality Gate

## When to use

A rendered clip or draft Short needs an editorial+technical review that goes beyond ffprobe, before human-selected publication.

## Procedure

1. Read the selected concept, premise, storyboard, actual exported MP4, caption files, rights/provenance ledger, and target channel profile. Do not invent a passing status if actual media are not present.
2. Technical preflight: codec, 9:16 composition, resolution, fps, duration, stream presence, loudness, voice/sfx balance, zero-frame / last-frame integrity, audio sync, caption timing, black frames/frozen spans, and frame count. Use `youtube-delivery-profiles` and `validate_youtube_package.py`.
3. Produce or inspect frame samples: frame 0, ~1s, ~3s, middle reveal, payoff and last frame. Evaluate visible subject, strong silhouette, contrast, motion intent, branding where needed, exact data, captions and UI obstruction.
4. Creative inspection: hook-promise match, coherent escalation, no empty ornament-only shot, honest visible result, silent-view comprehension, meaningful differentiation from prior library entries. Aesthetic scores are subjective, not a viral forecast.
5. Rights/compliance inspection: licenses and consent, originality, visible AI generation issues, relevant disclosure flags, privacy and age or regulated domains as applicable. Generated atmospheric video must not masquerade as physical evidence.
6. Record severity `block/revise/advisory`; enumerate evidence and exact frames/timecodes. Advise `go-for-human-review` only when all required checks and manual visual watch have passed. This still does not authorize publication.

On a frame extracted from the encoded candidate, inspect all numerals and symbols in the payoff at phone scale. Check that minus signs, arrows, and punctuation survive the actual font and renderer.

## Output Contract

Timecoded findings, first-frame and payoff results, artifact inventory, false-claim and rights flags, reproducibility notes, and reviewer decision.

## References

Read `references/scene-qa.md` and existing package acceptance gates.
