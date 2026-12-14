"""Behavioral tests for FlextDbOracleExceptions public contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

from flext_db_oracle import FlextDbOracleExceptions
from tests import e, tm


class TestsFlextDbOracleExceptions:
    """Public-contract behavior of the Oracle exception family."""

    @staticmethod
    def test_error_carries_message_in_str() -> None:
        """Error exposes its message through str()."""
        error = FlextDbOracleExceptions.Error("boom failure")

        tm.that(str(error), has="boom failure")

    @staticmethod
    def test_error_is_raisable_and_catchable_as_base_error() -> None:
        """Error propagates through pytest.raises as an e.BaseError.

        Raises:
            Error: If explode now.

        """
        message = "explode now"
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            e.BaseError, match="explode"
        ):
            raise FlextDbOracleExceptions.Error(message)

    @staticmethod
    def test_error_metadata_defaults_to_none() -> None:
        """Error metadata fields default to None when omitted."""
        error = FlextDbOracleExceptions.Error("no metadata")

        tm.that(error.oracle_error_code, none=True)
        tm.that(error.sql_state, none=True)

    @staticmethod
    def test_error_preserves_supplied_metadata() -> None:
        """Error retains oracle_error_code and sql_state as given."""
        error = FlextDbOracleExceptions.Error(
            "with metadata",
            oracle_error_code="ORA-12345",
            sql_state="08001",
        )

        tm.that(error.oracle_error_code, eq="ORA-12345")
        tm.that(error.sql_state, eq="08001")

    @staticmethod
    def test_connection_error_preserves_metadata() -> None:
        """OracleConnectionError retains TNS and connection-string metadata."""
        error = FlextDbOracleExceptions.OracleConnectionError(
            "Connection failed",
            tns_error="TNS-12541",
            connection_string="host:1521/svc",
        )

        tm.that(str(error), has="Connection failed")
        tm.that(error.tns_error, eq="TNS-12541")
        tm.that(error.connection_string, eq="host:1521/svc")

    @staticmethod
    def test_processing_error_preserves_metadata() -> None:
        """ProcessingError retains operation-type and stage metadata."""
        error = FlextDbOracleExceptions.ProcessingError(
            "batch failed",
            operation_type="INSERT",
            processing_stage="commit",
        )

        tm.that(error.operation_type, eq="INSERT")
        tm.that(error.processing_stage, eq="commit")

    @staticmethod
    def test_timeout_error_preserves_metadata() -> None:
        """OracleTimeoutError retains query-id and elapsed-time metadata."""
        error = FlextDbOracleExceptions.OracleTimeoutError(
            "query timed out",
            query_id="q-42",
            elapsed_time=12.5,
        )

        tm.that(error.query_id, eq="q-42")
        tm.that(
            error.elapsed_time, eq=flext_infra.FlextInfraTestRunner.nodes.approx(12.5)
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "base"),
        [
            (FlextDbOracleExceptions.Error, e.BaseError),
            (FlextDbOracleExceptions.OracleConnectionError, e.FlextConnectionError),
            (FlextDbOracleExceptions.ProcessingError, e.OperationError),
            (FlextDbOracleExceptions.OracleTimeoutError, e.FlextTimeoutError),
        ],
    )
    def test_each_error_extends_its_flext_core_base(
        factory: type[e.BaseError],
        base: type[e.BaseError],
    ) -> None:
        """Every Oracle error is a subclass of its flext-core base contract."""
        tm.ok(issubclass(factory, base))
        tm.that(factory("msg"), is_=base)

    @staticmethod
    def test_family_extends_flext_core_exceptions() -> None:
        """FlextDbOracleExceptions composes the flext-core exceptions facade."""
        tm.that(FlextDbOracleExceptions.__mro__, has=e)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "factory",
        [
            FlextDbOracleExceptions.Error,
            FlextDbOracleExceptions.OracleConnectionError,
            FlextDbOracleExceptions.ProcessingError,
            FlextDbOracleExceptions.OracleTimeoutError,
        ],
    )
    def test_each_error_raises_and_is_catchable_as_exception(
        factory: type[e.BaseError],
    ) -> None:
        """Each Oracle error can be raised and caught as a builtin Exception."""
        message = "raised message"
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            Exception, match="raised message"
        ) as exc_info:
            raise factory(message)

        tm.that(str(exc_info.value), has="raised message")
