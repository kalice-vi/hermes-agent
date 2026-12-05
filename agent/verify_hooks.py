"""Verification-loop helpers for the ``pre_verify`` round-end gate.

After code edits the loop fires ``pre_verify`` (directives resolved by
:func:`hermes_cli.plugins.get_pre_verify_continue_message`). The shipped coding
guidance rides on the evidence-based verification-stop nudge rather than a second
default stop gate, so default token cost stays tied to the "missing verification
evidence" decision while ``pre_verify`` remains free for user/plugin policy.
"""

from __future__ import annotations

from typing import Any, Optional

from utils import is_truthy_value

DEFAULT_MAX_VERIFY_NUDGES = 3

# Appended to the verification-stop nudge when code lacks fresh evidence. Mirrors
# the user-facing "clean your work" workflow without adding its own model turn.
CODING_VERIFY_GUIDANCE = (
    "[Coding] Before you run tests/linters or call this done: if this is "
    "creative UI/visual work, hold off on tests and linters until the user says "
    "they like the result or you're about to commit. And before every commit, "
    "clean your work: keep it KISS/DRY, match the surrounding code style, and be "
    "elitist, shorthand, clever, concise, efficient, and elegant."
)


def max_verify_nudges(config: Optional[dict[str, Any]] = None) -> int:
    """Bound on consecutive ``pre_verify`` continue directives per turn (>= 0)."""
    try:
        return max(0, int(_agent_cfg(config).get("max_verify_nudges")))
    except (TypeError, ValueError):
        return DEFAULT_MAX_VERIFY_NUDGES


def pre_verify_needs_edits(config: Optional[dict[str, Any]] = None) -> bool:
    """Whether a turn must have edited files before ``pre_verify`` may keep it going.

    Default ``True`` is the historical gate: the hook is a verification loop, and a turn
    that changed nothing has nothing to verify. A plugin whose policy is not about edits -
    a guidance walk that has to be read before the artifact is written, for instance -
    can set ``agent.pre_verify_requires_edits: false`` and be consulted on turns too. The
    setting only widens *eligibility*; each hook still decides, and ``max_verify_nudges``
    still bounds how many times any hook may spend a turn.
    """
    return is_truthy_value(_agent_cfg(config).get("pre_verify_requires_edits", True),
                           default=True)


def coding_verify_guidance(config: Optional[dict[str, Any]] = None) -> Optional[str]:
    """Return the optional guidance appended to verification-stop nudges."""
    if not is_truthy_value(_agent_cfg(config).get("verify_guidance", True), default=True):
        return None
    return CODING_VERIFY_GUIDANCE


def _agent_cfg(config: Optional[dict[str, Any]]) -> dict[str, Any]:
    if config is None:
        try:
            from hermes_cli.config import load_config

            config = load_config()
        except Exception:
            config = {}
    agent_cfg = config.get("agent") if isinstance(config, dict) else None
    return agent_cfg if isinstance(agent_cfg, dict) else {}


__all__ = ["CODING_VERIFY_GUIDANCE", "DEFAULT_MAX_VERIFY_NUDGES", "coding_verify_guidance", "max_verify_nudges", "pre_verify_needs_edits"]
