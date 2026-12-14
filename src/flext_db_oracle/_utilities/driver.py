"""Native Oracle driver boundary.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import ClassVar

import oracledb
from sqlalchemy.exc import (
    DatabaseError as SQLAlchemyDatabaseError,
    OperationalError as SQLAlchemyOperationalError,
    SQLAlchemyError,
)


class FlextDbOracleDriver:
    """Oracle database exception type tuples."""

    nodes = oracledb
    OracleDatabaseError = oracledb.DatabaseError
    OracleInterfaceError = oracledb.InterfaceError

    EXC_DB_CONNECT: ClassVar[tuple[type[Exception], ...]] = (
        ConnectionError,
        OracleDatabaseError,
        OracleInterfaceError,
    )
    """Oracle DB connection boundary catch (oracledb library errors)."""

    EXC_DB_BROAD: ClassVar[tuple[type[Exception], ...]] = (
        ConnectionError,
        OSError,
        SQLAlchemyDatabaseError,
        SQLAlchemyError,
        SQLAlchemyOperationalError,
        OracleDatabaseError,
        OracleInterfaceError,
    )
    """Broad Oracle DB boundary catch including SQLAlchemy errors."""


__all__: tuple[str, ...] = ("FlextDbOracleDriver",)
