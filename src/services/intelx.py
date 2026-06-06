import uuid as _uuid
from dataclasses import dataclass
from pathlib import Path

from intelxapi import intelx as IntelXAPI

from src.exceptions import IntelXFileNotFound, IntelXInvalidDID

@dataclass(frozen=True)
class FileMetadata:
    id: str
    name: str
    type: int
    bucket: str

class IntelXService:
    def __init__(
        self,
        free_client: IntelXAPI,
        research_client: IntelXAPI,
        cache_dir: Path,
    ) -> None:
        self._free = free_client
        self._research = research_client

        self._cache_dir = cache_dir
        self._cache_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def validate_did(value: str) -> None:
        try:
            _uuid.UUID(value)
        except (ValueError, TypeError, AttributeError) as exc:
            raise IntelXInvalidDID(value) from exc

    def resolve_filename(self, did: str) -> Path:
        return self._cache_dir / did

    def resolve_metadata(self, did: str) -> FileMetadata:
        self.validate_did(did)

        search_id = self._free.INTEL_SEARCH(did)
        results = self._free.INTEL_SEARCH_RESULT(search_id, 1000)

        records = results.get("records", [])

        if not records:
            raise IntelXFileNotFound(did)

        record = records[0]
        
        return FileMetadata(
            id=did,
            name=record["name"],
            type=record["type"],
            bucket=record["bucket"],
        )

    def ensure_downloaded(self, metadata: FileMetadata) -> Path:
        filename = self.resolve_filename(metadata.id)

        if not filename.exists():
            self.download_to_cache(metadata)

        return filename