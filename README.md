# Shopping Assistant for Home Assistant

Scan a barcode to look up a product in [OpenFoodFacts](https://world.openfoodfacts.org/) and add it to your shopping list. Use the included dashboard card for scanning and product details, or manage the same list from Home Assistant's native To-do lists panel.

## What it does

- Accepts barcodes shared from a phone, sent by a hardware scanner, or entered in the dashboard card.
- Looks up product names, brands, pack sizes, ingredients, allergens, nutrition, Nutri-Score, Green-Score and NOVA group when OpenFoodFacts has those details.
- Keeps a local product database and a shopping list with quantities and notes. Add ordinary items without a barcode, or give an unknown barcode a name yourself.
- Optionally tracks recorded prices and expiry dates. You can also contribute product details and photos to OpenFoodFacts if you enable submissions.

## Requirements

- Home Assistant **2025.12.2 or newer**.
- A contact email address, sent to OpenFoodFacts in the API User-Agent. An OpenFoodFacts account is only needed for contributions.
- Internet access for OpenFoodFacts lookups and submissions. The local list and saved products do not need a new lookup for each use.

See the [OpenFoodFacts API usage form](https://docs.google.com/forms/d/e/1FAIpQLSdIE3D8qvjC_zRJw1W8OmuHhsWJ_NSckiiniAHlfaVwUZCziQ/viewform) and [terms of use](https://world.openfoodfacts.org/terms-of-use).

## Installation

### HACS

1. Open **Custom repositories** in HACS and add [swetoast/ha-shopping-assistant](https://github.com/swetoast/ha-shopping-assistant) with the type **Integration**.
2. Install **Shopping Assistant** and restart Home Assistant.
3. Go to **Settings > Devices & services > Add integration** and choose **Shopping Assistant**.

### Manual

Copy the repository's `custom_components/shopping_assistant` folder into `custom_components/` in your Home Assistant configuration directory. Restart Home Assistant and add **Shopping Assistant** from **Devices & services**.

## Setup

Enter your contact email and choose whether recognised barcode scans should automatically add items to the list. Shopping Assistant supports one configuration entry. You can change these settings under **Configure**; saving reloads the integration entry.

| Option | Default | What it does |
|---|---|---|
| Add scanned products to the shopping list | On | Adds recognised products from phone sharing and the scanner webhook. The explicit scan-to-list action adds them regardless of this option. |
| Name languages | `sv, en, de, fr, es` | Comma-separated two-letter codes in preferred order. The first is also used for product contributions. |
| Show notifications | On | Creates Home Assistant notifications for added products and newly looked-up unknown barcodes. |
| Price tracking | Off | Enables `add_price`. Prices are entered manually, not fetched from stores. |
| Expiry tracking | Off | Enables `set_expiry` and the **Expiring soon** sensor. |
| Webhook for barcode scanners | Off | Enables the scanner webhook. Save, then reopen the options to copy its URL. |
| Only accept webhook calls from the local network | On | Keeps the scanner endpoint local by default. Keep the webhook URL private. |
| Allow submitting to OpenFoodFacts | Off | Enables product and photo contributions. Requires your OpenFoodFacts username and password. |
| Use the OpenFoodFacts test server | Off | Uses the test server for OpenFoodFacts requests rather than the production database. |

## Scan and find products

- **Phone:** Scan with a barcode app, then share the barcode to the Home Assistant Companion app. Sharing it as plain text is the simplest option.
- **Scanner or script:** Enable the webhook and send a valid barcode to the URL from **Configure**. It accepts `GET`, `POST` or `PUT`. For a JSON request body, send an object such as `{"ean":"3017624010701"}`. Accepted keys are `ean`, `barcode`, `code` and `text`.
- **Dashboard:** Enter a barcode in the card or use its camera scanner when the browser supports barcode detection and allows camera access. You can also enter a name such as `Bananas` to add it without a barcode.

Phone sharing and the webhook check GTIN-8, GTIN-12, GTIN-13 and GTIN-14 check digits and ignore repeat scans of the same code within three seconds. Explicit Home Assistant actions accept 8 to 14 digits with optional spaces or dashes. Codes that are not valid GTINs are not sent to OpenFoodFacts.

Saved products are returned from the local database. Unedited OpenFoodFacts records older than 30 days can refresh in the background. Barcodes without a usable result are cached as unknown for 24 hours; network failures and rate limits are not saved as unknown products. Name an unknown barcode in the card's **To name** tab or use this action:

```yaml
action: shopping_assistant.name_last_unknown
data:
  name: "Store brand milk 1 l"
```

`name_last_unknown` adds the product to the list by default. Set `add_to_shopping_list: false` to name it without adding it.

## Use the shopping list

Shopping Assistant stores the list itself. The native to-do entity, dashboard card and `shopping_assistant` actions all use that same list; there is no second list to sync or separately configure.

### Home Assistant To-do lists

Open **To-do lists** and select the Shopping Assistant list. You can add, edit, remove and check off items, or use Home Assistant's `todo.*` actions against the entity. To use it with Assist, expose the to-do entity to Assist and refer to it by name.

- **Checking off removes the item.** Shopping Assistant treats it as bought and does not keep a completed-items history.
- Enter `2 × Milk` or `2 x Milk` to set a quantity in an item title. A scanned product keeps its saved product name when edited through the to-do list. The to-do description is the list item's note.

### Dashboard card

The card is served directly from the integration and loaded automatically in the Home Assistant frontend. It no longer copies a file to `config/www/shopping-assistant/`, and you do not need to add a dashboard resource. If you registered an older copy as a resource, remove that resource to avoid loading the old card alongside the bundled one.

In dashboard edit mode, select **Add card** and search for **Shopping Assistant**, or use:

```yaml
type: custom:shopping-assistant-card
```

The **List** tab handles shopping, search, filters, sorting and recorded-price estimates. Select a product to see its details or edit it. **To name** lists unknown barcodes, and **Expiring** shows expiry information when tracking is enabled. Camera scanning is optional; manual entry works without it.

| Card option | Default | What it does |
|---|---|---|
| `title` | `Shopping` | Card title. |
| `entity` | Automatic | Overrides the shopping list sensor used by the card. Use the sensor, not the `todo` entity. |
| `scan_action` | `add` | Use `lookup` to look up a barcode without adding it. |
| `show_scanner` | `true` | Shows the camera control when supported. |
| `show_filters` | `true` | Shows search, filters and sorting. |
| `show_totals` | `true` | Shows an estimate based on recorded prices. |
| `show_stats` | `true` | Shows scan statistics. |
| `style` | `auto` | Chooses the Home cards style when detected, otherwise the Home Assistant theme. Override with `home` or `default`. |
| `surface` | `auto` | Uses a flat surface with the Home style. Override with `flat` or `card`. |
| `icon` | Style default | Sets the header icon. An empty value hides it. |
| `accent` | Theme colour | Overrides the accent colour. |

### Add an item from an automation

```yaml
action: shopping_assistant.add_to_shopping_list
data:
  name: Bananas
  quantity: "6"
  note: Ripe ones
```

Scanned products are matched by barcode and plain-text items by name. Adding an existing item normally increases its count. Non-numeric quantities such as `500 g` are not incremented as if they were whole numbers. The item `quantity` is how much to buy; `net_quantity` is the size of the product package.

## Entities

Find the entities under the **Shopping Assistant** integration. Home Assistant generates entity IDs, so use the IDs shown in your instance when targeting them in automations.

| Entity | Domain | What it shows |
|---|---|---|
| Shopping list | `todo` | The native view of the list. Checking off an item removes it. |
| Shopping list | `sensor` | Number of list entries. The `items` attribute contains list items with available product details. |
| Statistics | `sensor` | Total scans, with lookup counts and last scan details. |
| Unknown products | `sensor` | Count of unknown barcodes. The `unknowns` attribute shows up to 20; use `list_unknowns` for the full list. |
| Expiring soon | `sensor` | Products expiring within seven days, including already-expired products. Only available with expiry tracking enabled. |
| API problem | `binary_sensor` | Indicates a recorded OpenFoodFacts failure or rate limit. Check `last_error` for details. |

Where provided, nutrition values use the basis in `nutrition_per` (per 100 g or 100 ml). Check the package for allergens; community-supplied data can be incomplete or incorrect.

## Actions

Prefix these action names with `shopping_assistant.`, for example `shopping_assistant.lookup_product`. Use `response_variable` in scripts to capture a response. **Required** means the action is response-only when called from a script.

| Action | Response | What it does |
|---|---|---|
| `lookup_product` | Optional | Looks up an `ean` without counting a scan. `force_refresh: true` bypasses the cache and can overwrite local edits to OpenFoodFacts fields if the lookup succeeds. |
| `name_product` | No | Names a barcode locally. Set `add_to_shopping_list: true` to add it. |
| `name_last_unknown` | No | Names the last unknown barcode and adds it to the list by default. |
| `update_product` | Optional | Adds or edits product details. Can also add the product to the list or submit eligible edits. |
| `remove_product` | No | Removes a local product or unknown barcode and any list items linked to it. |
| `list_unknowns` | Required | Returns all unknown barcodes. |
| `add_scanned_to_shopping_list` | Optional | Processes and counts a scan, adding the product if it is recognised. |
| `add_to_shopping_list` | Optional | Adds an item by name, with an optional `quantity` and `note`. |
| `update_shopping_list_item` | Optional | Changes an item's name, quantity or note. Empty quantity or note values clear those fields. |
| `remove_from_shopping_list` | No | Removes a list item. |
| `clear_shopping_list` | Optional | Removes all list items without deleting the product database. |
| `get_shopping_list` | Required | Returns the current list, item IDs and product details. |
| `add_price` | No | Records a price and optional store. If omitted, `currency` defaults to the Home Assistant currency. |
| `set_expiry` | No | Sets a product's expiry date. |
| `submit_to_openfoodfacts` | Optional | Saves any supplied edits and sends eligible product fields to OpenFoodFacts. |
| `upload_image_to_openfoodfacts` | Optional | Uploads a photo from an allowed path on the Home Assistant host. |
| `export_data` | Required | Returns a snapshot of the stored data. |
| `import_data` | Optional | Imports products; can also replace the list when the backup contains one. |
| `reset_database` | Optional | Clears selected data. Requires `confirm: true`. |

Use either `item` (the list item ID) or `ean` (for a scanned product) when updating or removing a list entry.

## Events

| Event | When it fires |
|---|---|
| `shopping_assistant_product_scanned` | A scan is processed. Includes `ean`, `name`, `source` and `origin`. |
| `shopping_assistant_missing_product` | A barcode is recorded as unknown. Includes `ean`, `source` and `seen_count`. |
| `shopping_assistant_lookup_completed` | A fresh lookup resolves to a product or an unknown barcode. Includes `ean`, `found`, `name` and `source`. Not fired for a cache hit. |
| `shopping_assistant_product_saved` | Product details are saved locally. |
| `shopping_assistant_product_removed` | A local product or unknown barcode is deleted. |
| `shopping_assistant_import_complete` | An import finishes. Includes `imported_count`. |
| `shopping_assistant_off_submitted` | A product or photo submission succeeds or fails at OpenFoodFacts. Includes `ean`, `kind`, `test_mode` and `ok`. |

Scan origins are `share`, `webhook` and `service`. Scan sources are `local`, `openfoodfacts`, `cached_missing`, `missing`, `rate_limited` and `error`.

## Contribute to OpenFoodFacts

Enable **Allow submitting to OpenFoodFacts** and enter your OpenFoodFacts credentials in the integration options. Use the test server to try contributions without writing to the production database. Submit edited product details from the card, with `submit_to_openfoodfacts`, or by setting `submit_to_openfoodfacts: true` on `update_product`.

Only eligible fields you entered are submitted. Product notes, shopping-list notes, recorded prices and expiry dates stay local. For photo uploads, use `upload_image_to_openfoodfacts` with a file path allowed by Home Assistant. Prefer storing credentials in the integration options rather than in action data, where they can appear in automation traces.

## Data and backups

Shopping Assistant stores its products, unknown barcodes, shopping list and statistics in `.storage/shopping_assistant` in your Home Assistant configuration directory. Keep a Home Assistant backup for a full restore. The integration's `export_data` action returns a data snapshot, but `import_data` is not a full restore of every section:

- With `merge: true` (default), it adds only products not already stored. It does not merge shopping-list items.
- With `merge: false`, it replaces all products and replaces the list only if the backup contains `shopping_list`. It does not restore saved scan statistics or import unknown-barcode history.

To clean up old products and unknown barcodes without clearing the list:

```yaml
action: shopping_assistant.reset_database
data:
  confirm: true
  sections: [products, unknowns]
  older_than_days: 365
```

Age-based cleanup uses the product's last activity or the unknown barcode's last sighting. Products still referenced by the list are kept, and an age-limited reset leaves statistics alone. Export or back up your data before resetting it.

## Troubleshooting

- **The card isn't in the picker:** Restart Home Assistant after installation, then reload the dashboard. Remove any manually registered resource for an older copy of the card.
- **A scan doesn't add an item:** Check the auto-add option for phone and webhook scans. A barcode without a usable name needs to be named first. With the card set to `lookup`, a scan won't add an item.
- **The API problem sensor is on:** Check `last_error`. Shopping Assistant limits outgoing reads to 12 per minute and queues extra requests; a network failure or upstream rate limit can still interrupt a lookup.
- **An expiry sensor is missing:** Enable **Expiry tracking**. The sensor is removed when the option is turned off.
- **Reporting a problem:** Download diagnostics and review them before sharing. Configured contact email, contribution credentials, webhook ID and app UUID are redacted. Report problems in the [issue tracker](https://github.com/swetoast/ha-shopping-assistant/issues).

## License and credits

Shopping Assistant is [MIT licensed](LICENSE) and is not affiliated with OpenFoodFacts. OpenFoodFacts data is covered by the [Open Database License](https://opendatacommons.org/licenses/odbl/1.0/), database contents by the [Database Contents License](https://opendatacommons.org/licenses/dbcl/1.0/), and product images by [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/deed.en). Credit [OpenFoodFacts](https://openfoodfacts.org) if you publish product data.

See the [changelog](CHANGELOG.md) for version history.
