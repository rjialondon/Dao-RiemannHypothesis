#!/bin/sh
# Only unpack and verify the fixed local artifact; no network or global installs.
set -eu
bundle_dir=$(CDPATH= cd "$(dirname "$0")" && pwd)
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) platform=macos-arm64 ;;
  *) echo "本项目当前仅收 macOS arm64 香炉成品；本机平台尚未收件。" >&2; exit 2 ;;
esac

if command -v shasum >/dev/null 2>&1; then
  check_sum() { shasum -a 256 -c "$1"; }
elif command -v sha256sum >/dev/null 2>&1; then
  check_sum() { sha256sum -c "$1"; }
else
  echo "找不到 SHA256 校验工具，停止。" >&2; exit 1
fi

check_tree() {
  (cd "$1" && check_sum "$bundle_dir/文件.sha256") >/dev/null || return 1
  test -x "$1/香炉" || return 1
  test -x "$1/庖丁刀/刀器" || return 1
  test -x "$1/画皮/画皮器"
}

(cd "$bundle_dir/包" && check_sum "香炉-$platform.tgz.sha256") >/dev/null
destination="$bundle_dir/解/香炉-$platform"
if [ -e "$destination" ]; then
  if ! check_tree "$destination"; then
    echo "已有解包与登记不符，停止；请保留差异另行处理。" >&2; exit 1
  fi
else
  mkdir -p "$bundle_dir/解"
  unpack_dir=$(mktemp -d "$bundle_dir/解/.取用-XXXXXX")
  # A failed extraction is retained for inspection; no existing install is removed.
  tar -xzf "$bundle_dir/包/香炉-$platform.tgz" -C "$unpack_dir"
  check_tree "$unpack_dir/香炉-$platform"
  mv "$unpack_dir/香炉-$platform" "$destination"
  rmdir "$unpack_dir"
fi
printf '%s\n' "$destination/香炉"
