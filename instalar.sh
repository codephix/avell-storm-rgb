#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
export PATH=/usr/bin:/usr/sbin:/bin:/sbin LC_ALL=C.UTF-8
cd "$(dirname "$0")"
if [[ "$EUID" = 0 ]]; then
  echo 'Execute bash instalar.sh como usuário normal. Apenas o APT solicitará sudo.' >&2
  exit 1
fi
case "${1:-}" in
  --verificar) exec /usr/bin/python3 -I app/compat.py ;;
  --remover) exec sudo apt remove avell-storm-rgb ;;
  --demo) exec /usr/bin/python3 -I app/teclado.py --demo ;;
  '') ;;
  *) echo 'Opções disponíveis: --verificar, --demo, --remover' >&2; exit 2 ;;
esac
/usr/bin/python3 -I app/compat.py || exit 1
kernel=$(/usr/bin/python3 -I -c 'import runpy; print(runpy.run_path("app/compat.py")["KERNEL"])')
sudo apt-get install --no-remove build-essential kmod zip "linux-headers-$kernel"
bash build.sh
version=$(awk '/^Version:/{print $2}' packaging/control)
sudo apt install "./dist/avell-storm-rgb_${version}_amd64.deb"
echo 'Abra Teclado RGB Avell ou execute avell-storm-rgb. A ativação é manual.'
