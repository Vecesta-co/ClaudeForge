# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import datetime
import uuid

from peewee import (
    CharField,
    DateField,
    DateTimeField,
    FloatField,
    ForeignKeyField,
    Model,
    SqliteDatabase,
    TextField,
    UUIDField,
)

from clauseforge.core.config import settings

db = SqliteDatabase(settings.DATABASE_URL.replace("sqlite:///", ""))


class BaseModel(Model):
    class Meta:
        database = db


class Contract(BaseModel):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    filename = CharField()
    original_path = CharField()
    uploaded_at = DateTimeField(default=datetime.datetime.now)
    status = CharField(default="PENDING")  # PENDING, RUNNING, DONE, ERROR


class ClauseRecord(BaseModel):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    contract = ForeignKeyField(Contract, backref='clauses')
    clause_type = CharField()
    raw_text = TextField()
    risk_level = CharField()
    risk_score = FloatField()
    citation_path = CharField()
    created_at = DateTimeField(default=datetime.datetime.now)


class ObligationRecord(BaseModel):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    contract = ForeignKeyField(Contract, backref='obligations')
    description = TextField()
    deadline = DateField(null=True)
    responsible_party = CharField()
    created_at = DateTimeField(default=datetime.datetime.now)


class AnalysisJobRecord(BaseModel):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    contract = ForeignKeyField(Contract, backref='jobs')
    started_at = DateTimeField(default=datetime.datetime.now)
    completed_at = DateTimeField(null=True)
    status = CharField()
    error_msg = TextField(null=True)


class FeedbackRecord(BaseModel):
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    clause = ForeignKeyField(ClauseRecord, backref='feedbacks')
    is_correct = CharField() # "YES", "NO"
    correction_notes = TextField(null=True)
    created_at = DateTimeField(default=datetime.datetime.now)

def init_db() -> None:
    db.connect()
    db.create_tables([Contract, ClauseRecord, ObligationRecord, AnalysisJobRecord, FeedbackRecord])
