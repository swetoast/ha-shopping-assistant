"""The Shopping Assistant list as a to-do list (To-do panel, Assist, todo.* actions).

The list has no "done" state: ticking an item off means it was bought, so it is removed,
the same as remove_from_shopping_list. A quantity shows as "2 × Milk" and is read back
from the text when an item is edited.
"""
from __future__ import annotations

import re

from homeassistant.components.todo import TodoItem, TodoItemStatus, TodoListEntity, TodoListEntityFeature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ShoppingAssistantConfigEntry
from .entity import ShoppingAssistantEntity

PARALLEL_UPDATES = 1
QUANTITY = re.compile(r"^\s*(\S+)\s*[×x]\s+(.+?)\s*$")


async def async_setup_entry(hass: HomeAssistant, entry: ShoppingAssistantConfigEntry,
                            async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([ShoppingTodoList(entry.runtime_data)])


def _split(summary: str) -> tuple[str, str | None]:
    if match := QUANTITY.match(summary):
        return match.group(2), match.group(1)
    return summary.strip(), None


class ShoppingTodoList(ShoppingAssistantEntity, TodoListEntity):
    _attr_supported_features = (TodoListEntityFeature.CREATE_TODO_ITEM | TodoListEntityFeature.UPDATE_TODO_ITEM
                                | TodoListEntityFeature.DELETE_TODO_ITEM | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM)

    def __init__(self, assistant) -> None:
        super().__init__(assistant, "shopping_list_todo", "shopping_list_todo")

    @property
    def _shopping(self):
        return self._assistant.shopping

    @property
    def todo_items(self) -> list[TodoItem]:
        items = []
        for item in self._shopping.items.values():
            name = self._assistant.describe(item).get("name") or item.name
            summary = f"{item.quantity} × {name}" if item.quantity else name
            items.append(TodoItem(summary=summary, uid=item.id, status=TodoItemStatus.NEEDS_ACTION, description=item.note))
        return items

    async def async_create_todo_item(self, item: TodoItem) -> None:
        name, quantity = _split(item.summary or "")
        if name:
            self._shopping.add(name, quantity=quantity, note=item.description or None)

    async def async_update_todo_item(self, item: TodoItem) -> None:
        listed = self._shopping.find(item_id=item.uid)
        if listed is None:
            return
        if item.status == TodoItemStatus.COMPLETED:
            self._shopping.remove([listed])          # bought
            return
        values: dict = {"note": item.description or ""}
        if item.summary is not None:
            name, quantity = _split(item.summary)
            values |= {"quantity": quantity or ""}
            if not listed.ean:                       # a scanned product keeps its product name
                values["name"] = name
        self._shopping.update(listed, values)

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        self._shopping.remove([i for uid in uids if (i := self._shopping.find(item_id=uid)) is not None])
