# Changelog

## 1.1.0

### Added

- Exposes the existing shopping list as a native Home Assistant to-do entity. Manage the same list from the To-do lists panel, with `todo.*` actions, or with Assist when the entity is exposed.
- Supports quantities in to-do titles (for example, `2 × Milk`) and maps the to-do description to the list note. Completing an item removes it from the list instead of keeping a completed entry.

### Changed

- Serves the bundled dashboard card directly from the integration and loads it automatically in the frontend. The card is no longer copied to `config/www/shopping-assistant/`.
- Uses the integration version in the card URL so browsers can fetch an updated card after an upgrade. The bundled card identifies itself as version `1.0.1`.

### Upgrade note

- If you manually registered an older copy of the card as a dashboard resource, remove that resource. Existing `custom:shopping-assistant-card` configurations do not need a new card type.
- The existing shopping list sensor and `shopping_assistant` actions remain available. The new to-do entity uses the same stored list. The minimum Home Assistant version remains **2025.12.2**.

## 1.0.0

First release. Requires Home Assistant 2025.12.2 or newer.

- Barcode scanning from phone sharing or a webhook, with OpenFoodFacts API v3.6 lookups and local product storage.
- A built-in shopping list for scanned products and plain-text items, with quantities and notes.
- A dashboard card for scanning, list management, product details and naming unknown barcodes, with Home cards and Home Assistant theme support. In this release, the card was copied to `www/shopping-assistant/`.
- Optional price and expiry tracking, including an **Expiring soon** sensor.
- Product details, nutrition and photo contributions to OpenFoodFacts, with a test server option.
- Data export, import and reset actions.
