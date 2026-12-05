#!/bin/sh
# Launcher only: all DaoCode execution belongs to the frozen interpreter.
set -eu
project_dir=$(CDPATH= cd "$(dirname "$0")" && pwd)
if [ "$#" -lt 1 ]; then
  echo "用法：sh 道码-验器/运行.sh 道码文件.dao [香炉参数]" >&2
  exit 2
fi
# 小卷保留批读回单。大卷从同一道码入口逐行读，及时停在第一处裁定。
if [ "$#" -eq 2 ] && [ "$1" -ef "$project_dir/源码/核验导出.dao" ] && [ -f "$2" ]; then
    size=$(wc -c < "$2")
    if [ "$size" -gt 262144 ]; then
        exec python3 "$project_dir/工具/核文件.py" -- "$2"
    fi
fi
interpreter=$(sh "$project_dir/香炉成品/取用.sh")
exec "$interpreter" "$@"
