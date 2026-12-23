#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
export PATH=/usr/bin:/usr/sbin:/bin:/sbin LC_ALL=C.UTF-8 TZ=UTC
export SOURCE_DATE_EPOCH=1797984000 KBUILD_BUILD_USER=builder KBUILD_BUILD_HOST=localhost
umask 022
cd "$(dirname "$0")"
version=$(awk '/^Version:/{print $2}' packaging/control)
kernel=$(/usr/bin/python3 -I -c 'import runpy; print(runpy.run_path("app/compat.py")["KERNEL"])')
tag="avell-storm-rgb-${version}"
pkg="avell-storm-rgb_${version}_amd64.deb"
build=/lib/modules/"$kernel"/build
if [[ ! -f "$build/Makefile" || $(dpkg --print-architecture) != amd64 ]]; then
    echo "Construção requer amd64 e linux-headers-$kernel." >&2
    exit 1
fi
tmp=$(mktemp -d /tmp/storm-rgb.XXXXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
root="$tmp/deb"
app="$root/usr/lib/avell-storm-rgb"
doc="$root/usr/share/doc/avell-storm-rgb"
mkdir -p "$tmp/module" "$tmp/$tag" "$doc" "$root/DEBIAN" "$app" dist
# Lista fechada de arquivos distribuídos.
guides=(docs/instalacao.md docs/uso.md docs/diagnostico.md docs/desenvolvimento.md)
files=("${guides[@]}" .gitignore LICENSE NOTICE.md README.md painel.png build.sh instalar.sh
    app/ativar app/teclado.py app/compat.py app/teclado.svg
    driver/Makefile driver/avell_storm_rgb.c
    packaging/control packaging/prerm packaging/avell-storm-rgb
    packaging/br.local.Avell.Teclado.desktop tests/painel.py tests/verificar.py)
for f in "${files[@]}";do
    [[ -f "$f" && ! -L "$f" ]]
    mode=644
    case "$f" in build.sh|instalar.sh|app/ativar|packaging/prerm|packaging/avell-storm-rgb) mode=755 ;; esac
    install -Dm "$mode" "$f" "$tmp/$tag/$f"
done
cp driver/Makefile driver/avell_storm_rgb.c "$tmp/module/"
nice -n 10 make -s -j2 -C "$build" M="$tmp/module" KCFLAGS="-g0 -ffile-prefix-map=$tmp=/build" modules
ko="$tmp/module/avell_storm_rgb.ko"
strip --strip-debug "$ko"
[[ "$(modinfo -F vermagic "$ko" | cut -d' ' -f1)" == "$kernel" ]]
[[ "$(modinfo -F name "$ko")" == avell_storm_rgb ]]
install -m 644 app/{teclado.py,compat.py,teclado.svg} "$ko" "$app/"
install -m 755 app/ativar "$app/"
install -Dm 755 packaging/avell-storm-rgb "$root/usr/bin/avell-storm-rgb"
install -Dm 644 packaging/br.local.Avell.Teclado.desktop "$root/usr/share/applications/br.local.Avell.Teclado.desktop"
install -Dm 644 app/teclado.svg "$root/usr/share/icons/hicolor/scalable/apps/avell-storm-rgb.svg"
install -m 644 packaging/control "$root/DEBIAN/"
install -m 755 packaging/prerm "$root/DEBIAN/"
install -m 644 README.md NOTICE.md LICENSE painel.png "$doc/"
mkdir -p "$doc/docs"
install -m 644 "${guides[@]}" "$doc/docs/"
cat NOTICE.md LICENSE > "$doc/copyright"
cp -a "$tmp/$tag" "$doc/source"
(cd "$root"; find usr -type f -print0 | sort -z | xargs -0 md5sum > DEBIAN/md5sums)
find "$root" "$tmp/$tag" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
dpkg-deb --root-owner-group -Zxz -z6 --build "$root" "dist/$pkg"
(cd "$tmp"; zip -Xqr "$tag-fonte.zip" "$tag")
cp "$tmp/$tag-fonte.zip" dist/
(cd dist; sha256sum "$pkg" "$tag-fonte.zip" > SHA256SUMS; sha256sum --check SHA256SUMS)
