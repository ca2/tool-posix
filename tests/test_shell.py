"""Run with python tests/test_shell.py; host names are simulated under Bash."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BASH = shutil.which("bash")
if not BASH and os.name == "nt":
    candidate = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
    if candidate.is_file():
        BASH = str(candidate)


@unittest.skipUnless(BASH, "Bash is required")
class ShellTests(unittest.TestCase):
    def test_host_selection_and_repeatable_path(self):
        shell = Path(__file__).resolve().parents[1] / "shell"
        hosts = [("MINGW64_NT-10.0", "x86_64", "AMD64", "x64"),
                 ("MSYS_NT-10.0", "x86", "ARM64", "arm64"),
                 ("Linux", "x86_64", "", "x86_64"),
                 ("FreeBSD", "amd64", "", "amd64"),
                 ("OpenBSD", "amd64", "", "amd64"),
                 ("NetBSD", "aarch64", "", "aarch64"),
                 ("Darwin", "arm64", "", "arm64"),
                 ("SunOS", "sparc", "", "sparc")]
        with tempfile.TemporaryDirectory(prefix="shared shell with spaces ") as directory:
            root = Path(directory)
            (root / "posix").mkdir()
            (root / "bin").mkdir()
            (root / "posix/shell").write_bytes(shell.read_bytes())
            checkout = root / "bin/checkout"
            checkout.write_bytes(b"#!/bin/sh\nexit 0\n")
            checkout.chmod(0o755)
            command = r'''
uname() { case "$1" in -s) printf '%s\n' "$TEST_HOST";; -m) printf '%s\n' "$TEST_MACHINE";; esac; }
export PROCESSOR_ARCHITEW6432="$TEST_NATIVE"
. "$1" || exit
initial=$PATH
. "$1" || exit
test "$initial" = "$PATH" || exit 21
case "$PATH" in */bin:*/bin/"$EXPECTED_ARCH":*/posix/bin:*) ;; *) exit 22;; esac
command -v checkout >/dev/null
'''
            for host, machine, native, expected in hosts:
                with self.subTest(host=host):
                    if host.startswith(("MINGW", "MSYS")) and os.name != "nt":
                        continue  # Windows path conversion requires the real MSYS cygpath.
                    env = dict(os.environ, OPERATING_SYSTEM_TOOL_FOLDER=root.as_posix(),
                               TEST_HOST=host, TEST_MACHINE=machine, TEST_NATIVE=native,
                               EXPECTED_ARCH=expected)
                    result = subprocess.run([BASH, "--noprofile", "--norc", "-c", command,
                                             "test", (root / "posix/shell").as_posix()],
                                            env=env, capture_output=True, text=True, timeout=15)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
