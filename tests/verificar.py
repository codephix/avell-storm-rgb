"""Verificação de compatibilidade sem ler a DMI real ou carregar um driver."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import compat as m


def inspect(board="STORM 350", kernel=m.KERNEL, secure=False, other=False):
    data = {**m.EXPECTED, "board_name": board}

    def exists(f):
        return other and str(f) == "/sys/module/uniwill_wmi"

    with patch.object(m.platform, "machine", return_value="x86_64"), patch.object(
        m.os, "uname", return_value=SimpleNamespace(release=kernel)
    ), patch.object(Path, "exists", exists), patch.object(
        Path, "is_dir", return_value=True
    ), patch.object(
        Path, "is_symlink", return_value=False
    ), patch.object(
        Path, "read_text", lambda p: data[p.name]
    ), patch.object(
        Path, "read_bytes", return_value=bytes([7, 0, 0, 0, int(secure)])
    ):
        return m.problems()


assert not inspect()
assert inspect("STORM 560")
assert inspect(kernel="outro")
assert inspect(secure=True)
assert inspect(other=True)
print("Compatibilidade e recusas simuladas OK")
