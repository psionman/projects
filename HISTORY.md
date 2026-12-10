# History

## Version 1.0.31 - 10 December 2026
1. Add tags to projects

## Version 1.0.30 - 5 December 2026
1. Fix history save
2. Refresh projects on edit and build

## Version 1.0.29 - 22 November 2026
1. Addstate and config buttons
2. Allow project rename

## Version 1.0.28 - 25 October 2026
1. fix window geometry restore

## Version 1.0.27 - 1 October 2026
1. Add ability to open development environment (codium + devin)

## Version 1.0.26 - 8 September 2026
1. Align with psiutils version 2.0.0

## Version 1.0.25 - 7 September 2026
1. Update buttons access
2. Bind mousewheel to frm_compare
3. Update button text on 'Open'
4. Update text access

## Version 1.0.24 - 31 August 2026
1. Sort projects in tree by name.lower()

## Version 1.0.23 - 27 August 2026
1. Create PARSER_ARGS tuple for module caller
2. Fix builder call bug
3. Add refresh projects button
4. generic justfile
5. Move refresh button to frm_project_usage
6. Use revised psiutils.buttons
7. Fix call build from module_caller

## Version 1.0.22 - 26 August 2026
1. Use ModuleCallerBase from psiutils

## Version 1.0.21 - 26 August 2026
1. Make new script executable
2. Refactor root.py into main.py
3. Change call params to BuildFrame to pass self instead of self.root
4. Refactor module_caller.py for better error handling and validation

## Version 1.0.20 - 25 August 2026
1. Add ability to open project in Dolphin
2. add dev-packages in just file

## Version 1.0.19 - 21 August 2026
1.  Add save history button to frm_build

## Version 1.0.18 - 20 August 2026
1. Only add new version to HISTORY.md if it doesn't already exist

## Version 1.0.17 - 20 August 2026
1. Refactor build.py for separation of concerns

## Version 1.0.16 - 19 August 2026
1. Update History on git apply

## Version 1.0.15 - 19 August 2026
1. Update version and history on build

## Version 1.0.14 - 19 August 2026
1. Update version and history on git apply

## Version 1.0.13 - 29 Jul 2026
1. Replace windsurf with devin

## Version 1.0.12 - 16 Jul 2026
1. Fixed version text property

## Version 1.0.11 - 16 Jul 2026
1. Fixed Search looking in non-text files
2. Introduced tagged buttons
3. rename data_store
4. Move edit IDE colours
5. Collapse home/jeff to ~ on save project
6. refactor get_versions into data_store an key on project.name

## Version 1.0.10 - 16 Jul 2026
1. Add copy toenv and copy to live button to compare
2. Fix bug in reinitialilse diff_buttons

## Version 1.0.9 - 13 Jul 2026
1. Fixed build bugs - pyproject_missing

## Version 1.0.8 - 12 Jul 2026
1. Flag and highlight modified versions in compare dialog
2. Delete .orig files

## Version 1.0.7 - 12 Jul 2026
1. Remove self.config
2. change window_resize parameters

## Version 1.0.6 - 8 Jul 2026
1. Add ability to open project in Dolphin
1. Add diff & copy buttons to compare dialog

## Version 1.0.5 - 7 Jul 2026
1. Convert cached_envs store to list instead of dict
2. Implement modified flag for versions

## Version 1.0.4 - 4 Jul 2026
1. Extract cached environments to separate file
2. Create project deserialize
3. Move project methods into project class

## Version 1.0.3 - 2 Jul 2026
1. Added Desktop directory to config
2. Added desktop file support to frm_main
3. Added desktop file support to frm_project_edit

## Version 1.0.2 - 1 Jul 2026
1. Added scrolling to version list

## Version 1.0.1 - 1 Jul 2026
1. Fixed bug where base_dir was not being saved

## Version 1.0.0 - 30 Jun 2026
1. Added base_dir

## version 0.0.2 - 17 Jun 2026
1. Allow project compare to open windsurf

## version 0.0.1 - 25 Feb 2026
1. Create script if it doesn't exist

## version 0.0.0 - 6 Nov 2025
1. Copy from 'package'
