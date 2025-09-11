"""Database Connector for managing database connections and operations."""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger
from app.core.models import DatabaseManager, get_database_manager


class DatabaseConnector:
    """Connector for database operations."""

    def __init__(self, bus: EventBus) -> None:
        self.bus = bus
        self._logger = get_logger(self.__class__.__name__)

    async def execute_query(
        self,
        query: str,
        params: Optional[Dict[str, Any]] = None,
        fetch: bool = True,
    ) -> List[Dict[str, Any]]:
        """Execute a raw SQL query."""
        try:
            db_manager = get_database_manager()
            session = await db_manager.get_session()

            async with session:
                result = await session.execute(text(query), params or {})

                if fetch:
                    rows = result.fetchall()
                    columns = result.keys()
                    return [dict(zip(columns, row)) for row in rows]
                else:
                    await session.commit()
                    return []

        except Exception as exc:
            self._logger.error("Database query failed", extra={"query": query, "error": str(exc)})
            raise

    async def execute_select(self, table: str, where: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Execute a SELECT query on a table."""
        try:
            db_manager = get_database_manager()
            session = await db_manager.get_session()

            async with session:
                query = f"SELECT * FROM {table}"
                params = {}

                if where:
                    conditions = []
                    for key, value in where.items():
                        conditions.append(f"{key} = :{key}")
                        params[key] = value
                    query += " WHERE " + " AND ".join(conditions)

                result = await session.execute(text(query), params)
                rows = result.fetchall()
                columns = result.keys()
                return [dict(zip(columns, row)) for row in rows]

        except Exception as exc:
            self._logger.error("Database select failed", extra={"table": table, "where": where, "error": str(exc)})
            raise

    async def execute_insert(self, table: str, data: Dict[str, Any]) -> int:
        """Execute an INSERT query."""
        try:
            db_manager = get_database_manager()
            session = await db_manager.get_session()

            async with session:
                columns = ", ".join(data.keys())
                placeholders = ", ".join(f":{key}" for key in data.keys())
                query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"

                result = await session.execute(text(query), data)
                await session.commit()

                # Get the last inserted ID if available
                if hasattr(result, 'lastrowid'):
                    return result.lastrowid or 0
                return 0

        except Exception as exc:
            self._logger.error("Database insert failed", extra={"table": table, "data": data, "error": str(exc)})
            raise

    async def execute_update(
        self,
        table: str,
        data: Dict[str, Any],
        where: Dict[str, Any],
    ) -> int:
        """Execute an UPDATE query."""
        try:
            db_manager = get_database_manager()
            session = await db_manager.get_session()

            async with session:
                set_clause = ", ".join(f"{key} = :{key}" for key in data.keys())
                where_clause = " AND ".join(f"{key} = :w_{key}" for key in where.keys())

                params = {f"w_{k}": v for k, v in where.items()}
                params.update(data)

                query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
                result = await session.execute(text(query), params)
                await session.commit()

                return result.rowcount

        except Exception as exc:
            self._logger.error("Database update failed", extra={"table": table, "data": data, "where": where, "error": str(exc)})
            raise

    async def execute_delete(self, table: str, where: Dict[str, Any]) -> int:
        """Execute a DELETE query."""
        try:
            db_manager = get_database_manager()
            session = await db_manager.get_session()

            async with session:
                where_clause = " AND ".join(f"{key} = :{key}" for key in where.keys())
                query = f"DELETE FROM {table} WHERE {where_clause}"

                result = await session.execute(text(query), where)
                await session.commit()

                return result.rowcount

        except Exception as exc:
            self._logger.error("Database delete failed", extra={"table": table, "where": where, "error": str(exc)})
            raise
