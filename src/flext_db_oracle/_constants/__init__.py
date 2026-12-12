# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Db Oracle. Constants package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_db_oracle._constants.base import FlextDbOracleConstantsBase
    from flext_db_oracle._constants.exceptions import FlextDbOracleConstantsExceptions
    from flext_db_oracle._constants.values import FlextDbOracleConstantsValues


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextDbOracleConstantsBase": ".base",
    "FlextDbOracleConstantsExceptions": ".exceptions",
    "FlextDbOracleConstantsValues": ".values",
}
__all__ = (
    "FlextDbOracleConstantsBase",
    "FlextDbOracleConstantsExceptions",
    "FlextDbOracleConstantsValues",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
