#!/usr/bin/env python3
"""内容键一致性守卫：校验 qtclass 侧车内容快照的键约束。

内容实体（Course / Lesson）归课程云；qtclass 侧车只留展示元数据、课时展示投影、
班级、示例、任务。检查项：
  1. 课时展示投影引用课程必在课程展示元数据（course-meta）键集中；
  2. 班级 / 示例的 course 外键必在 course-meta 键集内；
  3. 课程键集是课程云清单键集的子集（课程云清单路径经 --cloud 传入或放在
     apps/qtcloud-course/src/lite/public/courses.json；取不到时跳过并提示）。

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
PROFILE = ROOT / "data/profile"
DEFAULT_CLOUD = ROOT / "apps/qtcloud-course/src/lite/public/courses.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_keyset(base, name, cloud_keys=None):
    errors = []
    meta = load(base / "course/course-meta.json")
    displays = load(base / "course/lesson-display.json")
    cohorts = load(base / "learn/cohorts.json")
    examples = load(base / "course/examples.json")

    keys = {m["key"] for m in meta if m.get("key")}
    if not keys:
        errors.append(f"{name}: course-meta 没有任何课程键")

    for i, d in enumerate(displays):
        course = d.get("course")
        if course and course not in keys:
            errors.append(f"{name}: lesson-display[{i}] course={course!r} 不在 course-meta 键集")
        if not d.get("name"):
            errors.append(f"{name}: lesson-display[{i}] 缺 name")

    for fname, rows in [("cohorts", cohorts), ("examples", examples)]:
        for i, row in enumerate(rows):
            course = row.get("course")
            if course not in keys:
                errors.append(f"{name}: {fname}[{i}] course={course!r} 不在 course-meta 键集")

    if cloud_keys is not None:
        missing = sorted(keys - set(cloud_keys))
        if missing:
            errors.append(f"{name}: 课程键不在课程云清单中: {missing}")
    return errors, keys


def check_profile_json():
    """档案 data/profile 下的 JSON 必须严格合法：seed / 迁移脚本 / 其他消费者都会读。"""
    errors = []
    if not PROFILE.exists():
        return errors, 0
    count = 0
    for p in sorted(PROFILE.rglob("*.json")):
        count += 1
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"profile JSON 非法: {p.relative_to(ROOT)}: {e}")
    return errors, count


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
    profile_errs, profile_count = check_profile_json()
    errors.extend(profile_errs)
    print(f"profile JSON: {profile_count} 个文件")
    # 内容快照对真实课程云清单；合成夹具对它自己的 cloud/ 导出
    sample_cloud = SAMPLE_CONTENT / "cloud/courses.json"
    sample_keys = cloud_keys_from(sample_cloud) if sample_cloud.exists() else None
    for base, name, ck in [
        (QTCLASS_CONTENT, "content 快照", cloud_keys),
        (SAMPLE_CONTENT, "sample-content", sample_keys),
    ]:
        if not base.exists():
            print(f"提示: 未找到 {base.relative_to(ROOT)}，跳过 {name} 检查", file=sys.stderr)
            continue
        errs, keys = check_keyset(base, name, ck)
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
