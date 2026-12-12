"""Oracle CLI Examples - Demonstrating production CLI usage.

Examples showing how to use the flext-oracle CLI commands.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from examples import c, m, t, u

MAX_OUTPUT_LINES: Final[int] = 3


def _get_cli_examples() -> Sequence[t.JsonMapping]:
    """Get CLI command examples - DRY pattern for example data.

    Returns:
        Sequence[t.JsonMapping]: List of CLI command examples with metadata.

    """
    return [
        {
            "name": "Show CLI Help",
            c.HandlerType.COMMAND: ["flext-oracle", "--help"],
            "description": "Display all available CLI commands",
        },
        {
            "name": "Connect using Environment Variables",
            c.HandlerType.COMMAND: ["flext-oracle", "connect-env", "--debug"],
            "description": "Connect to Oracle using environment variables",
            "env_required": True,
        },
        {
            "name": "List Database Schemas",
            c.HandlerType.COMMAND: ["flext-oracle", "schemas"],
            "description": "List all available schemas",
            "env_required": True,
        },
        {
            "name": "List Database Tables",
            c.HandlerType.COMMAND: ["flext-oracle", "tables"],
            "description": "List all tables",
            "env_required": True,
        },
        {
            "name": "Execute Simple Query",
            c.HandlerType.COMMAND: [
                "flext-oracle",
                c.HandlerType.QUERY,
                "--sql",
                "SELECT SYSDATE FROM DUAL",
            ],
            "description": "Execute a simple query",
            "env_required": True,
        },
        {
            "name": "Check Database Health",
            c.HandlerType.COMMAND: ["flext-oracle", "health"],
            "description": "Check database connection health",
            "env_required": True,
        },
        {
            "name": "Show Plugin Management",
            c.HandlerType.COMMAND: ["flext-oracle", "plugins"],
            "description": "List and manage Oracle plugins",
            "env_required": True,
        },
        {
            "name": "Optimize Query",
            c.HandlerType.COMMAND: [
                "flext-oracle",
                "optimize",
                "--sql",
                "SELECT * FROM USER_TABLES WHERE ROWNUM <= 10",
            ],
            "description": "Analyze and optimize SQL query",
            "env_required": True,
        },
    ]


def _run_example_command(example: t.JsonMapping) -> None:
    """Run a single CLI example command - DRY pattern."""
    if example.get("env_required") and (not _check_oracle_env()):
        return
    command = example[c.HandlerType.COMMAND]
    if isinstance(command, list):
        command_list = [str(item) for item in command]
    else:
        command_list = [str(command)]
    exit_code, stdout, stderr = run_cli_command(command_list)
    if exit_code == 0:
        if stdout.strip():
            lines = stdout.strip().split("\n")
            preview = lines[:MAX_OUTPUT_LINES]
            if len(lines) > MAX_OUTPUT_LINES:
                preview.append("   ...")
            for _line in preview:
                pass
    elif stderr.strip():
        error_lines = stderr.strip().split("\n")[:2]
        for _line in error_lines:
            pass


def _check_oracle_env() -> bool:
    """Check if Oracle environment variables are set - DRY pattern.

    Returns:
        bool: True if all required environment variables are set.

    """
    required_vars = [
        "FLEXT_TARGET_ORACLE_HOST",
        "FLEXT_TARGET_ORACLE_USERNAME",
        "FLEXT_TARGET_ORACLE_PASSWORD",
    ]
    return all(os.getenv(var) for var in required_vars)


def run_cli_command(cmd: Sequence[str]) -> tuple[int, str, str]:
    """Run CLI command and return exit code, stdout, stderr (no shell).

    Returns:
        tuple[int, str, str]: Exit code, stdout, and stderr from command execution.

    """

    def _run() -> tuple[int, str, str]:
<<<<<<< HEAD
        result = u.Cli.run(cmd, m.Cli.RunRequest(timeout=30, check=False))
=======
        result = u.Cli.run(cmd)
>>>>>>> origin/0.12.0-dev
        if result.success:
            process = result.value
            return (process.outcome.raw_return_code, process.stdout, process.stderr)
        failed = m.Cli.CommandOutput(
            stdout="",
            stderr=result.error or "Command failed",
            outcome=m.Cli.ProcessOutcome(
                raw_return_code=1,
                timed_out=False,
                forwarded_signal=None,
            ),
        )
        return (failed.outcome.raw_return_code, failed.stdout, failed.stderr)

    return _run()


def demo_cli_commands() -> None:
    """Execute CLI command demonstrations using DRY patterns."""
    examples = _get_cli_examples()
    if not _check_oracle_env():
        return
    for example in examples:
        if not example.get("interactive", False):
            _run_example_command(example)


def show_environment_setup() -> None:
    """Show how to set up environment for CLI usage."""
    setup_script = (
        "\n# Oracle Database Configuration\n"
        'export FLEXT_TARGET_ORACLE_HOST="localhost"\n'
        'export FLEXT_TARGET_ORACLE_PORT="1521"\n'
        'export FLEXT_TARGET_ORACLE_SERVICE_NAME="XEPDB1"\n'
        'export FLEXT_TARGET_ORACLE_USERNAME="flext_user"\n'
        'export FLEXT_TARGET_ORACLE_PASSWORD="<set-from-your-secret-store>"\n'
        "\n# Optional: Connection Pool Settings\n"
        "export FLEXT_TARGET_ORACLE_POOL_MIN=c.ParserBooleanToken.ONE\n"
        'export FLEXT_TARGET_ORACLE_POOL_MAX="10"\n'
        'export FLEXT_TARGET_ORACLE_TIMEOUT="30"\n'
        "\n# Optional: Debug Mode\n"
        "export FLEXT_CLI_DEV_MODE=c.ParserBooleanToken.TRUE\n"
        'export FLEXT_CLI_LOG_LEVEL="debug"\n'
    )
    env_file = Path(".env")
    if not env_file.exists():
        env_file.write_text(setup_script.strip(), encoding="utf-8")


def show_docker_example() -> None:
    """Show Docker example for testing."""


def main() -> None:
    """Execute main CLI demonstration."""
    if len(sys.argv) > 1:
        if sys.argv[1] == "setup":
            show_environment_setup()
        elif sys.argv[1] == "docker":
            show_docker_example()
        elif sys.argv[1] == "demo":
            demo_cli_commands()
    else:
        env_vars = ["FLEXT_TARGET_ORACLE_HOST", "FLEXT_TARGET_ORACLE_USERNAME"]
        configured = sum(1 for var in env_vars if os.getenv(var))
        _ = configured == 0 or configured == len(env_vars)


if __name__ == "__main__":
    main()
