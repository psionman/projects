# forms/frm_object_edit.py
"""TagEditFrame for <application>."""

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

from psiutils.constants import PAD, Mode, Status, WidgetState
from psiutils.menus import Menu, MenuItem
from psiutils.utilities import restore_geometry, window_resize

from projects.buttons import ButtonFrame, IconButton
from projects.data_store import Tag, save_tags
from projects.data_store import store as data_store
from projects.state import state

FRAME_TITLE = "Tag edit"


@dataclass
class ChangeRecord:
    name: str
    object_value: any
    new_value: any


@dataclass
class TagRecord:
    key: str
    foreground: str
    background: str


class TagEditFrame:
    def __init__(
        self, parent, mode: int, key: str = "", tag_to_edit: any = None
    ) -> None:
        self.root = tk.Toplevel(parent.root)
        self.mode = mode
        self.status = Status.NULL
        self.tags = data_store.tags

        if tag_to_edit:
            name = key
            foreground = tag_to_edit.foreground
            background = tag_to_edit.background
        else:
            name = ""
            foreground = ""
            background = ""

        self.tag = TagRecord(name, foreground, background)
        # tk variables
        self.tag_key = tk.StringVar(value=name)
        self.foreground = tk.StringVar(value=foreground)
        self.background = tk.StringVar(value=background)

        # Trace
        self.foreground.trace_add("write", self._check_value_changed)
        self.background.trace_add("write", self._check_value_changed)
        self.show()

    def show(self) -> None:
        root = self.root
        restore_geometry(root, state, __file__)
        root.title(FRAME_TITLE)
        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)
        main_frame = self._main_frame(root)
        main_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=PAD, pady=PAD)
        self.button_frame = self._button_frame(root)
        self.button_frame.grid(
            row=8, column=0, columnspan=9, sticky=tk.EW, padx=PAD, pady=PAD
        )
        sizegrip = ttk.Sizegrip(root)
        sizegrip.grid(sticky=tk.SE)
        self.context_menu = self._context_menu()
        root.bind("<Control-x>", self._dismiss)
        root.bind("<Control-s>", self._save)
        root.bind(
            "<Configure>",
            lambda event, arg=None: window_resize(root, __file__, state),
        )

    def _main_frame(self, master: tk.Frame) -> ttk.Frame:
        frame = ttk.Frame(master)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        edit_frame = self._edit_frame(frame)
        edit_frame.grid(row=0, column=0, sticky=tk.NSEW)
        return frame

    def _edit_frame(self, master: tk.Frame) -> ttk.Frame:
        frame = ttk.Frame(master)
        frame.columnconfigure(1, weight=1)
        key_field_state = (
            WidgetState.NORMAL
            if self.mode == Mode.NEW
            else WidgetState.READONLY
        )
        row = 0
        label = ttk.Label(frame, text="Tag name")
        label.grid(row=row, column=0, sticky=tk.E, pady=PAD)
        entry = ttk.Entry(
            frame, textvariable=self.tag_key, state=key_field_state
        )
        entry.grid(row=row, column=1, sticky=tk.EW, padx=PAD)
        if key_field_state == WidgetState.NORMAL:
            entry.focus_set()

        row += 1
        label = ttk.Label(frame, text="Foreground")
        label.grid(row=row, column=0, sticky=tk.E, pady=PAD)
        entry = ttk.Entry(
            frame,
            textvariable=self.foreground,
        )
        entry.grid(row=row, column=1, sticky=tk.EW, padx=PAD)
        if key_field_state == WidgetState.READONLY:
            entry.focus_set()

        row += 1
        label = ttk.Label(frame, text="Background")
        label.grid(row=row, column=0, sticky=tk.E, pady=PAD)
        entry = ttk.Entry(
            frame,
            textvariable=self.background,
        )
        entry.grid(row=row, column=1, sticky=tk.EW, padx=PAD)

        return frame

    def _button_frame(self, master: tk.Frame) -> tk.Frame:
        frame = ButtonFrame(master, tk.HORIZONTAL)
        frame.buttons = self._frame_buttons(frame)
        frame.enable(False)
        return frame

    def _frame_buttons(self, frame: ButtonFrame) -> list[IconButton]:
        return [
            frame.icon_button("save", self._save, True),
            frame.icon_button("cancel", self._dismiss),
        ]

    def _show_context_menu(self, event) -> None:
        self.context_menu.tk_popup(event.x_root, event.y_root)

        ...  # either

        selected_item = self.tree.identify_row(event.y)
        self.tree.selection_set(selected_item)

        ...  # or

        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(self.listbox.nearest(event.y))
        self._project_selected(event)

    def _context_menu(self) -> tk.Menu:
        menu_items = [
            MenuItem(txt.NEW, self._new, dimmable=True),
        ]
        context_menu = Menu(self.root, menu_items)
        context_menu.enable(False)
        return context_menu

    def _check_value_changed(self, *args) -> None:
        enable = len(self._record_changes()) > 0
        self.button_frame.enable(enable)

    def _record_changes(self) -> dict:
        changes = {}
        test_changes = [
            ChangeRecord("key", self.tag.key, self.tag_key),
            ChangeRecord("foreground", self.tag.foreground, self.foreground),
            ChangeRecord("background", self.tag.background, self.background),
        ]
        for test in test_changes:
            result = self._test_change(test.object_value, test.new_value)
            if result:
                changes[test.name] = result
        return changes

    def _test_change(self, object_value: any, textvariable: any) -> any | None:
        if object_value != textvariable.get():
            return (
                object_value,
                textvariable,
            )
        return None

    def _save(self, *args) -> None:
        tag = Tag(self.foreground.get(), self.background.get())  # dataclass
        self.tags[self.tag_key.get()] = tag
        save_tags(self.tags)
        self.root.destroy()

    def _dismiss(self, *args) -> None:
        self.root.destroy()
