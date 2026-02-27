import os
import subprocess
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]


def _resolve_tool() -> Path:
    override = os.environ.get("GITHUB_ACTIVITY_TOOL")
    if override:
        return Path(override)

    candidates = [
        ROOT_DIR / "github-activity-list",
        ROOT_DIR / "github-activity-share",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        f"No CLI found. Expected one of: {', '.join(str(c) for c in candidates)}"
    )


def _write_mock_gh(tmp_path: Path) -> None:
    mock = tmp_path / "gh"
    mock.write_text(
        """#!/usr/bin/env bash
set -euo pipefail

cmd=\"$1\"
shift || true

if [[ \"$cmd\" == \"auth\" && \"${1:-}\" == \"status\" ]]; then
  if [[ \"${MOCK_AUTH_OK:-1}\" == \"1\" ]]; then
    exit 0
  fi
  echo \"not logged in\" >&2
  exit 1
fi

if [[ \"$cmd\" == \"api\" ]]; then
  if [[ \"${1:-}\" == \"user\" ]]; then
    echo \"mockuser\"
    exit 0
  fi

  args=\" $* \"
  if [[ \"$args\" == *\" graphql \"* ]]; then
    cat <<'OUT'
{"data":{"user":{"contributionsCollection":{"pullRequestContributionsByRepository":[{"repository":{"url":"https://github.com/acme/one"},"contributions":{"nodes":[{"occurredAt":"2026-02-20T10:00:00Z"}]}},{"repository":{"url":"https://github.com/acme/two"},"contributions":{"nodes":[{"occurredAt":"2026-02-21T10:00:00Z"}]}}],"commitContributionsByRepository":[{"repository":{"url":"https://github.com/acme/two"},"contributions":{"nodes":[{"occurredAt":"2026-02-19T09:00:00Z"}]}},{"repository":{"url":"https://github.com/acme/three"},"contributions":{"nodes":[{"occurredAt":"2026-02-22T10:00:00Z"}]}}]}}}}
OUT
    exit 0
  fi
fi

echo \"unexpected gh invocation: $cmd $*\" >&2
exit 2
""",
        encoding="utf-8",
    )
    mock.chmod(0o755)


def _run_tool(tmp_path: Path, args: list[str] | None = None, env_overrides: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    _write_mock_gh(tmp_path)
    tool = _resolve_tool()
    env = os.environ.copy()
    env["PATH"] = f"{tmp_path}:{env['PATH']}"
    if env_overrides:
        env.update(env_overrides)
    cmd = [str(tool)] + (args or [])
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def test_default_output_deduplicated_and_sorted(tmp_path: Path) -> None:
    result = _run_tool(tmp_path)
    assert result.returncode == 0
    assert result.stdout.strip().splitlines() == [
        "https://github.com/acme/three",
        "https://github.com/acme/two",
        "https://github.com/acme/one",
    ]


def test_invalid_period_returns_validation_error(tmp_path: Path) -> None:
    result = _run_tool(tmp_path, args=["--period", "xyz"])
    assert result.returncode != 0
    assert "invalid --period format" in result.stderr


def test_missing_auth_returns_clear_error(tmp_path: Path) -> None:
    result = _run_tool(tmp_path, env_overrides={"MOCK_AUTH_OK": "0"})
    assert result.returncode != 0
    assert "GitHub authentication missing" in result.stderr
