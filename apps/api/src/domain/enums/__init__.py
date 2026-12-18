from enum import StrEnum


class AssetType(StrEnum):
    OFFICE = "OFFICE"
    INDUSTRIAL = "INDUSTRIAL"
    RETAIL = "RETAIL"
    MULTI_FAMILY = "MULTI_FAMILY"


class BuildingClass(StrEnum):
    CLASS_A = "CLASS_A"
    CLASS_B = "CLASS_B"
    CLASS_C = "CLASS_C"


class ESGCertification(StrEnum):
    LEED_PLATINUM = "LEED_PLATINUM"
    LEED_GOLD = "LEED_GOLD"
    ENERGY_STAR = "ENERGY_STAR"
    WELL = "WELL"
    NONE = "NONE"


class LeaseType(StrEnum):
    TRIPLE_NET = "TRIPLE_NET"
    FULL_SERVICE_GROSS = "FULL_SERVICE_GROSS"
    MODIFIED_GROSS = "MODIFIED_GROSS"


class LeaseStatus(StrEnum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    EXPIRING_SOON = "EXPIRING_SOON"


class QueryIntent(StrEnum):
    ANALYTICAL_SQL = "ANALYTICAL_SQL"
    SCHEMA_HELP = "SCHEMA_HELP"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class ChartType(StrEnum):
    BAR = "BAR"
    LINE = "LINE"
    PIE = "PIE"
    SCATTER = "SCATTER"
    KPI_CARD = "KPI_CARD"
    TABLE = "TABLE"


class ValueFormat(StrEnum):
    CURRENCY = "CURRENCY"
    PERCENT = "PERCENT"
    NUMBER = "NUMBER"
    INTEGER = "INTEGER"
    TEXT = "TEXT"


class PipelineStep(StrEnum):
    INTENT_ROUTER = "INTENT_ROUTER"
    GROUNDING = "GROUNDING"
    SQL_GENERATION = "SQL_GENERATION"
    SECURITY_GATE = "SECURITY_GATE"
    EXECUTION = "EXECUTION"
    REPAIR = "REPAIR"
    VISUALIZATION = "VISUALIZATION"


class StepStatus(StrEnum):
    STARTED = "STARTED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"


class ForbiddenSQLKeyword(StrEnum):
    DROP = "DROP"
    DELETE = "DELETE"
    UPDATE = "UPDATE"
    INSERT = "INSERT"
    ALTER = "ALTER"
    TRUNCATE = "TRUNCATE"
    GRANT = "GRANT"
    REVOKE = "REVOKE"
    CREATE = "CREATE"
    COPY = "COPY"
    EXECUTE = "EXECUTE"