#!/bin/sh
# 校验 provider 钉的 course-toolkit Go 版本；qtclass 子模块存在时要求两者一致，防止模型契约漂移。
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
if [ -z "$a" ]; then
	echo "未找到 toolkit 依赖：qtcloud-course=无" >&2
	exit 1
fi

qtclass_mod="$root/apps/qtclass/src/provider/go.mod"
if [ -f "$qtclass_mod" ]; then
	b=$(pin "$qtclass_mod")
	if [ -z "$b" ]; then
		echo "未找到 toolkit 依赖：qtclass=无" >&2
		exit 1
	fi
	if [ "$a" != "$b" ]; then
		echo "toolkit 版本不一致：qtcloud-course=$a qtclass=$b" >&2
		exit 1
	fi
	echo "toolkit 钉版一致：$a"
else
	echo "toolkit 钉版：$a（未挂载 qtclass，跳过一致性比较）"
fi
