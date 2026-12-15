#!/usr/bin/env python3
"""内容键一致性守卫：校验 qtclass 两套课程契约与共享内容快照的键约束。

检查项：
  1. 同键必同名：courses.json（Studio）与 lite-courses.json 重叠键的 name 必须一致；
  2. 外键必在册：lessons / cohorts / examples 的 course 必须是 lite-courses 的 slug；
  3. 键集子集：两套契约的键集必须是课程云清单键集的子集（课程云清单路径经
     --cloud 传入或放在 apps/qtcloud-course/src/lite/public/courses.json；
     该文件从 OSS 拉取、不入仓，取不到时跳过本项并提示）。

用法:
  python3 scripts/check-content.py
  python3 scripts/check-content.py --cloud /path/to/courses.json
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
QTCLASS_CONTENT = ROOT / "apps/qtclass/tests/fixtures/content"
SAMPLE_CONTENT = ROOT / "apps/qtclass/tests/fixtures/sample-content"
DEFAULT_CLOUD = ROOT / "apps/qtcloud-course/src/lite/public/courses.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_keyset(base, name, cloud_keys):
    errors = []
    courses = load(base / "course/courses.json")["courses"]
    lite = load(base / "course/lite-courses.json")
    lessons = load(base / "course/lessons.json")
    cohorts = load(base / "learn/cohorts.json")
    examples = load(base / "course/examples.json")

    by_slug = {c["slug"]: c for c in lite}
    for c in courses:
        cid = c.get("id")
        if cid in by_slug and by_slug[cid]["name"] != c["name"]:
            errors.append(
                f"{name}: 同键异名 {cid}: courses.json={c['name']} lite-courses.json={by_slug[cid]['name']}"
            )

    for fname, rows in [("lessons", lessons), ("cohorts", cohorts), ("examples", examples)]:
        for i, row in enumerate(rows):
            course = row.get("course")
            if course not in by_slug:
                errors.append(f"{name}: {fname}[{i}] course={course!r} 不在 lite-courses 键集")

    keys = {c["slug"] for c in lite} | {c["id"] for c in courses if c.get("id")}
    if cloud_keys is not None:
        missing = sorted(keys - set(cloud_keys))
        if missing:
            errors.append(f"{name}: 课程键不在课程云清单中: {missing}")
    return errors, keys


def cloud_keys_from(path):
    data = load(path)
    courses = data["courses"] if isinstance(data, dict) else data
    return {c.get("name") or c.get("slug") or c.get("id") for c in courses}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cloud", help="课程云清单（/courses.json）路径；缺省尝试 public/courses.json")
    args = parser.parse_args()

    cloud_path = pathlib.Path(args.cloud) if args.cloud else DEFAULT_CLOUD
    cloud_keys = None
    if cloud_path.exists():
        cloud_keys = cloud_keys_from(cloud_path)
    else:
        print(f"提示: 未找到课程云清单 {cloud_path}，跳过键集子集检查", file=sys.stderr)

    errors = []
    for base, name in [(QTCLASS_CONTENT, "content 快照"), (SAMPLE_CONTENT, "sample-content")]:
        errs, keys = check_keyset(base, name, cloud_keys)
        errors.extend(errs)
        print(f"{name}: {len(keys)} 个课程键")

    if errors:
        for e in errors:
            print(f"FAIL {e}", file=sys.stderr)
        return 1
    print("OK 内容键一致性通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
