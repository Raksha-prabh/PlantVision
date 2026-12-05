"""Idempotent schema upgrades for farm-history fields on existing PlantVision databases."""

from sqlalchemy import inspect, text

from backend.database import Base, engine
from backend.models_db import PredictionRecord


UPGRADE_COLUMNS = (
    "farm_id",
    "prediction_type",
    "predicted_result",
    "confidence_score",
    "model_version",
    "prediction_date",
)


def _column_names(inspector, table_name):
    return {column["name"] for column in inspector.get_columns(table_name)}


def ensure_farm_memory_schema(bind=engine):
    Base.metadata.create_all(bind=bind)

    inspector = inspect(bind)
    if "prediction_records" not in inspector.get_table_names():
        return

    existing_columns = _column_names(inspector, "prediction_records")
    new_columns = [
        column
        for column in PredictionRecord.__table__.columns
        if column.name in UPGRADE_COLUMNS and column.name not in existing_columns
    ]

    if new_columns:
        with bind.begin() as connection:
            for column in new_columns:
                column_type = str(column.type.compile(dialect=bind.dialect))
                statement = text(
                    f"ALTER TABLE prediction_records ADD COLUMN {column.name} {column_type}"
                )
                connection.execute(statement)

    for index in PredictionRecord.__table__.indexes:
        index.create(bind=bind, checkfirst=True)

    inspector = inspect(bind)
    has_farm_key = any(
        foreign_key.get("referred_table") == "farms"
        for foreign_key in inspector.get_foreign_keys("prediction_records")
    )
    if (
        not has_farm_key
        and bind.dialect.name != "sqlite"
        and "farm_id" in _column_names(inspector, "prediction_records")
    ):
        try:
            with bind.begin() as connection:
                connection.execute(
                    text(
                        "ALTER TABLE prediction_records "
                        "ADD CONSTRAINT fk_prediction_records_farms "
                        "FOREIGN KEY (farm_id) REFERENCES farms (id)"
                    )
                )
        except Exception as exc:
            print(f"WARNING: Could not add prediction_records farm foreign key ({exc}).")
