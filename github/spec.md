# GitHub Activity Share CLI - Spec

## Intent
Build a small CLI tool that lets a user share recent GitHub code contribution activity by outputting repository URLs contributed to within a selected time period.

## Scope
- Fetch repositories the authenticated user has contributed code to within a time window.
- Include both public and private repositories the user can access.
- Output deduplicated repository URLs in plain text (one URL per line).

## Requirements
- Default period: `30 days`
- Period input: single flag `--period <value>`
- Supported period formats:
  - `Nd` for days (example: `30d`)
  - `Nm` for months (example: `6m`)
  - `Ny` for years (example: `1y`)
- Contribution definition for v1: code contributions only
  - Commits authored by the user
  - Pull requests opened by the user
- Exclusions for v1:
  - Issues-only activity
  - Review-only activity
  - Owner/org filtering
  - Metadata output

## CLI Behavior
- Command name (placeholder): `github-activity-share`
- Default run:
  - `github-activity-share`
  - Equivalent to `github-activity-share --period 30d`
- Custom period examples:
  - `github-activity-share --period 14d`
  - `github-activity-share --period 6m`
  - `github-activity-share --period 1y`
- Output behavior:
  - Deduplicated repository URLs
  - Plain text, one URL per line
  - Stable ordering preferred (most recent contribution first)

## Auth & Data Source
- Prioritize the simplest implementation path.
- Candidate approaches:
  - GitHub CLI (`gh`) auth/session and API access
  - Direct GitHub API calls (REST or GraphQL) with token auth
- Requirement:
  - Clear error on missing or invalid authentication

## Error Handling
- Invalid `--period` format returns a clear validation error.
- API/auth failures return clear user-facing errors.

## Non-Goals (v1)
- Dashboard or visualization
- JSON/CSV output
- Owner/org filtering
- Per-repo metadata (for example, contribution type/date)

## Future Enhancements
- JSON/CSV output modes
- Optional metadata per repo (last contribution date, contribution type)
- Owner/org filters
- Optional inclusion of issues/reviews as contribution signals

## Success Criteria
- Running the CLI without flags returns deduplicated repo URLs for the last 30 days.
- Running with `--period` returns deduplicated repo URLs for that window.
- Output is directly shareable as plain text.
- Errors are clear for auth issues, invalid period input, and API failures.
