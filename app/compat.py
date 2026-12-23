# SPDX-License-Identifier: GPL-2.0-only
"""A inspeção não carrega módulos, lê cores ou escreve no controlador."""

import os
import platform
from pathlib import Path

KERNEL = "7.0.0-48-generic"
MODULE = "avell_storm_rgb"
DEVICE = Path("/sys/devices/platform/INOU0000:00")
NODE = DEVICE / "avell_rgb"
DMI = Path("/sys/class/dmi/id")
EXPECTED = {
    "sys_vendor": "Avell",
    "board_name": "STORM 350",
    "product_sku": "NB003810",
    "bios_version": "N.1.04Ave01",
}
CONFLICTS = ("uniwill_laptop", "uniwill_wmi", "tuxedo_keyboard")
HELPER = Path("/usr/lib/avell-storm-rgb/ativar")
BINARY = HELPER.with_name(MODULE + ".ko")


def problems():
    errors = []
    if platform.machine() != "x86_64":
        errors.append("É necessário um sistema x86-64.")
    if os.uname().release != KERNEL:
        errors.append(f"Kernel esperado {KERNEL}. Atual {os.uname().release}.")
    for field, expected in EXPECTED.items():
        try:
            value = (DMI / field).read_text().strip()
        except OSError:
            value = None
        if value != expected:
            errors.append(
                f"Identificação incompatível em {field}. Esperado {expected}."
            )
    if not DEVICE.is_dir():
        errors.append("Interface ACPI INOU0000:00 ausente.")
    for name in CONFLICTS:
        if (Path("/sys/module") / name).exists():
            errors.append(f"O driver {name} já está ativo.")
    owner = DEVICE / "driver"
    loaded = (Path("/sys/module") / MODULE).exists()
    if owner.is_symlink() and owner.resolve().name != MODULE:
        errors.append("A interface ACPI já está em uso por outro driver.")
    if loaded and not (
        NODE.is_file() and owner.is_symlink() and owner.resolve().name == MODULE
    ):
        errors.append("Módulo carregado sem acesso confirmado ao RGB.")
    if not loaded and NODE.exists():
        errors.append("Controle RGB inesperado. Ativação cancelada.")
    if Path("/sys/firmware/efi").is_dir():
        flag = Path(
            "/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c"
        )
        try:
            raw = flag.read_bytes()
            if len(raw) != 5 or raw[-1] != 0:
                errors.append(
                    "Secure Boot ativo ou desconhecido. Este módulo não é assinado."
                )
        except OSError:
            errors.append("Não foi possível verificar o Secure Boot.")
    return errors


if __name__ == "__main__":
    findings = problems()
    for finding in findings:
        print("•", finding)
    if not findings:
        print(
            "Identificação compatível. O recurso RGB será conferido ao ativar o módulo."
        )
    else:
        print("Somente a demonstração está disponível.")
    raise SystemExit(bool(findings))
