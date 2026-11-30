---
name: youtube-delivery-profiles
description: Apply current YouTube Shorts, long-form, thumbnails, channel branding, caption and encoding constraints to reusable creator production packages. Use when choosing aspect ratios, render presets, upload eligibility, packaging formats and technical delivery gates.
license: MIT
---

# YouTube Delivery Profiles

1. Resolve video format based on intended placement, duration, current YouTube classification and target channel. Do not assume every vertical export is classified as a Short.
2. Load the channel profile and platform matrix. Verify mutable platform facts against current official sources before production handoff. Record documentation check date.
3. Use 1080x1920 for routine 9:16 Shorts; 1920x1080 for routine 16:9 long form, unless the brief requests higher resolution. Prefer MP4/H.264 progressive, AAC stereo at 48 kHz, and BT.709 SDR for compatibility; preserve captured frame rate where practical.
4. Establish title, description, thumbnail, caption and AI disclosure requirements. For synthetic narration, record the exact voice and evidence covering use of the generated audio. For rasterized text, record the font and terms for rendered video. Check rights before rendering so asset substitutions can be reviewed as new revisions.
5. Pass format and scene durations into `local-video-assembly`. After rendering, run the package QA validator; explicitly label soft advisories versus failures.
6. Return `go-for-human-review`, `revise`, or `hold`, with evidence, never publication approval.

## Known time-sensitive rules (as researched 2026-11-07)

- Standard-channel square/vertical uploads <=180 seconds generally qualify as Shorts under YouTube's post-Oct-15-2024 classification rule.
- For videos >60 seconds with a third-party copyright claim, the Short can be globally blocked. This is not equivalent to blanket permission to use music in shorter Shorts.
- Thumbnail guidance as currently documented: 3840x2160 (video) and 2160x3840 (Shorts), JPG/PNG, 50 MB desktop upload cap; video has a different mobile cap.
- Verify the thumbnail workflow for the target account and surface. The mobile Shorts workflow offers frame selection. Desktop Studio documents custom image upload for verified accounts. Keep a usable in-video frame and verify the actual controls before authorized release.
- Never invent exact UI safe-area pixels: inspect target device overlays and verify visually. The 9:16 illustration is not a specification.

## Output Contract

- Format profile and exact encode/thumbnail settings
- Classification evidence and dated official links
- File inventory, `ffprobe` result, captions and image inspection
- Provenance / rights / disclosure / creator decisions still required
- QA status with hard errors versus soft warnings

## References

Read `references/platform-rules.md` and verify current platform requirements against official YouTube documentation.
