"""Settings for flext-db-oracle — namespaced under ``settings.DbOracle``.

Layer-0: imports only stdlib + pydantic + ``FlextSettings``. The universal
runtime fields (``debug``/``trace``/``log_level``/``timezone``/``async_logging``)
come from ``FlextSettings`` by MRO and are NOT redeclared here. Every project
field lives inside the ``DbOracle`` namespace group with simple scalar types so
each is settable via ``.env`` / env vars / params
(``ORACLE_DBORACLE__HOST`` …).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated, Literal, Self

from flext_cli import FlextCliSettings, m
from pydantic_settings import SettingsConfigDict


class FlextDbOracleSettings(FlextCliSettings):
    """Oracle settings; all project fields under ``settings.DbOracle.*``."""

    model_config = SettingsConfigDict(
        env_prefix="ORACLE_",
        env_nested_delimiter="__",
        extra="forbid",
    )

    class DbOracleSettings(m.ArbitraryTypesModel):
        """Namespaced Oracle connection + pool settings (scalars only)."""

        host: Annotated[
            str,
            m.Field(description="Oracle database host address"),
        ] = "localhost"
        port: Annotated[
            int,
            m.Field(description="Oracle database listener port"),
        ] = 1521
        service_name: Annotated[
            str,
            m.Field(description="Oracle service name for connection"),
        ] = "XEPDB1"
        dsn: Annotated[
            str | None,
            m.Field(
                description=(
                    "TNS connect descriptor or tnsnames alias; when set it is "
                    "the driver dsn and host/port/service_name are not used"
                ),
            ),
        ] = None
        username: Annotated[
            str,
            m.Field(description="Oracle database username"),
        ] = "system"
        password: Annotated[
            str,
            m.Field(description="Oracle database password"),
        ] = ""
        mode: Annotated[
            Literal["SYSDBA", "SYSOPER"] | None,
            m.Field(
                description=(
                    "Connection privilege mode (SYSDBA/SYSOPER); None = normal"
                ),
            ),
        ] = None
        timeout: Annotated[
            int,
            m.Field(description="Connection timeout (s)"),
        ] = 30
        pool_min: Annotated[
            int,
            m.Field(description="Minimum connection pool size"),
        ] = 2
        pool_max: Annotated[
            int,
            m.Field(description="Maximum connection pool size"),
        ] = 20
        sid: Annotated[
            str | None,
            m.Field(description="Oracle SID for legacy connections"),
        ] = None
        name: Annotated[
            str,
            m.Field(description="Oracle database name identifier"),
        ] = "XE"
        ssl_cert_file: Annotated[
            str | None,
            m.Field(description="Path to SSL certificate file"),
        ] = None
        ssl_server_cert_dn: Annotated[
            str | None,
            m.Field(
                description="Distinguished name of server SSL certificate",
            ),
        ] = None
        enable_dispatcher: Annotated[
            bool,
            m.Field(
                description="Enable dispatcher integration for CQRS patterns",
            ),
        ] = False

        @m.model_validator(mode="after")
        def validate_pool_bounds(self) -> Self:
            """Reject a pool whose maximum is below its minimum.

            Returns:
                The validated settings namespace.

            Raises:
                ValueError: ``pool_max`` is lower than ``pool_min``.

            """
            if self.pool_max < self.pool_min:
                msg = (
                    f"pool_max ({self.pool_max}) must be >= pool_min ({self.pool_min})"
                )
                raise ValueError(msg)
            return self

    DbOracle: DbOracleSettings = m.Field(
        default_factory=DbOracleSettings,
        description="Namespaced Oracle settings.",
    )


DbOracleSettings = FlextDbOracleSettings.DbOracleSettings
"""Public model for namespaced Oracle connection and pool settings."""

settings: FlextDbOracleSettings
"""The process-wide validated settings singleton; resolved on first read."""


def __getattr__(name: str) -> FlextDbOracleSettings:
    """Resolve the settings singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "settings":
        return FlextDbOracleSettings.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["DbOracleSettings", "FlextDbOracleSettings", "settings"]
