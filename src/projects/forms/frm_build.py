# forms/frm_build.py
import os
import tkinter as tk
from tkinter import messagebox, ttk

from psiutils.buttons import IconButton
from psiutils.constants import PAD, Status, WidgetState
from psiutils.utilities import restore_geometry, window_resize
from psiutils.widgets import WaitCursor, clickable_widget

from projects import logger
from projects.build import BuildData, update_module
from projects.buttons import ButtonFrame
from projects.config import config
from projects.state import state
from projects.text import Text

txt = Text()

FRAME_TITLE = "Build package"


class BuildFrame:
    def __init__(self, parent, project, git_commit: bool) -> None:
        self.root = tk.Toplevel(parent.root)
        self.project = project
        self.git_commit = git_commit

        # tk variables
        self.project_name = tk.StringVar(value=project.name)
        self.current_version = tk.StringVar(value=project.version)
        self.new_version = tk.StringVar(value=project.next_version())
        self.history = tk.StringVar(value=project.new_history)
        self.delete_build = tk.IntVar(value=1)
        self.status = tk.StringVar()
        self.test_build = tk.BooleanVar(value=False)
        self.sync_repository = tk.BooleanVar(value=True)
        self.commit_text = tk.StringVar(
            value=f"Version : {project.next_version()}"
        )

        if os.getcwd() != self.project.source_dir:
            self.status.set(txt.NOT_IN_PROJECT_DIR)

        self.button_frame = None
        self.history_text = None

        self._show()

    def _show(self) -> None:
        root = self.root
        restore_geometry(root, state, __file__, default="500x600")
        if self.git_commit:
            root.title("Git apply")
        else:
            root.title(FRAME_TITLE)

        root.rowconfigure(1, weight=1)
        root.columnconfigure(0, weight=1)

        main_frame = self._main_frame(root)
        main_frame.grid(row=1, column=0, sticky=tk.NSEW)

        self.button_frame = self._button_frame(root)
        self.button_frame.grid(
            row=9, column=0, sticky=tk.EW, padx=PAD, pady=PAD
        )

        sizegrip = ttk.Sizegrip(root)
        sizegrip.grid(row=99, column=2, sticky=tk.SE)

        if config.last_project:
            self.button_frame.enable()

        root.update_idletasks()
        root.bind(
            "<Configure>",
            lambda event, arg=None: window_resize(root, __file__, state),
        )

    def _main_frame(self, container: tk.Frame) -> tk.Frame:
        frame = ttk.Frame(container)
        frame.columnconfigure(3, weight=1)

        row = 0
        label = ttk.Label(frame, text="Project")
        label.grid(row=row, column=0, sticky=tk.E, padx=PAD)

        entry = ttk.Entry(
            frame, textvariable=self.project_name, state=WidgetState.READONLY
        )
        entry.grid(row=row, column=1, sticky=tk.W, padx=PAD, pady=PAD)
        clickable_widget(entry)

        row += 1
        label = ttk.Label(frame, text="Current version")
        label.grid(row=row, column=0, sticky=tk.E, padx=PAD)
        entry = ttk.Entry(
            frame,
            textvariable=self.current_version,
            state=WidgetState.READONLY,
        )
        entry.grid(row=row, column=1, sticky=tk.W, padx=PAD, pady=PAD)

        label = ttk.Label(frame, text="New version")
        label.grid(row=row, column=2, sticky=tk.W, padx=PAD)
        entry = ttk.Entry(frame, textvariable=self.new_version)
        entry.grid(row=row, column=3, sticky=tk.W, padx=PAD, pady=PAD)

        if not self.git_commit:
            row += 1
            checkbutton = tk.Checkbutton(
                frame,
                text='Delete all "build" files',
                variable=self.delete_build,
            )
            checkbutton.grid(row=row, column=0, sticky=tk.W)

            check_button = tk.Checkbutton(
                frame, text="Test build", variable=self.test_build
            )
            check_button.grid(row=row, column=1, sticky=tk.W)

            row += 1
            commit_frame = self._commit_frame(frame)
            commit_frame.grid(row=row, column=0, columnspan=4, sticky=tk.EW)

        row += 1
        frame.rowconfigure(row, weight=1)
        self.history_text = tk.Text(frame)
        self.history_text.insert("1.0", self.history.get())
        self.history_text.grid(
            row=row,
            column=0,
            columnspan=4,
            sticky=tk.NSEW,
            padx=(PAD, 0),
            pady=PAD,
        )

        return frame

    def _commit_frame(self, container: tk.Frame) -> tk.Frame:
        frame = ttk.Frame(container)
        frame.columnconfigure(2, weight=1)

        row = 0
        column = 0
        if not self.git_commit:
            checkbutton = tk.Checkbutton(
                frame, text="Sync repository", variable=self.sync_repository
            )
            checkbutton.grid(row=row, column=column, sticky=tk.W)
            column += 1

        label = ttk.Label(frame, text="Commit text")
        label.grid(row=row, column=column, sticky=tk.W, padx=PAD, pady=PAD)
        column += 1

        entry = ttk.Entry(frame, textvariable=self.commit_text)
        entry.grid(row=row, column=column, columnspan=3, sticky=tk.EW)

        return frame

    def _button_frame(self, master: tk.Frame) -> tk.Frame:
        """Create button row."""
        frame = ButtonFrame(master, tk.HORIZONTAL)
        frame.buttons = self._frame_buttons(frame)
        frame.enable(False)
        return frame

    def _frame_buttons(self, frame: ButtonFrame) -> list[IconButton]:
        if self.git_commit:
            self.build_button = frame.icon_button(
                "git-apply", self._git_apply, True
            )
        else:
            self.build_button = frame.icon_button("build", self._build, False)
        return [
            self.build_button,
            frame.icon_button("save", self._save_history),
            frame.icon_button("cancel", self._dismiss),
        ]

    def _build(self, *args) -> None:
        with WaitCursor(self.root):
            response = self._build_project()
        if response == Status.SUCCESS:
            self._build_success()
        else:
            self._build_failure()
        self._dismiss()

    def _git_apply(self, *args) -> None:
        with WaitCursor(self.root):
            response = self._build_project()
        if response == Status.SUCCESS:
            self._build_success()
        else:
            self._build_failure()
        self._dismiss()

    def _build_project(self) -> None:
        build_data = BuildData(
            self.project,
            self.delete_build.get(),
            self.new_version.get(),
            self.current_version.get(),
            self.history_text.get("1.0", "end"),
            self.project.history,
            self.test_build.get(),
            self.sync_repository.get(),
            self.commit_text.get(),
            self.git_commit,
        )
        return update_module(build_data)

    def _build_success(self) -> None:
        messagebox.showinfo(
            "Module update", "Module updated", parent=self.root
        )

    def _build_failure(self) -> None:
        logger.warning(
            "Build process error",
            project=self.project.name,
        )
        messagebox.showerror(
            "Module update", "Module not updated", parent=self.root
        )

    def _save_history(self, *args):
        """Save the history to the project."""
        self.project.save_history(self.history_text.get("1.0", "end"))

    def _dismiss(self):
        self.root.destroy()
