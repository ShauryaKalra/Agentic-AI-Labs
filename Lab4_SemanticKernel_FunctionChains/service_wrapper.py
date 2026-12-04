"""Service wrapper around a Semantic Kernel instance.

The wrapper owns the Kernel, registers the plugins, validates requests, runs single
functions or whole chains, passes each step's output to the next step as input,
times every step, turns errors into results instead of crashes, and saves
intermediate and final outputs.
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from semantic_kernel import Kernel
from semantic_kernel.functions import KernelArguments

from plugins import AnalysisPlugin, DataPrepPlugin, ReportPlugin
from plugins.common import DataError

DEFAULT_OUTPUT_DIR = Path(__file__).parent / "outputs"


@dataclass
class ChainStep:
    """One step of a chain: which function to call and its extra (non data) arguments."""

    plugin: str
    function: str
    args: dict[str, Any] = field(default_factory=dict)


@dataclass
class StepResult:
    plugin: str
    function: str
    ok: bool
    output: str = ""
    error: str = ""
    seconds: float = 0.0

    @property
    def label(self) -> str:
        return f"{self.plugin}.{self.function}"


@dataclass
class ChainResult:
    name: str
    ok: bool
    steps: list[StepResult]
    final_output: str = ""
    failed_step: str = ""
    error: str = ""

    @property
    def seconds(self) -> float:
        return sum(s.seconds for s in self.steps)


def _root_message(exc: BaseException) -> str:
    """Semantic Kernel wraps errors. Dig out the message that explains what went wrong.

    Our own DataError messages are written for humans, so prefer the first one found.
    Otherwise fall back to the original (deepest) exception.
    """
    seen: BaseException = exc
    while True:
        if isinstance(seen, DataError):
            return str(seen)
        if seen.__cause__ is None:
            return str(seen) or type(seen).__name__
        seen = seen.__cause__


class SemanticKernelService:
    """Create the kernel, register plugins, and run functions and chains safely."""

    def __init__(self, output_dir: Path | str | None = DEFAULT_OUTPUT_DIR, quiet: bool = True):
        if quiet:
            # Semantic Kernel logs every failed function itself. The wrapper already reports
            # failures in its results, so silence the duplicate stack of messages.
            logging.getLogger("semantic_kernel").setLevel(logging.CRITICAL)
        self.kernel = Kernel()
        self.kernel.add_plugin(DataPrepPlugin(), plugin_name="DataPrep")
        self.kernel.add_plugin(AnalysisPlugin(), plugin_name="Analysis")
        self.kernel.add_plugin(ReportPlugin(), plugin_name="Report")
        self.output_dir = Path(output_dir) if output_dir else None

    # ------------------------------------------------------------ discovery
    def list_functions(self) -> list[dict[str, str]]:
        rows = []
        for plugin_name, plugin in self.kernel.plugins.items():
            for fn_name, fn in plugin.functions.items():
                rows.append({"plugin": plugin_name, "function": fn_name, "description": fn.description or ""})
        return rows

    def _check_exists(self, plugin: str, function: str) -> None:
        if plugin not in self.kernel.plugins:
            raise DataError(f"Unknown plugin '{plugin}'. Available: {list(self.kernel.plugins)}")
        if function not in self.kernel.plugins[plugin].functions:
            raise DataError(f"Plugin '{plugin}' has no function '{function}'. Available: {list(self.kernel.plugins[plugin].functions)}")

    # ------------------------------------------------------------ single function
    async def run_function(self, plugin: str, function: str, **arguments: Any) -> StepResult:
        """Run one registered function. Never raises: failures come back as ok=False."""
        started = time.perf_counter()
        try:
            self._check_exists(plugin, function)
            args = KernelArguments(**{k: str(v) for k, v in arguments.items()})
            result = await self.kernel.invoke(plugin_name=plugin, function_name=function, arguments=args)
            output = "" if result is None else str(result.value if hasattr(result, "value") else result)
            return StepResult(plugin, function, True, output=output, seconds=time.perf_counter() - started)
        except Exception as exc:  # noqa: BLE001 - the wrapper's job is to contain every failure
            return StepResult(plugin, function, False, error=_root_message(exc), seconds=time.perf_counter() - started)

    # ------------------------------------------------------------ chains
    async def run_chain(self, name: str, steps: list[ChainStep], save: bool = True) -> ChainResult:
        """Run steps in order. Each step's output becomes the next step's `data` input."""
        if not steps:
            return ChainResult(name, False, [], error="A chain needs at least one step.")
        try:  # fail fast, before any work is done
            for step in steps:
                self._check_exists(step.plugin, step.function)
        except DataError as exc:
            return ChainResult(name, False, [], error=str(exc))

        results: list[StepResult] = []
        previous = ""
        for index, step in enumerate(steps):
            arguments = dict(step.args)
            if index > 0:
                arguments["data"] = previous
            result = await self.run_function(step.plugin, step.function, **arguments)
            results.append(result)
            if save:
                self._save_step(name, index + 1, result)
            if not result.ok:
                return ChainResult(name, False, results, failed_step=result.label, error=result.error)
            previous = result.output
        return ChainResult(name, True, results, final_output=previous)

    # ------------------------------------------------------------ saving
    def _save_step(self, chain: str, number: int, result: StepResult) -> None:
        if not self.output_dir:
            return
        folder = self.output_dir / chain
        folder.mkdir(parents=True, exist_ok=True)
        name = f"step_{number:02d}_{result.function}"
        if not result.ok:
            (folder / f"{name}_ERROR.txt").write_text(result.error + "\n")
            return
        text = result.output
        try:
            text = json.dumps(json.loads(text), indent=1)
            (folder / f"{name}.json").write_text(text + "\n")
        except json.JSONDecodeError:
            (folder / f"{name}.txt").write_text(text + "\n")

    def save_report(self, chain: str, result: ChainResult) -> Path | None:
        if not self.output_dir or not result.ok:
            return None
        folder = self.output_dir / chain
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "final_report.txt"
        path.write_text(result.final_output + "\n")
        (folder / "run_log.json").write_text(json.dumps([{k: v for k, v in asdict(s).items() if k != "output"} for s in result.steps], indent=1) + "\n")
        return path

    # ------------------------------------------------------------ sync helpers
    def run_function_sync(self, plugin: str, function: str, **arguments: Any) -> StepResult:
        return asyncio.run(self.run_function(plugin, function, **arguments))

    def run_chain_sync(self, name: str, steps: list[ChainStep], save: bool = True) -> ChainResult:
        return asyncio.run(self.run_chain(name, steps, save))
