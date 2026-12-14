"""Oracle Database client providing CLI and programmatic access.

This module provides the Oracle database client with CLI functionality
using FLEXT ecosystem patterns for database operations.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from typing import override

from sqlalchemy.exc import OperationalError as SQLAlchemyOperationalError

from flext_db_oracle import FlextDbOracleApi, FlextDbOracleSettings, c, m, p, r, s, t, u


class FlextDbOracleClient(s):
    """Oracle Database CLI client with complete FLEXT ecosystem integration.

    This client provides command-line interface operations for Oracle Database
    management using the flext-db-oracle foundation API with full flext-core
    integration.
    """

    debug: bool = m.Field(
        default=False,
        description="Enable debug output",
        validate_default=True,
    )
    current_connection: FlextDbOracleApi | None = m.Field(
        None,
        description="Active Oracle API connection instance",
        validate_default=True,
    )
    user_preferences: m.ConfigMap = m.Field(
        default_factory=lambda: m.ConfigMap(
            root={
                "default_output_format": "table",
                "show_execution_time": "True",
                "auto_confirm_operations": "False",
                "connection_timeout": c.DbOracle.DEFAULT_CONNECTION_TIMEOUT,
                "query_limit": c.DbOracle.DEFAULT_QUERY_LIMIT,
            },
        ),
        description="User preference settings for CLI output",
    )

    def __init__(self, *, debug: bool = False) -> None:
        """Initialize Oracle CLI client with proper composition."""
        self._oracle_config = FlextDbOracleSettings.fetch_global()
        super().__init__(self._oracle_config)
        self.debug = debug

    @property
    def oracle_config(self) -> FlextDbOracleSettings:
        """The Oracle configuration."""
        return self._oracle_config

    @classmethod
    def run_cli_command(cls, operation: str, **params: t.Scalar) -> p.Result[str]:
        """Run Oracle CLI command with proper error handling.

        Returns:
        r[str]: Command result or error.

        """
        try:
            return cls._run_cli_command(operation, params)
        except u.DbOracle.driver().EXC_DB_CONNECT as e:
            return r[str].fail_op("CLI command", e)

    @classmethod
    def _run_cli_command(
        cls,
        operation: str,
        params: Mapping[str, t.Scalar],
    ) -> p.Result[str]:
        """Run a normalized CLI operation.

        Returns:
            The resulting ``p.Result[str]``.

        """
        client = cls()
        if operation == "health":
            health_result = client.health_check()
            if health_result.success:
                return r[str].ok(f"Health check: {health_result.value}")
            return r[str].fail(health_result.error or "Health check failed")
        if params:
            client.logger.debug(
                "Unused CLI parameters for operation '%s'",
                operation,
                unused_params=str(params),
            )
        return r[str].fail(f"Unknown CLI operation: {operation}")

    def configure_preferences(
        self,
        **preferences: t.Primitives | datetime,
    ) -> p.Result[bool]:
        """Configure client preferences.

        Returns:
        r[bool]: Success or error.

        """
        try:
            self.user_preferences.root.update(preferences)
            self.logger.info(
                "Client preferences updated",
                preferences_info=str(preferences),
            )
            return r[bool].ok(value=True)
        except u.DbOracle.driver().EXC_DB_CONNECT as e:
            return r[bool].fail_op("Preference configuration", e)

    def connect_to_oracle(
        self,
        host: str | None = None,
        port: int | None = None,
        service_name: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> p.Result[FlextDbOracleApi]:
        """Connect to Oracle database with provided parameters or settings defaults.

        Returns:
        r[FlextDbOracleApi]: API instance or error.

        """
        try:
            settings_result = self._connection_settings(
                host=host,
                port=port,
                service_name=service_name,
                username=username,
                password=password,
            )
            if settings_result.failure:
                return r[FlextDbOracleApi].from_failure(settings_result)
            settings = settings_result.value
            api = FlextDbOracleApi(settings)
            return self._connect_api(api)
        except (
            u.DbOracle.driver().OracleDatabaseError,
            u.DbOracle.driver().OracleInterfaceError,
            ConnectionError,
            OSError,
            SQLAlchemyOperationalError,
        ) as e:
            return r[FlextDbOracleApi].fail(f"Connection error: {e}", exception=e)

    def _connection_settings(
        self,
        *,
        host: str | None,
        port: int | None,
        service_name: str | None,
        username: str | None,
        password: str | None,
    ) -> p.Result[FlextDbOracleSettings]:
        """Resolve and validate Oracle connection settings.

        Returns:
            The resulting ``p.Result[FlextDbOracleSettings]``.

        """
        actual_host = host or self.oracle_config.DbOracle.host
        actual_port = port or self.oracle_config.DbOracle.port
        actual_service_name = service_name or self.oracle_config.DbOracle.service_name
        actual_username = username or self.oracle_config.DbOracle.username
        actual_password_raw = password or self.oracle_config.DbOracle.password
        validations: list[tuple[bool, str]] = [
            (not actual_host, "Oracle host is required"),
            (not actual_username, "Oracle username is required"),
            (not actual_password_raw, "Oracle password is required"),
        ]
        for failed, msg in validations:
            if failed:
                return r[FlextDbOracleSettings].fail(msg)
        self.logger.info(
            "Connecting to Oracle at %s:%s/%s",
            actual_host,
            actual_port,
            actual_service_name,
        )
        # NOTE (multi-agent): ADR-005 — password is a plain str in the DbOracle
        # namespace and is guaranteed non-empty by the validations above.
        db_oracle_payload: t.JsonDict = {
            "host": actual_host,
            "port": actual_port,
            c.ContextKey.SERVICE_NAME: actual_service_name,
            "username": actual_username,
            "password": actual_password_raw,
        }
        payload: t.JsonDict = {"DbOracle": db_oracle_payload}
        settings = FlextDbOracleSettings.model_validate(payload)
        return r[FlextDbOracleSettings].ok(settings)

    def _connect_api(self, api: FlextDbOracleApi) -> p.Result[FlextDbOracleApi]:
        """Connect and store a validated Oracle API instance.

        Returns:
            The resulting ``p.Result[FlextDbOracleApi]``.

        """
        connect_result = api.connect()
        if connect_result.success:
            self.current_connection = api
            self.logger.info("Oracle connection established successfully")
            return r[FlextDbOracleApi].ok(api)
        return r[FlextDbOracleApi].fail_op("Oracle connection", connect_result.error)

    def disconnect(self) -> p.Result[bool]:
        """Disconnect from Oracle database.

        Returns:
        r[bool]: Success or error.

        """
        if self.current_connection:
            result: p.Result[bool] = self.current_connection.disconnect()
            self.current_connection = None
            return result
        return r[bool].ok(value=True)

    @override
    def execute(self) -> p.Result[p.Base]:
        """Execute the main domain operation for Oracle client.

        Returns:
        r[p.Base]: Success with settings or failure with error

        """
        return r[p.Base].ok(self._oracle_config)

    def execute_query(
        self,
        sql: str,
        params: t.DbOracle.QueryParameters | None = None,
    ) -> p.Result[str]:
        """Execute SQL query with formatted output.

        Returns:
        r[str]: Formatted query results or error.

        """
        query_params = m.ConfigMap.model_validate(params or {})
        operation_result = self._execute_with_chain(
            c.HandlerMode.QUERY,
            sql=sql,
            params=query_params,
        )
        format_type = str(
            self.user_preferences.root.get("default_output_format", "table"),
        )
        return self._format_and_display_result(operation_result, format_type)

    def health_check(self) -> p.Result[p.ConfigMap]:
        """Perform Oracle health check.

        Returns:
        r[p.ConfigMap]: Health check result or error.

        """
        return self._execute_health_check()

    def list_schemas(self) -> p.Result[str]:
        """List Oracle schemas with formatted output.

        Returns:
        r[str]: Formatted schemas list or error.

        """
        operation_result: p.Result[p.ConfigMap] = self._execute_with_chain(
            "list_schemas",
        )
        format_type = str(
            self.user_preferences.root.get("default_output_format", "table"),
        )
        return self._format_and_display_result(operation_result, format_type)

    def list_tables(self, schema: str | None = None) -> p.Result[str]:
        """List Oracle tables with formatted output.

        Returns:
        r[str]: Formatted tables list or error.

        """
        operation_result: p.Result[p.ConfigMap] = self._execute_with_chain(
            "list_tables",
            schema=schema or "",
        )
        format_type = str(
            self.user_preferences.root.get("default_output_format", "table"),
        )
        return self._format_and_display_result(operation_result, format_type)

    @staticmethod
    def _adapt_schemas(raw_value: t.JsonValue) -> Sequence[p.ConfigMap]:
        schemas = u.json_list_adapter().validate_python(raw_value)
        return [m.ConfigMap(root={"schema": str(schema)}) for schema in schemas]

    @staticmethod
    def _adapt_tables(raw_value: t.JsonValue) -> Sequence[p.ConfigMap]:
        tables = u.json_list_adapter().validate_python(raw_value)
        return [m.ConfigMap(root={"table": str(table)}) for table in tables]

    @staticmethod
    def _adapt_health(raw_value: t.JsonValue) -> Sequence[p.ConfigMap]:
        # Why: no-hidden-errors — validate_config_map now raises on malformed
        # input instead of returning None; no sentinel branch needed here.
        health = u.DbOracle.validate_config_map(raw_value)
        return [
            m.ConfigMap.model_validate({"root": {"key": key, "value": value}})
            for key, value in health.items()
        ]

    def _adapt_data_for_table(
        self,
        data: p.ConfigMap,
    ) -> p.Result[Sequence[p.ConfigMap]]:
        """Adapt data for table display.

        Returns:
        r[Sequence[p.ConfigMap]]: Adapted data or error.

        """
        try:
            result_data = self._adapt_data_root(data.root)
        except u.DbOracle.driver().EXC_DB_CONNECT as e:
            result = r[Sequence[p.ConfigMap]].fail_op("Data adaptation", e)
        else:
            result = r[Sequence[p.ConfigMap]].ok(result_data)
        return result

    def _adapt_data_root(
        self,
        data_root: Mapping[str, t.JsonPayload],
    ) -> Sequence[p.ConfigMap]:
        """Adapt one ConfigMap root into table rows.

        Returns:
            The resulting ``Sequence[p.ConfigMap]``.

        """
        strategies: Sequence[
            tuple[str, Callable[[t.JsonValue], Sequence[p.ConfigMap]]]
        ] = [
            ("schemas", self._adapt_schemas),
            ("tables", self._adapt_tables),
            ("health", self._adapt_health),
        ]
        for key, strategy in strategies:
            if key in data_root:
                return strategy(str(data_root[key]))
        return [
            m.ConfigMap.model_validate({"root": {"key": key, "value": value}})
            for key, value in data_root.items()
        ]

    @staticmethod
    def _build_table_string(adapted_data: Sequence[p.ConfigMap]) -> str:
        """Build table string from adapted data.

        Returns:
            The resulting ``str``.

        """
        headers: Sequence[str] = list(adapted_data[0].keys())
        rows: Sequence[Sequence[str]] = [
            [str(row[h]) for h in headers] for row in adapted_data
        ]
        result_str = f"{'|'.join(headers)}\n{'|'.join(['---'] * len(headers))}\n"
        result_str += "\n".join(["|".join(row) for row in rows])
        return result_str

    def _execute_health_check(self) -> p.Result[p.ConfigMap]:
        """Execute Oracle health check.

        Returns:
        r[p.ConfigMap]: Health check result or error.

        """
        try:
            validation_result: p.Result[bool] = self._validate_connection()
            if validation_result.failure:
                return r[p.ConfigMap].from_failure(validation_result)
            if not self.current_connection:
                return r[p.ConfigMap].fail("No connection available")
            health_data = m.ConfigMap(
                root={
                    "connection_status": "active"
                    if self.current_connection.connected()
                    else "inactive",
                    "host": self.current_connection.oracle_config.DbOracle.host,
                    "port": self.current_connection.oracle_config.DbOracle.port,
                    c.ContextKey.SERVICE_NAME: (
                        self.current_connection.oracle_config.DbOracle.service_name
                    ),
                    "timestamp": "now",
                },
            )
            return r[p.ConfigMap].ok(health_data)
        except u.DbOracle.driver().EXC_DB_CONNECT as e:
            return r[p.ConfigMap].fail_op("Health check", e)

    def _execute_operation(
        self,
        operation: str,
        **params: t.Scalar | p.ConfigMap,
    ) -> p.Result[p.ConfigMap]:
        """Execute Oracle operation with error handling.

        Returns:
        r[p.ConfigMap]: Operation result or error.

        """
        if not self.current_connection:
            return r[p.ConfigMap].fail("No active connection")
        try:
            return self._dispatch_operation(operation, params)
        except u.DbOracle.driver().EXC_DB_CONNECT as e:
            return r[p.ConfigMap].fail_op("Operation", e)

    def _dispatch_operation(
        self,
        operation: str,
        params: Mapping[str, t.Scalar | p.ConfigMap],
    ) -> p.Result[p.ConfigMap]:
        """Dispatch one validated Oracle client operation.

        Returns:
            The resulting ``p.Result[p.ConfigMap]``.

        """
        match operation:
            case "list_schemas":
                return self._handle_list_schemas_operation()
            case "list_tables":
                return self._handle_list_tables_operation(**params)
            case c.HandlerMode.QUERY:
                return self._handle_query_operation(**params)
            case "health_check":
                return self._handle_health_check_operation()
            case _:
                return r[p.ConfigMap].fail(f"Unknown operation: {operation}")

    def _execute_with_chain(
        self,
        operation: str,
        **params: t.Scalar | p.ConfigMap,
    ) -> p.Result[p.ConfigMap]:
        """Execute operation with validation chain.

        Returns:
        r[p.ConfigMap]: Operation result or error.

        """
        validation_result: p.Result[bool] = self._validate_connection()
        if validation_result.failure:
            return r[p.ConfigMap].from_failure(validation_result)
        return self._execute_operation(operation, **params)

    def _format_and_display_result(
        self,
        operation_result: p.Result[p.ConfigMap],
        format_type: str = "table",
    ) -> p.Result[str]:
        """Format and display operation result.

        Returns:
        r[str]: Formatted result or error.

        """
        return self._get_formatter_strategy(format_type).flat_map(
            operation_result.flat_map,
        )

    @staticmethod
    def _format_as_json(data: p.ConfigMap) -> p.Result[str]:
        """Format data as JSON output.

        Returns:
        r[str]: JSON formatted data or error.

        """
        return u.try_(
            lambda: data.model_dump_json(indent=2),
            catch=(
                u.DbOracle.driver().OracleDatabaseError,
                u.DbOracle.driver().OracleInterfaceError,
                ConnectionError,
            ),
        ).map_error(lambda e: f"JSON formatting failed: {e}")

    def _format_as_table(self, data: p.ConfigMap) -> p.Result[str]:
        """Format data as table output.

        Returns:
        r[str]: Table formatted data or error.

        """
        return u.guard_result(
            lambda: self._adapt_data_for_table(data).map(
                lambda adapted_data: (
                    self._build_table_string(adapted_data)
                    if adapted_data
                    else str(adapted_data)
                ),
            ),
            catch=(
                u.DbOracle.driver().OracleDatabaseError,
                u.DbOracle.driver().OracleInterfaceError,
                ConnectionError,
            ),
            op_name="Table formatting",
        )

    def _get_formatter_strategy(
        self,
        format_type: str,
    ) -> p.Result[Callable[[p.ConfigMap], p.Result[str]]]:
        """Get formatter strategy for output format.

        Returns:
        r: Formatter strategy or error.

        """
        try:
            formatter_strategies: Sequence[
                tuple[str, Callable[[p.ConfigMap], p.Result[str]]]
            ] = [
                ("table", self._format_as_table),
                ("json", self._format_as_json),
                ("plain", lambda data: r[str].ok(str(data))),
            ]
            for supported_format, formatter in formatter_strategies:
                if format_type == supported_format:
                    return r[Callable[[p.ConfigMap], p.Result[str]]].ok(formatter)
            return r[Callable[[p.ConfigMap], p.Result[str]]].fail(
                f"Unsupported format: {format_type}",
            )
        except u.DbOracle.driver().EXC_DB_CONNECT as e:
            return r[Callable[[p.ConfigMap], p.Result[str]]].fail(
                f"Formatter strategy error: {e}",
                exception=e,
            )

    def _handle_health_check_operation(self) -> p.Result[p.ConfigMap]:
        """Handle health check operation.

        Returns:
            The resulting ``p.Result[p.ConfigMap]``.

        """
        if self.current_connection is None:
            return r[p.ConfigMap].fail("No active database connection")
        return self.current_connection.fetch_health_status().map(
            lambda status: m.ConfigMap.model_validate({"root": status.model_dump()}),
        )

    def _handle_list_schemas_operation(self) -> p.Result[p.ConfigMap]:
        """Handle list schemas operation.

        Returns:
            The resulting ``p.Result[p.ConfigMap]``.

        """
        if self.current_connection is None:
            return r[p.ConfigMap].fail("No active database connection")
        return self.current_connection.fetch_schemas().map(
            lambda schemas: m.ConfigMap.model_validate({
                "root": {"schemas": list(schemas)},
            }),
        )

    def _handle_list_tables_operation(
        self,
        **params: t.Scalar | p.ConfigMap,
    ) -> p.Result[p.ConfigMap]:
        """Handle list tables operation.

        Returns:
            The resulting ``p.Result[p.ConfigMap]``.

        """
        if self.current_connection is None:
            return r[p.ConfigMap].fail("No active database connection")
        schema = str(params.get("schema", ""))
        return self.current_connection.fetch_tables(schema or None).map(
            lambda tables: m.ConfigMap.model_validate({
                "root": {"tables": list(tables)},
            }),
        )

    def _handle_query_operation(
        self,
        **params: t.Scalar | p.ConfigMap,
    ) -> p.Result[p.ConfigMap]:
        """Handle query operation.

        Returns:
            The resulting ``p.Result[p.ConfigMap]``.

        """
        if self.current_connection is None:
            return r[p.ConfigMap].fail("No active database connection")
        sql = str(params.get("sql", ""))
        if not sql:
            return r[p.ConfigMap].fail("SQL query required")
        raw_params = params.get("params", m.ConfigMap(root={}))
        if isinstance(raw_params, p.ConfigMap):
            params_map = raw_params
        else:
            normalized = u.validate_value(u.json_mapping_adapter(), raw_params)
            if normalized.failure:
                return r[p.ConfigMap].from_failure(normalized)
            params_map = m.ConfigMap.model_validate({"root": normalized.value})
        query_params: t.JsonMapping = u.json_mapping_adapter().validate_python(
            params_map.root,
        )
        return self.current_connection.query(sql, query_params).map(
            lambda rows: m.ConfigMap.model_validate({"root": {"row_count": len(rows)}}),
        )

    def _validate_connection(self) -> p.Result[bool]:
        """Validate current Oracle connection.

        Returns:
        r[bool]: Success or error.

        """
        if not self.current_connection:
            return r[bool].fail("No active Oracle connection")
        if not self.current_connection.connected():
            return r[bool].fail("Oracle connection not active")
        return r[bool].ok(value=True)


__all__: Sequence[str] = ("FlextDbOracleClient",)
