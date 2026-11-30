# Shared POSIX shell

Portable project shell and instance setup
=========================================

initialize_project_root is independent of both the host operating system and
its project's target operating system. It finds the Git project root and writes
the same LF-only tool/shell launcher, .gitattributes rule, and instance ignore
rules on Windows, Linux, BSD, Unix and macOS. No embedded OS submodule, shell.exe,
icon or native shortcut is required or copied by portable project initialization.

The launcher loads the shared entry point:

    ${OPERATING_SYSTEM_TOOL_FOLDER:-$HOME/code/operating_system/tool}/posix/shell

OPERATING_SYSTEM_TOOL_FOLDER names the shared tool checkout, not its posix
subfolder. PROJECT_ROOT_FOLDER names the project using the environment. These
identifiers replace platform-specific or branding-prefixed shell identifiers;
new code must use descriptive identifiers without a ca2/CA2 qualifier. Existing
project/namespace names and repository URLs retain their externally defined names.

The shared posix/shell is Bash environment glue. It supports Git Bash/MinGW,
MSYS and Cygwin on Windows, and Bash on Linux, BSD, Unix and macOS. Install Bash
where it is not provided by the host. It detects the running host, not the
repository target, to select executable directories. Native tool binaries must
be installed for that host; a portable shell does not make foreign binaries
runnable. Sourcing updates the current shell; executing opens an interactive
Bash. PATH setup is repeatable. The top-level shared shell forwards to posix/shell
for compatibility; new launchers reference posix/shell directly. Neither shell
performs Git pulls, permission enrollment, or native instance generation.

Run from the project checkout, even for a foreign target:

    "$HOME/code/operating_system/tool/bin/initialize_project_root" --root "$PWD"
    source tool/shell

initialize_project_root_instance owns machine-local permission/cache setup and
native artifacts. It does not copy the application_build_helper executable.
After shared permission/cache setup, native generation requires a declared OS
matching the current host. The declaration is the operating_system submodule
URL in .gitmodules, named <os>-operating_system or operating_system-<os>, with an
optional .git suffix. Missing, unknown, or different declarations skip native
artifacts with an explicit message; existing artifacts are not deleted.
A Windows host can therefore use checkout/build tools for a FreeBSD-target
project without generating Windows shortcuts into that project.

For a matching Windows repository, instance setup creates shell.lnk pointing
to the shared bin/launch_shell.exe, using a shared icon when available. This
native launcher is generated with the other bootstrap executables; portable
initialization never copies shell.exe into the project. Native desktop support
on other hosts retains its platform-specific instance implementation; it is
separate from the common portable project initializer.

Validation: portable setup and LF/repeatability tests ran on Windows x64 with a
FreeBSD-target fixture. Bash host-selection checks cover simulated platform
names; actual BSD/Unix/macOS and ReactOS/XP execution remain to be verified.

Run `python tests/test_shell.py` from this directory for the simulated host
matrix. On Windows this uses Git Bash; on Unix it uses the installed Bash.
The native Linux SSH check was attempted but the test host connection timed out;
no native Linux execution result is claimed for this change.

For SSH Git origins, posix/shell reuses an existing shared bin/defer_ssh_agent
environment helper when present. It does not replace explicit SSH settings.
