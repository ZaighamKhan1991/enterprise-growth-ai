"""SQLite contracts demonstrate reconciliation without an external service."""
import sqlite3
import numpy as np
from .simulation import Observations


def reconcile(observed: Observations):
    a = observed.accounts
    if not (len(a) == len(observed.assignment) == len(observed.outcome)
            == len(a.size) == len(a.friction)):
        raise ValueError("Columns must have equal lengths")
    if not np.isfinite(observed.outcome).all() or not np.isfinite(a.spend).all():
        raise ValueError("Nonfinite values are invalid")
    if not np.isin(observed.assignment, [0, 1]).all():
        raise ValueError("Assignment must be binary")
    if not np.isin(a.size, [0, 1, 2]).all() or not np.isin(a.friction, [0, 1]).all():
        raise ValueError("Invalid feature categories")
    if (a.spend <= 0).any():
        raise ValueError("Spend must be positive")
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE accounts(id INTEGER PRIMARY KEY, size INTEGER, friction INTEGER, spend REAL)")
        db.execute("CREATE TABLE outcomes(id INTEGER PRIMARY KEY, assignment INTEGER, outcome REAL)")
        db.executemany("INSERT INTO accounts VALUES(?,?,?,?)", [
            (i, int(a.size[i]), int(a.friction[i]), float(a.spend[i])) for i in range(len(a))])
        db.executemany("INSERT INTO outcomes VALUES(?,?,?)", [
            (i, int(observed.assignment[i]), float(observed.outcome[i])) for i in range(len(a))])
        rows = db.execute("SELECT assignment, COUNT(*), SUM(spend), SUM(outcome) FROM accounts JOIN outcomes USING(id) GROUP BY assignment ORDER BY assignment").fetchall()
    if sum(row[1] for row in rows) != len(a):
        raise ValueError("Join changed the account count")
    if not np.isclose(sum(row[2] for row in rows), a.spend.sum()):
        raise ValueError("Spend reconciliation failed")
    if not np.isclose(sum(row[3] for row in rows), observed.outcome.sum()):
        raise ValueError("Outcome reconciliation failed")
    return {"accounts": len(a), "arms": {str(r[0]): r[1] for r in rows}}
