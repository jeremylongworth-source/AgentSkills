# Creator YouTube Local Production Bundle Brief

## Problem

Creators need a repeatable way to turn a curated topic backlog into YouTube
video packages without relying on cloud editing or automatic publishing. The
workflow has to produce scripts, assets, render manifests, local FFMPEG exports,
validation notes, metadata drafts, and publishing checks while keeping factual
claims, rights, AI disclosure, and upload approval human-reviewed.

## Target User

Creator-founders, YouTube operators, editors, channel producers, technical
creators, educators, solo builders, and small creator teams producing recurring
narrated explainer videos from a topic backlog.

## Included Skills

- `content-pillars`: define channel promise, topic lanes, recurring series, and
  what not to cover.
- `content-calendar`: plan weekly batches, backlog status, review gates, and
  production cadence.
- `video-script`: create scripts, voiceover, storyboard beats, visual notes,
  CTAs, and cutdown opportunities.
- `thumbnail-title-brief`: produce truthful title packs and thumbnail concepts.
- `ai-media-prompt-brief`, `ai-video-prompt-pack`, and
  `social-asset-production`: plan generated or assembled visuals, b-roll,
  thumbnail assets, prompt briefs, and source-asset constraints.
- `vtk-professional-rendering`: create and validate procedural scientific and engineering 3D scenes, with renderer-independent geometry, premium materials and lighting, frame capture and review gates.
- `local-video-assembly`: create FFMPEG render manifests, assemble local
  video/audio/caption packages, export MP4 drafts, and validate with `ffprobe`.
- `creator-production-ops-brief`: organize owners, source assets, dependencies,
  batch handoffs, and weekly capacity.
- `publishing-checklist`, `usage-rights-checklist`, and
  `creator-reputation-risk-review`: review metadata, captions, rights,
  provenance, AI labeling, brand safety, and hold/revise/go decisions.
- `concise-technical-writing`: tighten briefs, metadata drafts, reviewer notes,
  and handoff summaries.

## Context Files

- `TOPIC_BACKLOG.md` or `TOPIC_BACKLOG.csv`: `id`, `topic`, `audience`,
  `promise`, `angle`, `source_notes`, `target_length`, `status`, `risk_flags`,
  and `review_owner`.
- `CHANNEL_PILLARS.md`: audience promise, topic lanes, recurring formats,
  proof points, boundaries, and avoid list.
- `EPISODE_PACKAGE.md`: script, storyboard, voiceover, asset list, title and
  thumbnail brief, metadata draft, review status, and open issues.
- `RENDER_MANIFEST.json`: scene order, durations, source files, captions,
  audio, output profile, and validation expectations.
- `RIGHTS_AND_DISCLOSURE.md`: source provenance, license notes, AI assistance,
  synthetic-media questions, sponsor/affiliate flags, and reviewer decisions.
- `FFPROBE.txt` and `REVIEW_NOTES.md`: export validation, quality issues,
  missing assets, and go/revise/hold recommendation.

## MCP Preset Intent

Use documentation research for current YouTube, platform, disclosure, caption,
upload, encoding, or provider rules when exact tactical guidance materially
affects a package. Keep YouTube Studio, publishing tools, social accounts,
storage, analytics, sponsor systems, and generation providers read-only unless
the user explicitly approves a specific action.

## Safety Rules

- Do not publish, upload, schedule, mark approved, contact sponsors, or change
  channel settings without explicit human approval.
- Do not claim YouTube compliance, disclosure sufficiency, copyright clearance,
  sponsor approval, platform safety, or commercial-use permission.
- Do not fabricate facts, source notes, audience metrics, personal experience,
  provenance, licenses, captions, transcripts, or AI/tool settings.
- Hold videos with unclear rights, missing source review, unresolved claim
  checks, synthetic-media disclosure questions, broken audio/captions, or
  misleading title-thumbnail packaging.
- Require human review for sponsored, affiliate, AI-generated, regulated,
  legal, medical, financial, political, crisis, or reputation-sensitive videos.

## Pilot Metrics

- Operational: time from backlog topic to complete local episode package.
- Quality: creator/editor revision rate on scripts, manifests, captions, and
  final MP4 exports.
- Reliability: percent of exports passing `ffprobe`, caption, and audio-sync
  checks on the first reviewed render.
- Trust: percent of packages with complete rights, provenance, disclosure, and
  factual-claim review notes before upload.

## Acceptance Criteria

- The bundle installs with a dry run.
- Given one backlog topic, the workflow produces a complete episode package
  with script, storyboard, voiceover text, render manifest, captions, title and
  thumbnail brief, publishing checklist, `final.mp4`, `FFPROBE.txt`, and review
  notes.
- `ffprobe` confirms video stream, audio stream, duration, resolution, frame
  rate, and expected codecs; captions are readable and synced.
