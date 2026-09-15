from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseJobConnector(ABC):
    """
    Modular generic interface for all job ingestion sources:
    - Authorized APIs
    - Feeds / Permitted Sources
    - User-provided manual entries
    - URL metadata extractors
    """

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Name/Identifier of the connector source."""
        pass

    @abstractmethod
    def search_jobs(self, query: str, location: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        """Searches for jobs matching parameters."""
        pass

    @abstractmethod
    def fetch_job(self, external_id: str) -> Optional[Dict[str, Any]]:
        """Fetches detailed job information by external ID or URL."""
        pass

    @abstractmethod
    def normalize_job(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalizes external job payload into standard CareerPilot schema."""
        pass
