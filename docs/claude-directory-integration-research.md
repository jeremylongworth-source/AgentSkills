# Claude Directory Integration Research

Researched: 2026-09-25. Status: saved for future integration; no implementation,
submission, or publication performed.

## Opportunity

Make all appropriate open-source skillset projects easy to discover, install,
and use through supported plugin distribution channels, including Claude's
directory. AgentSkills is one upstream project in this broader goal, not the
only intended integration. This clarification was supplied by the owner on
2026-09-25; this note preserves it for later implementation.

The proposed shared packaging boundary is that specialist repositories retain
canonical skills and domain rules, while a separate distribution layer manages
selection, packaging, provenance, catalog metadata and host evidence. This
avoids duplicating the packaging system inside AgentSkills. The current status
of any separate implementation is outside the scope of this public note.

## Portfolio Goal and Suitability

Evaluate focused, existing skillsets as pilot candidates. Candidate selection
requires a separate compatibility and readiness review.

An appropriate project has an identifiable upstream owner and revision,
redistributable licenses, a useful bounded workflow, complete runtime resources,
and requirements compatible with the intended host. Projects needing unavailable
tools, unresolved licensing, or domain review remain candidates until those gaps
are resolved. A separate portfolio inventory is still needed to identify all
eligible projects; the broader goal does not silently expand PMGate's core v1.

Ease of use means a user can choose a clearly described workflow, install its
complete package without assembling repositories or references manually, invoke
a documented first task, and find update/removal instructions. Measure this with
a fresh installation and representative task on each advertised host. Keep
required authentication explicit and avoid optional connector setup by default.

## Verified Announcement

Anthropic's September 25 announcement describes two submission routes:

| Route | Submission input | Potential fit |
|---|---|---|
| Single MCP connector | Remote MCP server endpoint | A future AgentSkills service with actual hosted tools |
| Plugin bundle | GitHub repository containing skills, MCP servers, or both | A focused distribution package for existing AgentSkills workflows |

The developer portal is available to paid Claude accounts. It validates and
safety-scans submissions, exposes review status and feedback, and lets the
developer publish after approval. Published listings get usage and discovery
analytics. These are announcement claims, not results from a submission made
by this project. See the [official announcement](https://claude.com/de/blog/build-plugins-for-claude).

The submission portal destination was not independently verified in the dated
research. Follow the official announcement and verify the current destination
before resuming.

## Packaging and Runtime Evidence

Claude Code documents `.claude-plugin/plugin.json` for plugin metadata,
`skills/` for skill folders, and `.mcp.json` for optional MCP configuration.
Component files belong at the plugin root, outside `.claude-plugin/`.
Its local manifest check is `claude plugin validate <plugin-directory>`.
This validates packaging, not public-directory acceptance.
See the [plugin manifest reference](https://code.claude.com/docs/en/plugins-reference).

Claude's help documentation describes plugin skills across chat, Cowork, and
Claude Code, while hooks and sub-agents run in Cowork and Claude Code.
It also notes that custom connectors used through Cowork must be reachable
through Anthropic's cloud. Test each intended surface before advertising support.
See [Use plugins in Claude](https://support.claude.com/en/articles/13837440-use-plugins-in-claude).

Public directory submission and publishing to an organization's internal library
are separate distribution workflows. Do not substitute organization publishing
instructions for the public portal's requirements.

## Proposed AgentSkills Approach

This is a recommendation for later evaluation, not an approved implementation.

- Start with one existing, focused skillset, such as
  [engineering-delivery](../skillsets/engineering-delivery.yaml), instead of the
  entire catalog. Reuse its skills and supporting files from a pinned revision.
- Keep portable skills and YAML manifests authoritative. Generate or assemble a
  Claude-specific package at the adapter boundary, following
  [vendor neutrality](vendor-neutrality.md).
- Translate selected MCP presets into Claude configuration only where needed.
  Existing TOML presets are configuration inputs, not hosted MCP endpoints.
  A skills-only pilot avoids creating a service solely for distribution.
- Review routing and resource paths for Claude. Existing `agents/AGENTS.*.md`
  files are instruction templates; do not assume they are Claude sub-agent
  definitions. Preserve the existing [Claude Code setup](setup/claude-code.md).
- Coordinate the Claude adapter and directory track with the shared packaging
  boundary. Keep AgentSkills responsible for its upstream content and
  any bounded upstream fixes; preserve each specialist project's domain rules.
  Reconcile new work against the applicable distribution requirements.

## Resume Checklist

1. Recheck the official portal, current eligibility, review rules, and required
   listing fields. Confirm skills-only acceptance, repository visibility,
   plugin-root selection, and whether a marketplace manifest is required.
2. Inventory the owner's open-source skillset projects and assess suitability.
   Select a reviewed pilot, choose supported Claude surfaces, and assess the
   adapter changes against the applicable packaging requirements.
3. Assemble a versioned package with its license, resources, usage example, and
   only necessary MCP configuration. Document any authentication prerequisites.
4. Run repository validation and Claude plugin validation. Verify installation,
   skill discovery, resource resolution, one representative workflow, and any
   connector authentication in each claimed surface. Record observed results.
5. Prepare a reviewable listing and release artifact. Check the target project's
   current authorization and gates before submitting or publishing. Do not assume repository publication approval also authorizes a Claude
   directory submission. Portal approval and project release authority
   remain separate.

No review SLA, listing acceptance, integration compatibility, or submission
readiness has been established. Revalidate these dated findings before acting.
