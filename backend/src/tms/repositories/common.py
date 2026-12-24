"""Small persistence primitives. Repositories own SQLAlchemy interaction."""
from sqlalchemy import select

def get(db, model, key): return db.get(model, key)
def scalars(db, statement): return db.scalars(statement)
def scalar(db, statement): return db.scalar(statement)
def add(db, instance): db.add(instance)
def delete(db, instance): db.delete(instance)
def flush(db): db.flush()
def commit(db): db.commit()
def rollback(db): db.rollback()
def refresh(db, instance): db.refresh(instance)
