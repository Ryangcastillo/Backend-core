"""File Storage Connector for managing file operations."""

from __future__ import annotations

import asyncio
import json
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.bus import EventBus
from app.core.events import Channel, Message
from app.core.logging import get_logger


class FileStorageConnector:
    """Connector for file storage operations."""

    def __init__(self, bus: EventBus, base_path: str = "./storage") -> None:
        self.bus = bus
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self._logger = get_logger(self.__class__.__name__)

    async def save_file(
        self,
        file_path: str,
        content: bytes,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Save a file to storage."""
        try:
            full_path = self.base_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)

            await asyncio.get_event_loop().run_in_executor(None, self._write_file, full_path, content)

            # Save metadata if provided
            if metadata:
                meta_path = full_path.with_suffix(full_path.suffix + ".meta")
                await asyncio.get_event_loop().run_in_executor(
                    None, self._write_json, meta_path, metadata
                )

            self._logger.info("File saved", extra={"file_path": file_path})
            return str(full_path)

        except Exception as exc:
            self._logger.error("Failed to save file", extra={"file_path": file_path, "error": str(exc)})
            raise

    async def load_file(self, file_path: str) -> bytes:
        """Load a file from storage."""
        try:
            full_path = self.base_path / file_path
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            content = await asyncio.get_event_loop().run_in_executor(None, self._read_file, full_path)
            self._logger.debug("File loaded", extra={"file_path": file_path})
            return content

        except Exception as exc:
            self._logger.error("Failed to load file", extra={"file_path": file_path, "error": str(exc)})
            raise

    async def delete_file(self, file_path: str) -> None:
        """Delete a file from storage."""
        try:
            full_path = self.base_path / file_path
            if full_path.exists():
                await asyncio.get_event_loop().run_in_executor(None, os.remove, full_path)

                # Delete metadata file if exists
                meta_path = full_path.with_suffix(full_path.suffix + ".meta")
                if meta_path.exists():
                    await asyncio.get_event_loop().run_in_executor(None, os.remove, meta_path)

            self._logger.info("File deleted", extra={"file_path": file_path})

        except Exception as exc:
            self._logger.error("Failed to delete file", extra={"file_path": file_path, "error": str(exc)})
            raise

    async def list_files(self, directory: str = "") -> List[Dict[str, Any]]:
        """List files in a directory."""
        try:
            dir_path = self.base_path / directory
            if not dir_path.exists():
                return []

            files = []
            for item in dir_path.iterdir():
                if item.is_file() and not item.name.endswith(".meta"):
                    stat = item.stat()
                    file_info = {
                        "name": item.name,
                        "path": str(item.relative_to(self.base_path)),
                        "size": stat.st_size,
                        "modified": stat.st_mtime,
                        "is_file": True,
                    }

                    # Load metadata if exists
                    meta_path = item.with_suffix(item.suffix + ".meta")
                    if meta_path.exists():
                        try:
                            metadata = await asyncio.get_event_loop().run_in_executor(None, self._read_json, meta_path)
                            file_info["metadata"] = metadata
                        except Exception:
                            pass  # Ignore metadata read errors

                    files.append(file_info)

            self._logger.debug("Files listed", extra={"directory": directory, "count": len(files)})
            return files

        except Exception as exc:
            self._logger.error("Failed to list files", extra={"directory": directory, "error": str(exc)})
            raise

    async def create_directory(self, directory: str) -> None:
        """Create a directory."""
        try:
            dir_path = self.base_path / directory
            await asyncio.get_event_loop().run_in_executor(None, dir_path.mkdir, True, True)
            self._logger.info("Directory created", extra={"directory": directory})
        except Exception as exc:
            self._logger.error("Failed to create directory", extra={"directory": directory, "error": str(exc)})
            raise

    async def move_file(self, source: str, destination: str) -> None:
        """Move a file within storage."""
        try:
            src_path = self.base_path / source
            dst_path = self.base_path / destination
            dst_path.parent.mkdir(parents=True, exist_ok=True)

            await asyncio.get_event_loop().run_in_executor(None, shutil.move, src_path, dst_path)

            # Move metadata file if exists
            src_meta = src_path.with_suffix(src_path.suffix + ".meta")
            if src_meta.exists():
                dst_meta = dst_path.with_suffix(dst_path.suffix + ".meta")
                await asyncio.get_event_loop().run_in_executor(None, shutil.move, src_meta, dst_meta)

            self._logger.info("File moved", extra={"source": source, "destination": destination})

        except Exception as exc:
            self._logger.error("Failed to move file", extra={"source": source, "destination": destination, "error": str(exc)})
            raise

    async def copy_file(self, source: str, destination: str) -> None:
        """Copy a file within storage."""
        try:
            src_path = self.base_path / source
            dst_path = self.base_path / destination
            dst_path.parent.mkdir(parents=True, exist_ok=True)

            await asyncio.get_event_loop().run_in_executor(None, shutil.copy2, src_path, dst_path)

            # Copy metadata file if exists
            src_meta = src_path.with_suffix(src_path.suffix + ".meta")
            if src_meta.exists():
                dst_meta = dst_path.with_suffix(dst_path.suffix + ".meta")
                await asyncio.get_event_loop().run_in_executor(None, shutil.copy2, src_meta, dst_meta)

            self._logger.info("File copied", extra={"source": source, "destination": destination})

        except Exception as exc:
            self._logger.error("Failed to copy file", extra={"source": source, "destination": destination, "error": str(exc)})
            raise

    def _write_file(self, path: Path, content: bytes) -> None:
        """Synchronous file write."""
        with open(path, "wb") as f:
            f.write(content)

    def _read_file(self, path: Path) -> bytes:
        """Synchronous file read."""
        with open(path, "rb") as f:
            return f.read()

    def _write_json(self, path: Path, data: Dict[str, Any]) -> None:
        """Synchronous JSON write."""
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def _read_json(self, path: Path) -> Dict[str, Any]:
        """Synchronous JSON read."""
        with open(path, "r") as f:
            return json.load(f)
