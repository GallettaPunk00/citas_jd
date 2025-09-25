from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, Optional

from werkzeug.security import check_password_hash, generate_password_hash

from base.config.mysqlconnection import connectToMySQL


EMAIL_REGEX = re.compile(r"^[\w\.-]+@([\w\-]+\.)+[A-Za-z]{2,}$")


@dataclass
class Usuario:
    id: int
    first_name: str
    last_name: str
    email: str
    password_hash: str

    @staticmethod
    def _db():
        return connectToMySQL()

    @classmethod
    def from_row(cls, row: Dict[str, Any]) -> "Usuario":
        return cls(
            id=row["id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            password_hash=row["password_hash"],
        )

    # CRUD
    @classmethod
    def find_by_email(cls, email: str) -> Optional["Usuario"]:
        rows = cls._db().query(
            """
            SELECT id, first_name, last_name, email, password_hash
            FROM users WHERE email = %(email)s LIMIT 1
            """,
            {"email": email},
        )
        return cls.from_row(rows[0]) if rows else None

    @classmethod
    def create(cls, data: Dict[str, Any]) -> int:
        result = cls._db().query(
            """
            INSERT INTO users(first_name, last_name, email, password_hash, created_at, updated_at)
            VALUES(%(first_name)s, %(last_name)s, %(email)s, %(password_hash)s, NOW(), NOW())
            """,
            data,
        )
        return int(result[0]["last_insert_id"]) if result else 0

    # Validaciones
    @staticmethod
    def validate_registration(form: Dict[str, str]) -> Dict[str, str]:
        errors: Dict[str, str] = {}
        first_name = (form.get("first_name") or "").strip()
        last_name = (form.get("last_name") or "").strip()
        email = (form.get("email") or "").strip().lower()
        password = form.get("password") or ""
        confirm = form.get("confirm") or ""

        if len(first_name) < 2:
            errors["first_name"] = "Nombre debe tener al menos 2 caracteres."
        if len(last_name) < 2:
            errors["last_name"] = "Apellido debe tener al menos 2 caracteres."
        if not EMAIL_REGEX.match(email):
            errors["email"] = "Email inválido."
        else:
            if Usuario.find_by_email(email):
                errors["email"] = "El email ya está registrado."
        if len(password) < 8:
            errors["password"] = "Contraseña debe tener al menos 8 caracteres."
        if password != confirm:
            errors["confirm"] = "Las contraseñas no coinciden."
        return errors

    @staticmethod
    def validate_login(form: Dict[str, str]) -> Dict[str, str]:
        errors: Dict[str, str] = {}
        email = (form.get("email") or "").strip().lower()
        password = form.get("password") or ""
        user = Usuario.find_by_email(email)
        if not user or not check_password_hash(user.password_hash, password):
            errors["login"] = "Credenciales inválidas."
        return errors

    @staticmethod
    def hash_password(plain_password: str) -> str:
        return generate_password_hash(plain_password)


