#!/bin/sh
# 校验两 provider 钉的 course-toolkit Go 版本一致，防止模型契约漂移。
# 用法：sh scripts/check-toolkit-pin.sh
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
module=github.com/quanttide/quanttide-course-toolkit/packages/go

pin() {
	awk -v m="$module" '{
		for (i = 1; i <= NF; i++) {
			if ($i == m) { print $(i+1); exit }
		}
	}' "$1"
}

a=$(pin "$root/apps/qtcloud-course/src/provider/go.mod")
b=$(pin "$root/apps/qtclass/src/provider/go.mod")

if [ -z "$a" ] || [ -z "$b" ]; then
	echo "未找到 toolkit 依赖：qtcloud-course=${a:-无} qtclass=${b:-无}" >&2
	exit 1
fi

if [ "$a" != "$b" ]; then
	echo "toolkit 版本不一致：qtcloud-course=$a qtclass=$b" >&2
	exit 1
fi

echo "toolkit 钉版一致：$a"
