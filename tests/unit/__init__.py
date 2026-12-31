# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.test_driver_session import TestsFlextDbOracleDriverSession
    from tests.unit.test_statement_builders import TestsFlextDbOracleStatementBuilders
    from tests.unit.test_typed_rows import TestsFlextDbOracleTypedRows


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextDbOracleDriverSession": ".test_driver_session",
    "TestsFlextDbOracleStatementBuilders": ".test_statement_builders",
    "TestsFlextDbOracleTypedRows": ".test_typed_rows",
}
__all__ = (
    "TestsFlextDbOracleDriverSession",
    "TestsFlextDbOracleStatementBuilders",
    "TestsFlextDbOracleTypedRows",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
