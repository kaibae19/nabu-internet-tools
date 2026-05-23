"""LLM Tool implementations for nabu_internet_tools."""
from __future__ import annotations

from .consult import ConsultAdvancedModelTool
from .search import WebSearchTool
from .weather import WeatherForecastTool
from .wikipedia import WikipediaLookupTool

__all__ = [
    "ConsultAdvancedModelTool",
    "WeatherForecastTool",
    "WebSearchTool",
    "WikipediaLookupTool",
]
