# Troubleshooting

<!-- TOC START -->

- [Connection Issues](#connection-issues)
  - ["Connection failed"](#connection-failed)
  - ["Invalid username/password"](#invalid-usernamepassword)
  - ["Service name not found"](#service-name-not-found)
- [CLI Issues](#cli-issues)
  - [SimpleNamespace stubs](#simplenamespace-stubs)
- [Installation Issues](#installation-issues)
  - ["No module named 'oracledb'"](#no-module-named-oracledb)
  - ["ImportError: r"](#importerror-r)
- [Performance Issues](#performance-issues)
  - [Slow queries](#slow-queries)
- [Missing Features](#missing-features)
  - [No support](#no-support)
  - [No DataFrame support](#no-dataframe-support)
- [Testing](#testing)
  - [Oracle XE container](#oracle-xe-container)

<!-- TOC END -->

Common issues and solutions for flext-db-oracle.

## Connection Issues

### "Connection failed"

Check Oracle database connectivity:

```bash
# Test network connection
telnet oracle-host 1521

# Verify environment variables
echo $ORACLE_HOST
echo $ORACLE_PORT
echo $ORACLE_SERVICE_NAME
echo $ORACLE_USERNAME
```

### "Invalid username/password"

Verify credentials in environment variables or settings.

### "Service name not found"

Check service_name parameter matches Oracle database configuration.

## CLI Issues

### SimpleNamespace stubs

CLI formatter and interactions use stub implementations:

```python
from types import SimpleNamespace

# client.py lines 60-67 contain SimpleNamespace stubs
self = SimpleNamespace()
self.formatter = SimpleNamespace()
self.interactions = SimpleNamespace()
```

This causes limited CLI functionality.

## Installation Issues

### "No module named 'oracledb'"

Install dependencies:

```bash
make setup
```

### "ImportError: r"

Ensure flext-core is installed:

```bash
make setup
```

## Performance Issues

### Slow queries

- flext-db-oracle uses SQLAlchemy abstraction only
- No direct Python-oracledb optimization
- No support for concurrent operations
- No DataFrame operations for bulk data

## Missing Features

### No support

flext-db-oracle has 0 methods. For operations, consider direct Python-oracledb.

### No DataFrame support

No integration with Pandas, PyArrow, or Polars. Python-oracledb 3.4+ has native
DataFrame support.

## Testing

### Oracle XE container

```bash
# The shared_oracle_container fixture (tests/conftest.py) starts container
# flext-oracle-db-test through FlextTestsDocker; the port is published to
# TEST_ORACLE_PORT for the session.
make tests TESTS=tests/integration
```

---

Updated: April 14, 2026 | Version: 0.12.0-dev
