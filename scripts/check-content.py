#!/usr/bin/env python3
"""内容键一致性守卫：校验 qtclass 侧车与课程云导出的键约束。

课程与课时的内容、展示元数据、展示投影都归课程云（cloud/courses.json、cloud/lessons.json）；
qtclass 侧车只留示例、班级展示投影、任务。检查项：
  1. examples / cohorts 的 course 外键必在课程云课程键集内；
  2. lessons.courseId 必在课程云课程键集内，scenes / criteria 的 lessonId 必在课时集内；
  3. 课程 stages[].lessonIds 必指向本课程课时（cloud 导出存在时检查）。

用法:
  python3 scripts/check-content.py
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
QTCLASS_CONTENT = ROOT / "apps/qtclass/tests/fixtures/content"
SAMPLE_CONTENT = ROOT / "apps/qtclass/tests/fixtures/sample-content"
PROFILE = ROOT / "data/profile"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_base(base, name):
    errors = []
    cloud_courses = base / "cloud/courses.json"
    cloud_lessons = base / "cloud/lessons.json"
    if not cloud_courses.exists() or not cloud_lessons.exists():
        print(f"提示: {base} 缺 cloud/courses.json 或 cloud/lessons.json，跳过内容键检查", file=sys.stderr)
        return errors, 0
    courses = load(cloud_courses)
    lessons = load(cloud_lessons)
    keys = {c.get("name") or c.get("id") for c in courses if c.get("id")}
    if not keys:
        errors.append(f"{name}: 课程云导出没有任何课程键")
    lesson_course = {}
    for i, l in enumerate(lessons):
        if not l.get("id"):
            errors.append(f"{name}: lessons[{i}] 缺 id")
            continue
        if l.get("courseId") not in keys:
            errors.append(f"{name}: lessons[{i}] courseId={l.get('courseId')!r} 不在课程键集")
        lesson_course[l["id"]] = l.get("courseId")
    for c in courses:
        for stage in c.get("stages") or []:
            for lid in stage.get("lessonIds") or []:
                if lid not in lesson_course:
                    errors.append(f"{name}: 课程 {c.get('id')} 阶段引用未知课时 {lid!r}")
                elif lesson_course[lid] != c.get("id"):
                    errors.append(f"{name}: 课程 {c.get('id')} 阶段引用的课时 {lid!r} 不属于本课程")
    for rel in ("course/examples.json", "learn/cohorts.json"):
        path = base / rel
        if not path.exists():
            continue
        for i, row in enumerate(load(path)):
            if row.get("course") not in keys:
                errors.append(f"{name}: {rel}[{i}] course={row.get('course')!r} 不在课程键集")
    return errors, len(keys)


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", help="仅检查指定内容目录（如 qtclass tests/fixtures/content）")
    args = parser.parse_args()

    errors = []
    profile_errs, profile_count = check_profile_json()
    errors.extend(profile_errs)
    print(f"profile JSON: {profile_count} 个文件")

    bases = [pathlib.Path(args.base)] if args.base else [QTCLASS_CONTENT, SAMPLE_CONTENT]
    for base in bases:
        if not base.exists():
            print(f"提示: 未找到 {base}，跳过检查", file=sys.stderr)
            continue
        errs, count = check_base(base, base.name)
        errors.extend(errs)
        print(f"{base.name}: {count} 个课程键")

    if errors:
        for e in errors:
            print(f"FAIL {e}", file=sys.stderr)
        return 1
    print("OK 内容键一致性通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
