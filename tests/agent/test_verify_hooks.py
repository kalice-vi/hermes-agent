"""Unit tests for the verification-loop policy (agent/verify_hooks.py).

The `pre_verify` user-hook aggregation lives in `hermes_cli.plugins`
(`get_pre_verify_continue_message`) and is tested in
`tests/hermes_cli/test_plugins.py`, alongside `get_pre_tool_call_block_message`.
"""

from __future__ import annotations

from agent import verify_hooks


class TestMaxVerifyNudges:
    def test_default_when_unset(self):
        assert (
            verify_hooks.max_verify_nudges({})
            == verify_hooks.DEFAULT_MAX_VERIFY_NUDGES
        )
        assert (
            verify_hooks.max_verify_nudges({"agent": {}})
            == verify_hooks.DEFAULT_MAX_VERIFY_NUDGES
        )

    def test_reads_and_coerces(self):
        assert verify_hooks.max_verify_nudges({"agent": {"max_verify_nudges": 5}}) == 5
        assert verify_hooks.max_verify_nudges({"agent": {"max_verify_nudges": "2"}}) == 2
        assert verify_hooks.max_verify_nudges({"agent": {"max_verify_nudges": -1}}) == 0

    def test_bad_value_falls_back(self):
        assert (
            verify_hooks.max_verify_nudges({"agent": {"max_verify_nudges": "x"}})
            == verify_hooks.DEFAULT_MAX_VERIFY_NUDGES
        )


class TestCodingVerifyGuidance:
    def test_enabled_by_default(self):
        assert (
            verify_hooks.coding_verify_guidance({})
            == verify_hooks.CODING_VERIFY_GUIDANCE
        )
        assert (
            verify_hooks.coding_verify_guidance({"agent": {}})
            == verify_hooks.CODING_VERIFY_GUIDANCE
        )

    def test_reads_truthy_config(self):
        cfg = {"agent": {"verify_guidance": "yes"}}
        assert verify_hooks.coding_verify_guidance(cfg) == verify_hooks.CODING_VERIFY_GUIDANCE

    def test_opt_out_via_config(self):
        off = {"agent": {"verify_guidance": False}}
        assert verify_hooks.coding_verify_guidance(off) is None


class TestPreVerifyRequiresEdits:
    """The pre_verify gate is about edits by default and can be widened by config.

    A guidance walk must be read before the artifact is written, so its stop-time hook is
    consulted on turns that only read pages. The default stays True: widening it without
    opting in would let any plugin spend turns on runs that changed nothing.
    """

    def test_defaults_to_requiring_edits(self):
        assert verify_hooks.pre_verify_needs_edits({}) is True
        assert verify_hooks.pre_verify_needs_edits({"agent": {}}) is True

    def test_explicit_true_keeps_the_gate(self):
        cfg = {"agent": {"pre_verify_requires_edits": True}}
        assert verify_hooks.pre_verify_needs_edits(cfg) is True

    def test_opt_in_removes_the_edit_precondition(self):
        cfg = {"agent": {"pre_verify_requires_edits": False}}
        assert verify_hooks.pre_verify_needs_edits(cfg) is False

    def test_opt_in_is_read_from_string_values(self):
        cfg = {"agent": {"pre_verify_requires_edits": "off"}}
        assert verify_hooks.pre_verify_needs_edits(cfg) is False

    def test_exported(self):
        assert "pre_verify_needs_edits" in verify_hooks.__all__
