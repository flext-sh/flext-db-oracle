# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Db Oracle. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_db_oracle._utilities.base import FlextDbOracleUtilitiesBase
    from flext_db_oracle._utilities.db_oracle import FlextDbOracleUtilitiesDbOracle
    from flext_db_oracle._utilities.driver import FlextDbOracleDriver


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextDbOracleDriver": ".driver",
    "FlextDbOracleUtilitiesBase": ".base",
    "FlextDbOracleUtilitiesDbOracle": ".db_oracle",
}
__all__ = (
    "FlextDbOracleDriver",
    "FlextDbOracleUtilitiesBase",
    "FlextDbOracleUtilitiesDbOracle",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