- Publishing review returns `go`, `revise`, or `hold`.
- Upload, scheduling, sponsor, rights, synthetic-media disclosure, and
  platform-policy decisions remain human-reviewed.

## Long-form YouTube retention triggers

For narrated educational YouTube long-form videos, plan one primary spoken
"Like and Subscribe" reminder immediately after a meaningful earned reveal,
not before delivering value. Preserve 1–2 seconds of reaction silence
after the reveal; then use a brief (approximately 4–7 second) contextual CTA
and transition into the next genuine unanswered question. Avoid interrupting
proof, explanations, or the opening hook. Use restrained on-screen motion
without obstructing evidence or captions. An optional final subscribe
end-screen prompt must not repeat a lengthy spoken CTA.

Record the reveal, hold, CTA wording, provisional timestamp, visual cue,
next question and timing allowance in the storyboard and narration handoff.
Replace filler rather than padding runtime. Verify actual voice and overlay
timing at master QA. After release, review the retention curve before,
during and after the CTA and subscribers gained where available; separate
observations from causal hypotheses and do not claim guaranteed retention
improvement. This rule is for long-form, not an automatic Shorts requirement.

## Educational series production standard (post-pilot)

Apply this profile to recurring local educational explainers when selected by the
owner. It is not a universal channel format or a requirement to use Blender.

### Gate sequence

1. Charter: viewer promise, audience, evidence, proposed packaging and explicit
   scope. Preflight runtime dependencies, available source assets, recording
   workflow and rendering capacity before committing to application claims.
2. Proof: record source version and digest, fixture bytes, commands, actual
   outputs and exit codes. Distinguish executed checks, independent mathematical
   demonstrations, source-inspected expectations and untested desktop paths.
   Never substitute a mock verifier and call it genuine acceptance. Label
   synthetic examples, manual handoffs and unresolved evidence visibly.
3. Script and record: write complete thought blocks with a purpose and visual
   treatment for each deliberate hold. Use the approved narrator; supply clean
   spoken text, annotated scene blocks and a pause map. Plan roughly two seconds
   at significant boundaries, often two to three at major reveals; vary naturally.
   Preserve existing voice timing and extend runtime unless a cap is explicit.
4. Timing lock: review actual narration and phrase boundaries before full motion
   rendering. Silence detection is provisional, not semantic alignment. Record
   frame-indexed scene, caption, CTA and end-screen boundaries. Keep the earned
   reveal visible through the reaction hold and concise CTA, then bridge to a
   real question. Do not force pauses at every sentence.
5. Motion and audio: use purposeful progressive visual reveals, not arbitrary
   movement. Verify numerical typography and diagram relationships. Never freeze
   an in-progress fade as a reading hold. Target native 1920x1080 source artwork
   and native 30 fps motion for key sequences, or disclose fallback sampling and
   upscale; UHD only when specified. Render/cache independent scene clips; keep
   narration, music and effects separate and use selective cues and quiet holds.
6. Package: prepare three distinct truthful title-thumbnail hypotheses for
   eligible long-form A/B/C tests when the channel profile requires it. Generate
   independent full-size promotional artwork rather than video stills or cropped
   concept sheets by default. Verify text and equations, mobile legibility, export
   size and format, and compare in a representative competitive feed. Predicted
   winners are hypotheses. Check current platform eligibility before upload.
7. Review: deliver clean video, separate caption draft if not listening-verified,
   metadata and evidence, manifest, stream/decoding QA and known issues. Inspect
   beginning, reveal, overlays, transitions and end screen; confirm no internal
   notes or fixed next-video titles. Reserve the owner-approved generic final
   20-second widget composition when applicable. Check current platform rules.
8. Publication: require explicit owner approval and record published/scheduled
   status only when confirmed. Use the channel's category, playlist and current
   public links; do not treat an approved illustrative video as application test
   acceptance. Independently compose companion Shorts where scoped; do not impose
   long-form CTA or narration on a silent vertical educational pillar.
9. Measurement: log publication date, video ID, packaging variants, test state,
   CTA/scene timestamps, source exports and comparable observation windows.
   Keep production reliability, viewer performance and technical acceptance
   separate. Feed observed results into the next topic/packaging iteration.

### Quality and release records

Maintain one versioned episode manifest with source and output checksums,
asset provenance, measured timing, exact frame count, native and delivered
resolution/fps, cache keys (asset + timing + render parameters), claim evidence
status, review gates and owner decisions. Stream-copy unchanged audio or picture
where compatible; verify payload identity after remux. Validate complete decoding,
monotonic constant-frame-rate timestamps, matching durations and end-screen
boundaries. Inspect actual frames and listen in context; numeric QA alone cannot
certify semantic sync, audio balance or captions. Record failed renders and
fallbacks; invalidate only affected scenes and dependent assembly steps. Do not
present a partial render, draft caption or untested result as final verification.

Track time spent, render retries, first-pass gate results, owner revisions and
exceptions prospectively; do not reconstruct missing historical time metrics.
