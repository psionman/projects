"""MainFrame for project management."""

import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any

from psiutils.buttons import IconButton
from psiutils.constants import PAD, PADL, Status
from psiutils.menus import Menu, MenuItem
from psiutils.treeview import ColumnDefn, Treeview
from psiutils.utilities import restore_geometry, window_resize

from projects.buttons import ButtonFrame
from projects.common import build_project
from projects.config import config
from projects.constants import BUTTON_ICON_PATH
from projects.data_store import store as data_store
from projects.forms.frm_project_edit import ProjectEditFrame
from projects.forms.frm_project_usage import ProjectVersionsFrame
from projects.forms.frm_search import SearchFrame
from projects.main_menu import MainMenu
from projects.project import Project
from projects.state import state
from projects.text import Text
from projects.utilities import call_process, open_dolphin, open_in_kate

txt = Text()

FRAME_TITLE = "Project management"

TREE_COLUMNS = (
    ColumnDefn("project_name", "Project", 200),
    ColumnDefn("version", "Version", 80, tk.CENTER),
    ColumnDefn("main", "Description", 400),
)


@dataclass
class Command:
    name: str
    callback: callable = None
    dimmable: bool = False
    text: str = ""
    tag: str = ""
    icon_path: str = ""


class AppFrame:
    """
    MainFrame for project management.

    Explanation:
        Represents the main frame for comparing packages.
        It provides functionality to interact with projects,
        display project information, and perform various actions
        like building projects or editing project details.
    """

    def __init__(self, root):
        self.root = root

        self.commands = [
            Command("edit", self._edit_project, True, text=txt.EDIT),
            Command(
                "build", self._build_project, True, tag="build", text=txt.BUILD
            ),
            Command(
                "open-file-manager",
                self._open_dolphin,
                True,
                text="File manager",
            ),
            Command("dev", self._open_development, True, text="Development"),
            Command("devin", self._open_devin, True, text="Devin"),
            Command("open-terminal", self._konsole, text="Terminal"),
            Command(
                "open-document",
                self._open_config,
                text="Open config",
                dimmable=True,
                tag="open_config",
            ),
            Command(
                "open-document",
                self._open_state,
                text="Open state",
                dimmable=True,
                tag="open_state",
            ),
            Command(
                "open-document",
                self._open_log,
                text="Open log",
                dimmable=True,
                tag="open_log",
            ),
            Command(
                txt.RUN_SCRIPT,
                self._run_script,
                tag="run_script",
                icon_path=BUTTON_ICON_PATH,
                text=txt.RUN_SCRIPT,
            ),
            Command(
                "compare",
                self._compare_project,
                True,
                tag="compare",
                text=txt.COMPARE,
            ),
            Command("git_push", self._git_push, True, text="Git push"),
            Command(
                "windows_build",
                self._build_for_windows,
                True,
                tag="windows_build",
                text="Windows build",
            ),
            Command("delete", self._delete_project, True, text=txt.DELETE),
            Command("refresh", self._refresh_projects),
        ]

        self.projects = data_store.projects
        self.tags = data_store.tags
        data_store.subscribe(self._populate_tree)
        self.project = Project()
        if config.last_project in self.projects:
            self.project = self.projects[config.last_project]

        self.tree = None
        self.build_button = None
        self.compare_button = None
        self.run_script_button = None
        self.windows_build_button = None

        self.build_menu_item = None
        self.compare_menu_item = None
        self.run_script_menu_item = None
        self.windows_build_menu_item = None

        self._show()
        self._populate_tree()

    def _show(self):
        root = self.root
        restore_geometry(root, state, __file__)
        root.title(FRAME_TITLE)

        main_menu = MainMenu(self)
        main_menu.create()

        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)

        main_frame = self._main_frame(root)
        main_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=PAD, pady=PAD)

        self.button_frame = self._button_frame(root)
        self.button_frame.grid(
            row=0, column=1, rowspan=9, sticky=tk.NS, padx=PAD, pady=PAD
        )

        self.context_menu = self._context_menu()

        sizegrip = ttk.Sizegrip(root)
        sizegrip.grid(column=1, sticky=tk.SE)

        root.update_idletasks()
        root.bind("<Control-x>", self._dismiss)
        root.bind(
            "<Configure>",
            lambda event, arg=None: window_resize(root, __file__, state),
        )

    def _main_frame(self, master: tk.Frame) -> ttk.Frame:
        frame = ttk.Frame(master)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.tree = self._get_tree(frame)
        self.tree.grid(row=0, column=0, sticky=tk.NSEW, padx=PADL)

        v_scroll = tk.Scrollbar(
            frame, orient=tk.VERTICAL, command=self.tree.yview
        )
        v_scroll.grid(row=0, column=1, sticky=tk.NS)
        self.tree.configure(yscrollcommand=v_scroll.set)

        return frame

    def _button_frame(self, master: tk.Frame) -> tk.Frame:
        frame = ButtonFrame(master, tk.VERTICAL)
        frame.buttons = self._frame_buttons(frame)

        self.build_button = frame.get_button("build")
        self.git_push_button = frame.get_button("git_push")
        self.compare_button = frame.get_button("compare")
        self.run_script_button = frame.get_button("run_script")
        self.windows_build_button = frame.get_button("windows_build")
        frame.enable(False)
        return frame

    def _frame_buttons(self, frame: ButtonFrame) -> list[IconButton]:
        buttons = [
            frame.icon_button(
                command.name,
                command.callback,
                command.dimmable,
                tag=command.tag,
                text=command.text,
            )
            for command in self.commands
        ]
        buttons.append(
            frame.icon_button("cancel", self._dismiss, icon_colour="red")
        )
        return buttons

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
        self._set_selection()

    def _get_values_for_tree(self) -> tuple[list[tuple], list[str]]:
        projects = {
            key: self.projects[key]
            for key in sorted(self.projects.keys(), key=lambda k: k.lower())
        }
        tags = []
        values = []
        for project in projects.values():
            values.append((project.name, project.version, project.description))
            tags.append(project.tag)
        return values, tags

    def _set_selection(self) -> None:
        self.tree.select_item(0, self.project.name)

    def _tree_clicked(self, *args) -> None:
        if not (values := self.tree.item(self.tree.selection())["values"]):
            return

        self.project = self.projects[values[0]]
        self._enable_relevant_items()

        config.update("last_project", values[0])
        config.save()

    def _enable_relevant_items(self) -> None:
        self.button_frame.enable()
        self.context_menu.enable()

        self._enable_script_items()
        self._enable_windows_items()

        if not self.project.pypi:
            self._disable_non_pypi_buttons()

        if not self.project.config_path.exists():
            self.button_frame.get_button("open_config").disable()
            self.context_menu.get_menu_item("open_config").disable()
        if not self.project.state_path.exists():
            self.button_frame.get_button("open_state").disable()
            self.context_menu.get_menu_item("open_state").disable()
        if not self.project.log_path.exists():
            self.button_frame.get_button("open_log").disable()
            self.context_menu.get_menu_item("open_log").disable()

    def _enable_script_items(self) -> None:
        enable = bool(self.project.script)
        self.run_script_button.enable(enable)
        self.run_script_menu_item.enable(enable)

    def _enable_windows_items(self) -> None:
        enable = bool(self.project.build_for_windows)
        self.windows_build_button.enable(enable)
        self.windows_build_menu_item.enable(enable)

    def _disable_non_pypi_buttons(self) -> None:
        self.compare_button.disable()
        self.build_menu_item.disable()
        self.compare_menu_item.disable()
        git_dir = Path(self.project.base_dir, ".git")
        if not git_dir.exists():
            self.git_push_button.disable()
            self.git_push_menu_item.disable()

    def _show_context_menu(self, event) -> None:
        self.context_menu.tk_popup(event.x_root, event.y_root)
        selected_item = self.tree.identify_row(event.y)
        self.tree.selection_set(selected_item)

    def _context_menu(self) -> tk.Menu:
        menu_items = [
            MenuItem(
                command.text,
                command.callback,
                dimmable=command.dimmable,
                tag=command.tag,
            )
            for command in self.commands
        ]
        menu = Menu(self.root, menu_items)
        self.build_menu_item = menu.get_menu_item("build")
        self.compare_menu_item = menu.get_menu_item("compare")
        self.run_script_menu_item = menu.get_menu_item("run_script")
        self.windows_build_menu_item = menu.get_menu_item("windows_build")
        menu.enable(False)
        return menu

    def _new_project(self, *args) -> None:
        dlg = ProjectEditFrame(self, txt.NEW)
        self.root.wait_window(dlg.root)
        self.update_projects(dlg)

    def _edit_project(self, *args) -> None:
        dlg = ProjectEditFrame(self, txt.EDIT, self.project)
        self.root.wait_window(dlg.root)
        self.update_projects(dlg)
        self._refresh_projects()

    def _build_project(self, *args) -> None:
        # TODO why is this different from _edit_project?
        build_project(self, self.project)
        self._refresh_projects()

    def _compare_project(self, refresh: bool = False) -> None:
        dlg = ProjectVersionsFrame(self, self.project, refresh)
        self.root.wait_window(dlg.root)
        self.update_projects(dlg)

    def _delete_project(self, *args) -> None:
        dlg = messagebox.askyesno(
            "Delete project",
            f"Are you sure you want to delete {self.project.name}?",
            parent=self.root,
        )
        if dlg is False:
            return
        del self.projects[self.project.name]
        self._save_projects()

    def update_projects(self, dlg: ttk.Frame) -> None:
        if dlg.status != Status.UPDATED:
            return
        self.projects[dlg.project.name] = dlg.project
        self._save_projects()

    def _save_projects(self) -> None:
        result = data_store.save_projects(self.projects)
        if result == Status.ERROR:
            messagebox.showerror("Save", "Save failed", parent=self.root)
            return
        self._populate_tree()

    def _open_dolphin(self, *args) -> None:
        open_dolphin(self.project.base_dir)

    def _open_code(self, *args) -> None:
        try:
            return call_process(["codium", "-n", self.project.base_dir])
        except FileNotFoundError:
            messagebox.showerror("", "codium not found.")

    def _open_development(self, *args) -> None:
        self._konsole()
        self._open_devin()

    def _open_devin(self, *args) -> None:
        try:
            return call_process(["devin-desktop-next", self.project.base_dir])
        except FileNotFoundError:
            messagebox.showerror("", "devin-desktop-next not found.")

    def _git_push(self, *args) -> None:
        build_project(self.root, self.project, git_commit=True)

    def _konsole(self, *args) -> None:
        return call_process(["konsole", "--workdir", self.project.base_dir])

    def _run_script(self, *args) -> Any:
        return call_process([self.project.script])

    def _build_for_windows(self) -> None:
        return call_process(
            ["windows-converter", "project", self.project.name]
        )

    def _search_for_content(self, *args):
        dlg = SearchFrame(self)
        self.root.wait_window(dlg.root)

    def _refresh_projects(self, *args) -> None:
        projects = data_store.get_projects()
        data_store.load(projects)
        self._populate_tree()

    def _open_config(self, *args) -> None:
        open_in_kate(str(self.project.config_path))

    def _open_state(self, *args) -> None:
        open_in_kate(str(self.project.state_path))

    def _open_log(self, *args) -> None:
        open_in_kate(str(self.project.log_path))

    def _dismiss(self, *args) -> None:
        self.root.destroy()
