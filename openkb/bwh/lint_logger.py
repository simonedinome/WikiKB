"""Logging layer for semantic lint runs.

Writes two files to wiki/reports/ for each run:
  lint_run_{run_id}.jsonl   — one JSON line per step, written progressively
  lint_summary_{run_id}.txt — human-readable summary written at run end

Token extraction from result.raw_responses is best-effort; if the LiteLLM
backend does not expose usage, fields are logged as None with a note.
"""
from __future__ import annotations

import json
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ── Pricing constants (Gemini 2.5 Flash standard, USD per million tokens) ──
# Update these if pricing changes or if using a different model.
COST_INPUT_PER_M: float = 0.30
COST_OUTPUT_PER_M: float = 2.50


class LintRunLogger:
    """Tracks one semantic lint run and persists logs to wiki/reports/."""

    def __init__(self, reports_dir: Path, max_turns: int = 400) -> None:
        reports_dir.mkdir(parents=True, exist_ok=True)
        self.run_id = datetime.now(tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.max_turns = max_turns
        self._reports_dir = reports_dir
        self._jsonl_path = reports_dir / f"lint_run_{self.run_id}.jsonl"
        self._summary_path = reports_dir / f"lint_summary_{self.run_id}.txt"
        self._step = 0
        self._start_time = datetime.now(tz=timezone.utc)
        self._total_input_tokens: int | None = None
        self._total_output_tokens: int | None = None
        self._cumulative_cost: float = 0.0

        self._append({
            "event": "run_start",
            "run_id": self.run_id,
            "max_turns": self.max_turns,
            "timestamp": self._start_time.isoformat(),
        })

    # ── Progressive step logging (called from RunHooks during execution) ─────

    def log_step(self, step_type: str, detail: str = "") -> None:
        """Write one JSONL entry for an agentic step (tool call, etc.)."""
        self._step += 1
        self._append({
            "event": "step",
            "run_id": self.run_id,
            "step": self._step,
            "type": step_type,
            "detail": detail[:200] if detail else "",
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        })

    # ── Terminal events ───────────────────────────────────────────────────────

    def finalize(self, result: Any, status: str = "completed") -> None:
        """Called after Runner.run() returns successfully."""
        self._extract_usage(result)
        end_time = datetime.now(tz=timezone.utc)
        duration = (end_time - self._start_time).total_seconds()

        self._append({
            "event": "run_end",
            "run_id": self.run_id,
            "status": status,
            "steps_used": self._step,
            "max_turns": self.max_turns,
            "total_input_tokens": self._total_input_tokens,
            "total_output_tokens": self._total_output_tokens,
            "usage_note": None if self._total_input_tokens is not None else "litellm_usage_unavailable",
            "total_cost_usd": round(self._cumulative_cost, 6),
            "duration_seconds": round(duration, 2),
            "timestamp": end_time.isoformat(),
        })
        self._write_summary(status=status, duration=duration, partial_output=None)

    def turn_limit_reached(self, partial_output: str = "") -> None:
        """Called when MaxTurnsExceeded is raised. Saves partial state and prints WARNING."""
        end_time = datetime.now(tz=timezone.utc)
        duration = (end_time - self._start_time).total_seconds()
        status = "partial_turn_limit"

        msg = (
            f"Lint run stopped at step {self._step} / {self.max_turns} turns. "
            "Results are PARTIAL — wiki may be too large or agent looped."
        )

        self._append({
            "event": "run_end",
            "run_id": self.run_id,
            "status": status,
            "steps_used": self._step,
            "max_turns": self.max_turns,
            "total_input_tokens": self._total_input_tokens,
            "total_output_tokens": self._total_output_tokens,
            "usage_note": None if self._total_input_tokens is not None else "litellm_usage_unavailable",
            "total_cost_usd": round(self._cumulative_cost, 6),
            "duration_seconds": round(duration, 2),
            "warning": msg,
            "timestamp": end_time.isoformat(),
        })

        cost_str = f"${self._cumulative_cost:.4f}" if self._total_input_tokens is not None else "N/A"
        print(f"\n\033[33m⚠  WARNING — TURN LIMIT REACHED\033[0m")
        print(f"   {msg}")
        print(f"   Steps         : {self._step} / {self.max_turns}")
        print(f"   Estimated cost: {cost_str} USD")
        print(f"   JSONL log     : {self._jsonl_path}\n")

        self._write_summary(status=status, duration=duration, partial_output=partial_output)

    def error(self, exc: Exception) -> None:
        """Called on unexpected exceptions — writes error entry to JSONL."""
        self._append({
            "event": "run_error",
            "run_id": self.run_id,
            "status": "error",
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        })

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _append(self, data: dict) -> None:
        with self._jsonl_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(data, ensure_ascii=False) + "\n")

    def _extract_usage(self, result: Any) -> None:
        """Try to extract cumulative token counts from RunResult.raw_responses."""
        try:
            raw_responses = getattr(result, "raw_responses", None)
            if not raw_responses:
                return
            total_in = 0
            total_out = 0
            found_any = False
            for resp in raw_responses:
                usage = getattr(resp, "usage", None)
                if usage is None:
                    continue
                found_any = True
                total_in += getattr(usage, "input_tokens", 0) or 0
                total_out += getattr(usage, "output_tokens", 0) or 0
            if found_any:
                self._total_input_tokens = total_in
                self._total_output_tokens = total_out
                self._cumulative_cost = (
                    total_in / 1_000_000 * COST_INPUT_PER_M
                    + total_out / 1_000_000 * COST_OUTPUT_PER_M
                )
        except Exception:
            pass  # usage extraction is always best-effort

    def _write_summary(
        self, status: str, duration: float, partial_output: str | None
    ) -> None:
        tok_in = (
            str(self._total_input_tokens)
            if self._total_input_tokens is not None
            else "N/A (litellm_usage_unavailable)"
        )
        tok_out = (
            str(self._total_output_tokens)
            if self._total_output_tokens is not None
            else "N/A (litellm_usage_unavailable)"
        )
        cost_str = (
            f"${self._cumulative_cost:.4f}"
            if self._total_input_tokens is not None
            else "N/A"
        )

        lines = [
            "=" * 62,
            f"LINT RUN SUMMARY — run_id: {self.run_id}",
            "=" * 62,
            f"Status          : {status.upper()}",
            f"Steps executed  : {self._step} / {self.max_turns}",
            f"Duration        : {duration:.1f} s",
            "",
            "TOKEN USAGE",
            f"  Input tokens  : {tok_in}",
            f"  Output tokens : {tok_out}",
            "",
            "ESTIMATED COST (Gemini 2.5 Flash standard pricing)",
            f"  Input  : ${COST_INPUT_PER_M}/M tokens",
            f"  Output : ${COST_OUTPUT_PER_M}/M tokens",
            f"  Total  : {cost_str} USD",
            "",
        ]

        if status == "partial_turn_limit":
            lines += [
                "WARNING — PARTIAL RESULT",
                f"  The lint run was stopped at step {self._step} / {self.max_turns}.",
                "  Results saved to this point may be incomplete.",
                "  Consider splitting the wiki into smaller batches.",
            ]
            if partial_output:
                lines += ["", "Partial output (first 500 chars):", partial_output[:500]]

        lines += [
            "",
            f"JSONL log : {self._jsonl_path}",
            f"Summary   : {self._summary_path}",
            "=" * 62,
        ]

        self._summary_path.write_text("\n".join(lines), encoding="utf-8")
