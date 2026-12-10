# forms/frm_tags.py
"""TagFrame for projects."""

import tkinter as tk
from tkinter import messagebox, ttk

from psiutils.constants import PAD, Mode
from psiutils.menus import Menu, MenuItem
from psiutils.treeview import ColumnDefn, Treeview
from psiutils.utilities import restore_geometry, window_resize
from psiutils.widgets import ScrollingCanvas

from projects.buttons import ButtonFrame
from projects.data_store import save_tags
from projects.data_store import store as data_store
from projects.forms.frm_tag_edit import TagEditFrame
from projects.state import state
from projects.text import Text

txt = Text()

FRAME_TITLE = "Tags for projects"
TREE_COLUMNS = (
    ColumnDefn("name", "Name", 150),
    ColumnDefn("foregound", "Foreground", 200),
    ColumnDefn("background", "Background", 200),
)


class TagsFrame:
    def __init__(self, parent: tk.Tk) -> None:
        self.root = tk.Toplevel(parent.root)

        self.tags = data_store.tags
        self.selected_item = None
        self.selected_values = None

        # tk variables

        self.context_menu = self._context_menu()

        self.show()
        self._populate_tree()

    def show(self):
        root = self.root
        restore_geometry(root, state, __file__)
        root.title(FRAME_TITLE)

        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)
        main_frame = self._main_frame(root)
        main_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=PAD, pady=PAD)
        self.button_frame = self._button_frame(root)
        self.button_frame.grid(
            row=0, column=1, sticky=tk.NS, padx=PAD, pady=PAD
        )
        sizegrip = ttk.Sizegrip(root)
        sizegrip.grid(column=1, sticky=tk.SE)
        root.bind("<Control-x>", self._dismiss)
        root.bind("<Control-o>", self._process)
        root.bind(
            "<Configure>",
            lambda event, arg=None: window_resize(root, __file__, state),
        )

    def _main_frame(self, master: tk.Frame) -> ttk.Frame:
        frame = ttk.Frame(master)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.tags_frame = ScrollingCanvas(
            frame,
            relief=tk.SUNKEN,
            borderwidth=2,
        )

        self.tree = self._get_tree(frame)
        self.tree.grid(row=0, column=0, sticky=tk.NSEW, padx=PAD)

        v_scroll = tk.Scrollbar(
            frame, orient=tk.VERTICAL, command=self.tree.yview
        )
        v_scroll.grid(row=0, column=1, sticky=tk.NS)
        self.tree.configure(yscrollcommand=v_scroll.set)
        return frame

    def _tree_frame(self, master: tk.Frame) -> ttk.Treeview:
        """Return  a tree widget."""
        tree = Treeview(
            master,
            column_defs=TREE_COLUMNS,
            selectmode="browse",
            show="headings",
        )
        tree.bind("<<TreeviewSelect>>", self._tree_clicked)
        tree.bind("<Button-3>", self._show_context_menu)
        return tree

    def _button_frame(self, master: tk.Frame) -> tk.Frame:
        frame = ButtonFrame(master, tk.VERTICAL)
        frame.buttons = [
            frame.icon_button("new", self._new),
            frame.icon_button("edit", self._edit, True),
            frame.icon_button("delete", self._delete, True),
            frame.icon_button("exit", self._dismiss),
        ]
        frame.disable()
        return frame

    def _get_tree(self, master: tk.Frame) -> Treeview:
        """Return  a tree widget for events."""
        tree = Treeview(
            master,
            column_defs=TREE_COLUMNS,
            selectmode="browse",
            height=15,
            show="headings",
            tags=self.tags,
        )
        tree.bind("<<TreeviewSelect>>", self._tree_clicked)
        tree.bind("<Button-3>", self._show_context_menu)
        return tree

    def _populate_tree(self) -> None:
        values, tags = self._get_values_for_tree()
        self.tree.populate(values, tags)
        # self._set_selection()

    def _get_values_for_tree(self) -> list[tuple]:
        values = []
        tags = []
        for key, my_data_item in self.tags.items():
            values.append(
                (
                    key,
                    my_data_item.foreground,
                    my_data_item.background,
                )
            )
            tags.append(key)
        return values, tags

    def _process(self, *args) -> None:
        pass

    def _tree_clicked(self, *args) -> None:
        self.selected_item = self.tree.selection()
        if not self.selected_item:
            self.selected_values = None
            self._enable_relevant_items(False)
            return
        self.selected_values = self.tree.item(self.selected_item[0])["values"]
        self._enable_relevant_items(True)

    def _enable_relevant_items(self, enable: bool = True) -> None:
        self.button_frame.enable() if enable else self.button_frame.disable()
        self.context_menu.enable() if enable else self.context_menu.disable()

    def _show_context_menu(self, event) -> None:
        self.context_menu.tk_popup(event.x_root, event.y_root)
        selected_item = self.tree.identify_row(event.y)
        self.tree.selection_set(selected_item)

    def _context_menu(self) -> tk.Menu:
        menu_items = [
            MenuItem(txt.NEW, self._new),
            MenuItem(txt.EDIT, self._edit, dimmable=True),
            MenuItem(txt.DELETE, self._delete, dimmable=True),
        ]
        context_menu = Menu(self.root, menu_items)
        context_menu.enable(False)
        return context_menu

    def _new(self, *args) -> None:
        dlg = TagEditFrame(self, mode=Mode.NEW)
        dlg.root.transient(self.root)
        self.root.wait_window(dlg.root)

    def _edit(self, *args) -> None:
        dlg = TagEditFrame(
            self,
            mode=Mode.EDIT,
            key=self.selected_values[0],
            tag_to_edit=self.tags.get(self.selected_values[0]),
        )
        dlg.root.transient(self.root)
        self.root.wait_window(dlg.root)

    def _delete(self, *args) -> None:
        dlg = messagebox.askokcancel(
            "Delete",
            f"Do you wish to delete {self.selected_values[0]}?",
            parent=self.root,
        )
        if not dlg:
            return
        self.tags.pop(self.selected_values[0])
        save_tags(self.tags)
        self._populate_tree()

    def _dismiss(self, *args) -> None:
        self.root.destroy()
