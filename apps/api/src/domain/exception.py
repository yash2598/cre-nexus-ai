class CRENexusError(Exception):
    """Base domain exception for cre-nexus-ai."""


class SecurityViolationError(CRENexusError):
    """Raised when SQLGlot detects DDL/DML, multi-statements, or restricted catalogs."""


class SQLExecutionError(CRENexusError):
    """Raised when PostgreSQL fails to execute a validated read-only SQL query."""


class MaxRetriesExceededError(CRENexusError):
    """Raised when the LangGraph self-correction loop exhausts allowed retries."""