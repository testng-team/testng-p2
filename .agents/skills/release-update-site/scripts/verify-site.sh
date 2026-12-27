#!/usr/bin/env bash
# Upgrade an Eclipse 2023-09 install from the published site to the new one, then resolve the bundles.
# Usage: verify-site.sh <published-site-dir> <new-site-dir>   (JDK 21 on PATH, curl 7.71+)
set -euo pipefail
old=$(cd "$1" && pwd)
new=$(cd "$2" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
# the director also downgrades, and removes the feature when the versions match
old_feature=$(ls "$old/features")
new_feature=$(ls "$new/features")
[ "$old_feature" != "$new_feature" ] &&
  [ "$(printf '%s\n' "$old_feature" "$new_feature" | sort -V | tail -1)" = "$new_feature" ] ||
  { echo "$new_feature is not newer than $old_feature" >&2; exit 2; }
cache=${ECLIPSE_CACHE:-$HOME/.cache/testng-p2/eclipse-2023-09}
url=https://archive.eclipse.org/technology/epp/downloads/release/2023-09/R/eclipse-rcp-2023-09-R-linux-gtk-x86_64.tar.gz
feature=org.testng.p2.feature.feature.group

# the Linux package works headless on any OS; curl trusts the system certificates
tmp= work=
trap 'rm -rf ${tmp:+"$tmp"} ${work:+"$work"}' EXIT
# the marker tells a complete install from an interrupted extraction
if [ ! -f "$cache/eclipse/.complete" ]; then
  mkdir -p "$cache"
  # move into place only when complete
  tmp=$(mktemp -d "$cache/tmp.XXXXXX")
  curl -fL --retry 3 --retry-all-errors -o "$tmp/eclipse.tar.gz" "$url"
  tar -xzf "$tmp/eclipse.tar.gz" -C "$tmp"
  touch "$tmp/eclipse/.complete"
  rm -rf "$cache/eclipse"
  mv "$tmp/eclipse" "$cache/eclipse"
fi

work=$(mktemp -d)
cp -R "$cache/eclipse" "$work/eclipse"
launcher=$(ls "$work"/eclipse/plugins/org.eclipse.equinox.launcher_*.jar)
osgi=$(ls "$work"/eclipse/plugins/org.eclipse.osgi_*.jar)
profile=$(ls "$work/eclipse/p2/org.eclipse.equinox.p2.engine/profileRegistry" | head -1)

director() {
  java -jar "$launcher" -application org.eclipse.equinox.p2.director -nosplash -consoleLog \
    -destination "$work/eclipse" -profile "${profile%.profile}" \
    -data "$work/data" -configuration "$work/config" "$@" >"$work/director.log" 2>&1 ||
    { cat "$work/director.log" >&2; exit 1; }
}

echo "install $old"
director -repository "file:$old" -installIU "$feature"
echo "upgrade to $new"
director -repository "file:$new" -uninstallIU "$feature" -installIU "$feature"

# p2 keeps the cached jar when id and version are unchanged
stale=0
for jar in "$new"/plugins/*.jar; do
  kept=$work/eclipse/plugins/${jar##*/}
  if [ -e "$kept" ] && ! cmp -s "$jar" "$kept"; then
    echo "STALE ${jar##*/}: same version, different bytes"
    stale=1
  fi
done

java -cp "$osgi" "$here/Resolve.java" "$work/eclipse/plugins" "$work/framework" "$new/plugins"
exit $stale
