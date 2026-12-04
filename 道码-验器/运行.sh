#!/bin/sh
# Launcher only: all DaoCode execution belongs to the frozen interpreter.
set -eu
project_dir=$(CDPATH= cd "$(dirname "$0")" && pwd)
if [ "$#" -lt 1 ]; then
  echo "用法：sh 道码-验器/运行.sh 道码文件.dao [香炉参数]" >&2
  exit 2
fi
interpreter=$(sh "$project_dir/香炉成品/取用.sh")
exec "$interpreter" "$@"
