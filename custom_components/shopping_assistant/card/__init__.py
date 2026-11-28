"""Serve the Shopping Assistant dashboard card and load it in the frontend."""
from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from ..const import DOMAIN

CARD_FILENAME = "shopping-assistant-card.js"
CARD_SOURCE = Path(__file__).parent / CARD_FILENAME
CARD_URL = f"/{DOMAIN}/{CARD_FILENAME}"


async def async_register_card(hass: HomeAssistant) -> None:
    """Serve the card from the integration folder and add it to every dashboard.

    Nothing is written to the config folder: the card is served straight from
    the integration, so an update of the integration updates the card. The
    version query string makes browsers fetch the new file after an update,
    which lets the file be cached otherwise.
    """
    integration = await async_get_integration(hass, DOMAIN)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(CARD_SOURCE), True)]
    )
    if "frontend" in hass.config.components:
        add_extra_js_url(hass, f"{CARD_URL}?v={integration.version}")
