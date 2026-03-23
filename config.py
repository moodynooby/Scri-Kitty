"""Tool registry and configuration for unified app."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ToolConfig:
    """Configuration for a tool."""
    id: str
    name: str
    description: str
    icon: str
    route: str
    external: bool = False
    external_url: Optional[str] = None
    enabled: bool = True


# Registry of available tools
TOOLS = [
    ToolConfig(
        id="ppt-to-pdf",
        name="PPT to PDF",
        description="Convert PowerPoint and Word files to PDF format",
        icon="📄",
        route="/tools/ppt-to-pdf",
        external=False,
        enabled=True,
    ),
    ToolConfig(
        id="depixelize",
        name="Depixelize",
        description="Recover text from pixelated images",
        icon="🖼️",
        route="/tools/depixelize",
        external=False,
        enabled=True,
    ),
    ToolConfig(
        id="noise-gen",
        name="Noise Generator",
        description="Generate newspaper grain/noise textures",
        icon="📰",
        route="/tools/noise-gen",
        external=False,
        enabled=True,
    ),
]


@dataclass
class AppConfig:
    """Application configuration."""
    app_name: str = "Scri-Kitty"
    debug: bool = True
    host: str = "127.0.0.1"  # Localhost only for security
    port: int = 8000
    tools: list = None

    def __post_init__(self):
        if self.tools is None:
            self.tools = TOOLS


config = AppConfig()
