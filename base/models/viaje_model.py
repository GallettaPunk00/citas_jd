from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from base.config.mysqlconnection import connectToMySQL


@dataclass
class Viaje:
    id: int
    destination: str
    description: str
    start_date: str
    end_date: str
    creator_id: int

    @staticmethod
    def _db():
        return connectToMySQL()

    @classmethod
    def create(cls, data: Dict[str, Any]) -> int:
        result = cls._db().query(
            """
            INSERT INTO trips(destination, description, start_date, end_date, creator_id, created_at, updated_at)
            VALUES (%(destination)s, %(description)s, %(start_date)s, %(end_date)s, %(creator_id)s, NOW(), NOW())
            """,
            data,
        )
        return int(result[0]["last_insert_id"]) if result else 0

    @classmethod
    def delete(cls, trip_id: int, user_id: int) -> int:
        res = cls._db().query(
            "DELETE FROM trips WHERE id=%(id)s AND creator_id=%(uid)s",
            {"id": trip_id, "uid": user_id},
        )
        return int(res[0]["rowcount"]) if res else 0

    @classmethod
    def find(cls, trip_id: int) -> Optional[Dict[str, Any]]:
        rows = cls._db().query(
            """
            SELECT t.*, u.first_name, u.last_name
            FROM trips t JOIN users u ON u.id = t.creator_id
            WHERE t.id=%(id)s
            """,
            {"id": trip_id},
        )
        return rows[0] if rows else None

    @classmethod
    def list_for_dashboard(cls, current_user_id: int) -> Dict[str, List[Dict[str, Any]]]:
        mine = cls._db().query(
            """
            SELECT DISTINCT t.*
            FROM trips t
            LEFT JOIN trip_joins j ON j.trip_id = t.id
            WHERE t.creator_id=%(uid)s OR j.user_id=%(uid)s
            ORDER BY t.start_date ASC
            """,
            {"uid": current_user_id},
        )
        others = cls._db().query(
            """
            SELECT t.*
            FROM trips t
            WHERE t.creator_id<>%(uid)s AND t.id NOT IN (
                SELECT trip_id FROM trip_joins WHERE user_id=%(uid)s
            )
            ORDER BY t.start_date ASC
            """,
            {"uid": current_user_id},
        )
        return {"mine": mine, "others": others}

    # Uniones
    @classmethod
    def join(cls, trip_id: int, user_id: int) -> None:
        cls._db().query(
            """
            INSERT IGNORE INTO trip_joins(user_id, trip_id, created_at)
            VALUES(%(uid)s, %(tid)s, NOW())
            """,
            {"uid": user_id, "tid": trip_id},
        )

    @classmethod
    def cancel_join(cls, trip_id: int, user_id: int) -> None:
        cls._db().query(
            "DELETE FROM trip_joins WHERE user_id=%(uid)s AND trip_id=%(tid)s",
            {"uid": user_id, "tid": trip_id},
        )

    @staticmethod
    def validate(data: Dict[str, str]) -> Dict[str, str]:
        errors: Dict[str, str] = {}
        destination = (data.get("destination") or "").strip()
        description = (data.get("description") or "").strip()
        start_date = (data.get("start_date") or "").strip()
        end_date = (data.get("end_date") or "").strip()
        if not destination:
            errors["destination"] = "Destino es requerido."
        if not description:
            errors["description"] = "Descripción es requerida."
        if not start_date or not end_date:
            errors["dates"] = "Debe indicar fechas de inicio y fin."
        else:
            if end_date < start_date:
                errors["dates"] = "La fecha fin debe ser posterior a la fecha inicio."
        return errors


