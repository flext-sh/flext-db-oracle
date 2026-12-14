"""Plugin, metrics, and operations service mixin for flext-db-oracle.

Provides plugin registration, observability metrics recording,
health status, and operation tracking.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from sqlalchemy.exc import OperationalError as SQLAlchemyOperationalError

from flext_db_oracle import FlextDbOracleServiceBase, e, m, p, r, t, u


class FlextDbOracleServicePlugin(FlextDbOracleServiceBase):
    """Mixin providing plugin, metrics, and operations for FlextDbOracleServices.

    Handles: register_plugin, unregister_plugin, get_plugin, list_plugins,
    record_metric, get_metrics, track_operation, get_operations.
    """

    # flext-1wjg1.16: pydantic model classes synthesize their own __init__
    # from fields unless the class defines one explicitly, so a mixin that
    # relies on inheriting FlextDbOracleServiceBase.__init__ ends up with a
    # generated kwargs-only signature (settings_type=/runtime_settings=/...)
    # instead -- a bad-override against FlextDbOracleServices.__init__. Every
    # mixin needs its own explicit wrapper to keep the positional contract.
    def __init__(self, settings: t.DbOracle.Settings) -> None:
        """Initialize shared Oracle service state for this mixin."""
        FlextDbOracleServiceBase.__init__(self, settings)

    def fetch_metrics(self) -> p.Result[p.DbOracle.HealthStatus]:
        """Get metrics status with observability integration.

        Returns:
            The resulting ``p.Result[p.DbOracle.HealthStatus]``.

        """
        status = "connected" if self.connected() else "disconnected"
        metrics_payload: Mapping[str, str] = {
            metric_name: str(metric_value)
            for metric_name, metric_value in self._metrics.items()
        }
        return r[p.DbOracle.HealthStatus].ok(
            m.DbOracle.HealthStatus.model_validate({
                "status": f"{status}_with_observability",
                "timestamp": self._get_current_timestamp(),
                "service": "oracle",
                "database": self.db_config.DbOracle.service_name,
                "metrics": metrics_payload,
            }),
        )

    def fetch_operations(self) -> p.Result[Sequence[p.DbOracle.OperationRecord]]:
        """Get tracked operations.

        Returns:
            The resulting ``p.Result[Sequence[p.DbOracle.OperationRecord]]``.

        """
        return r[Sequence[p.DbOracle.OperationRecord]].ok(list(self._operations))

    def fetch_plugin(self, name: str) -> p.Result[t.JsonPayload | t.FlatContainer]:
        """Get plugin data from local service registry.

        Returns:
            The resulting ``p.Result[t.JsonPayload | t.FlatContainer]``.

        """
        if not name:
            return r[t.JsonPayload | t.FlatContainer].fail("Plugin name is required")
        if name not in self._plugins:
            return e.fail_not_found(
                "Plugin",
                name,
                result_type=r[t.JsonPayload | t.FlatContainer],
            )
        return r[t.JsonPayload | t.FlatContainer].ok(self._plugins[name])

    def list_plugins(self) -> p.Result[p.ConfigMap]:
        """List plugin names from local service registry.

        Returns:
            The resulting ``p.Result[p.ConfigMap]``.

        """
        plugin_names = list(self._plugins.keys())
        return r[p.ConfigMap].ok(m.ConfigMap(root=dict.fromkeys(plugin_names, True)))

    def record_metric(
        self,
        name: str,
        value: float,
        tags: p.ConfigMap | t.JsonMapping | None = None,
    ) -> p.Result[bool]:
        """Record metric in the local service metrics registry.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if not name:
            return r[bool].fail("Metric name is required")
        metric_payload: t.JsonValue = value
        if tags is not None:
            normalized_tags: t.JsonDict = {
                tag_name: u.normalize_to_json_value(tag_value)
                for tag_name, tag_value in tags.items()
            }
            metric_payload = {"value": value, "tags": normalized_tags}
        self._metrics[name] = metric_payload
        return r[bool].ok(value=True)

    def register_plugin(
        self,
        name: str,
        plugin: t.JsonPayload | t.FlatContainer,
    ) -> p.Result[bool]:
        """Register plugin in local service registry.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if not name:
            return r[bool].fail("Plugin name is required")
        self._plugins[name] = plugin
        return r[bool].ok(value=True)

    def track_operation(
        self,
        operation_type: str = "",
        duration: float = 0.0,
        *,
        success: bool = True,
        metadata: p.ConfigMap | t.JsonMapping | None = None,
    ) -> p.Result[bool]:
        """Track database operation for monitoring.

        Returns:
            The resulting ``p.Result[bool]``.

        """

        def _track() -> bool:
            metadata_value = (
                metadata
                if isinstance(metadata, m.ConfigMap)
                else m.ConfigMap.model_validate(metadata or {})
            )
            operation = m.DbOracle.OperationRecord(
                operation_type=operation_type,
                duration=duration,
                success=success,
                metadata_info=str(metadata_value),
                timestamp=self._get_current_timestamp(),
            )
            self._operations.append(operation)
            return True

        return u.try_(
            _track,
            catch=(
                u.DbOracle.driver().OracleDatabaseError,
                u.DbOracle.driver().OracleInterfaceError,
                ConnectionError,
                SQLAlchemyOperationalError,
                OSError,
            ),
        ).map_error(lambda e: f"Failed to track operation: {e}")

    def unregister_plugin(self, name: str) -> p.Result[bool]:
        """Unregister plugin from local service registry.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if not name:
            return r[bool].fail("Plugin name is required")
        if name not in self._plugins:
            return e.fail_not_found("Plugin", name, result_type=r[bool])
        self._plugins.pop(name)
        return r[bool].ok(value=True)


__all__: list[str] = ["FlextDbOracleServicePlugin"]
