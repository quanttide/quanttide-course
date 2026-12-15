#!/usr/bin/env python3
"""一次性真实数据迁移：以 data/profile 档案为正本，清理课程云实体并生成 qtclass 侧车。

输入：
  --profile    data/profile 档案目录
  --qtclass-old  当前 qtclass OSS 旧内容目录（含 course/courses.json、lite-courses.json、
                 lessons.json、examples.json、learn/cohorts.json、crowd/tasks.json）
输出（staging）：
  --out        输出目录：
               cloud/{courses,lessons,scenes,criteria}.json  → 写入 oss://qtcloud-course-provider/
               qtclass/{course/course-meta.json, course/lesson-display.json,
                        course/examples.json, learn/cohorts.json, crowd/tasks.json}
                        → 写入 oss://qtclass-provider/

规则：
  - 课程集合 = 档案目录（丢弃档案未记录的课程，如 knowledge-work、big-data-intro）
  - 生产实习统一键 production-internship（prod 退役）
  - 对外显示名：AI编程/AI创意/AI办公/AI写作/生产实习；其余取档案 README 标题
  - 课时实体 = 档案各课 index.json 课目（嵌套递归）+ 生产实习四周任务（syllabus 记载）
  - 课时 ID = <course>-<leaf>；标题清理章节/课次前缀
  - qtclass 侧车：course-meta（展示/编排，stages 按云上实体重建）；
    lesson-display（Lite 26 条旧投影绑定 lessonId，旧投影无档案对应的丢弃；
    档案新增课时由 index.json scenes 生成投影）
  - cohorts/examples 的 course 外键迁成课程键；tasks 原样
"""
import argparse
import json
import os
import re
import shutil
import glob

# 旧中文课名 → 课程键
COURSE_KEY_MAP = {
    "AI创意": "vibe-creating",
    "AI办公": "vibe-working",
    "AI编程": "vibe-coding",
    "AI写作": "vibe-writing",
    "生产实习": "production-internship",
    "prod": "production-internship",
}

DISPLAY_NAMES = {
    "vibe-coding": "AI编程",
    "vibe-creating": "AI创意",
    "vibe-working": "AI办公",
    "vibe-writing": "AI写作",
    "production-internship": "生产实习",
}

# Lite 旧投影名 → 课目叶目录（按档案语义对应；无对应则丢弃）
LITE_BINDINGS = {
    "vibe-coding": {
        "hello-world": "lesson1-hello-world",
        "lesson-2-coffee-shop": "lesson2-coffee-shop",
        "lesson-4-publish": "lesson4-brochure",
        "lesson-5-store-dashboard": "lesson3-store-erp",
        # lesson-3-worker 档案无对应，丢弃
    },
}

PHASE_NAMES = {
    "phase1-intro": "第一章",
    "phase2-familiar": "第二章",
    "phase2-realworld": "第二章",
    "phase3-team": "第三章",
    "phase4-stranger": "第四章",
}


def load_lenient_json(path):
    """档案部分 index.json 的字符串里有未转义 ASCII 双引号：按结构字符判定闭合后转义修复。"""
    text = open(path, encoding="utf-8").read()
    out, in_str, esc = [], False, False
    i = 0
    while i < len(text):
        ch = text[i]
        if esc:
            out.append(ch)
            esc = False
            i += 1
            continue
        if ch == "\\":
            out.append(ch)
            esc = True
            i += 1
            continue
        if ch == '"':
            if not in_str:
                in_str = True
                out.append(ch)
            else:
                j = i + 1
                while j < len(text) and text[j] in " \t\r\n":
                    j += 1
                nxt = text[j] if j < len(text) else ""
                if nxt in ",:}]" or nxt == "":
                    in_str = False
                    out.append(ch)
                else:
                    out.append('\\"')
            i += 1
            continue
        out.append(ch)
        i += 1
    return json.loads("".join(out))


def clean_title(raw, fallback=""):
    title = (raw or "").strip()
    if not title:
        return fallback
    title = re.sub(r"^第[一二三四五六七八九十]+章\s*课时\s*\d+\s*[·•]\s*", "", title)
    title = re.sub(r"^第[一二三四五六七八九十]+章\s*\d+(\.\d+)?\s*[·•]\s*", "", title)
    title = re.sub(r"^.+?[—–-]\s*课时\s*\d+(\.\d+)?[:：]\s*", "", title)
    return title.strip() or fallback


def course_title(topic, profile_dir, fallback=""):
    if topic in DISPLAY_NAMES:
        return DISPLAY_NAMES[topic]
    readme = os.path.join(profile_dir, topic, "README.md")
    if os.path.exists(readme):
        for line in open(readme, encoding="utf-8"):
            line = line.strip()
            if line.startswith("# "):
                t = line[2:].strip()
                if t.endswith("课程"):
                    t = t[: -len("课程")].strip()
                if t:
                    return t
    return fallback or topic


def collect_profile_lessons(profile_dir):
    lessons = []
    for topic in sorted(os.listdir(profile_dir)):
        d = os.path.join(profile_dir, topic)
        if not os.path.isdir(d) or topic.startswith("."):
            continue
        for idx_path in sorted(glob.glob(os.path.join(d, "**", "index.json"), recursive=True)):
            rel_dir = os.path.relpath(os.path.dirname(idx_path), d)
            leaf = os.path.basename(rel_dir)
            lesson_id = f"{topic}-{leaf}"
            try:
                idx = load_lenient_json(idx_path)
            except Exception as e:
                raise SystemExit(f"解析档案失败 {idx_path}: {e}")
            phase = ""
            parts = rel_dir.split(os.sep)
            if len(parts) > 1 and parts[0] in PHASE_NAMES:
                phase = PHASE_NAMES[parts[0]]
            lessons.append({
                "id": lesson_id,
                "topic": topic,
                "leaf": leaf,
                "rel_dir": rel_dir.replace(os.sep, "/"),
                "title": clean_title(idx.get("title"), leaf),
                "description": idx.get("description", ""),
                "scenes": idx.get("scenes", []),
                "acceptance": (idx.get("acceptance") or {}).get("criteria", []),
                "content": f"{topic}/{rel_dir.replace(os.sep, '/')}/index.html",
                "phase": phase,
            })
    return lessons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--qtclass-old", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    profile_dir = args.profile
    old_dir = args.qtclass_old
    out = args.out
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "cloud"), exist_ok=True)
    os.makedirs(os.path.join(out, "qtclass", "course"), exist_ok=True)
    os.makedirs(os.path.join(out, "qtclass", "learn"), exist_ok=True)
    os.makedirs(os.path.join(out, "qtclass", "crowd"), exist_ok=True)

    old_studio = json.load(open(os.path.join(old_dir, "course/courses.json"), encoding="utf-8"))["courses"]
    old_lite = json.load(open(os.path.join(old_dir, "course/lite-courses.json"), encoding="utf-8"))
    old_lessons = json.load(open(os.path.join(old_dir, "course/lessons.json"), encoding="utf-8"))
    old_examples = json.load(open(os.path.join(old_dir, "course/examples.json"), encoding="utf-8"))
    old_cohorts = json.load(open(os.path.join(old_dir, "learn/cohorts.json"), encoding="utf-8"))
    old_tasks = json.load(open(os.path.join(old_dir, "crowd/tasks.json"), encoding="utf-8"))

    topics = [t for t in sorted(os.listdir(profile_dir))
              if os.path.isdir(os.path.join(profile_dir, t)) and not t.startswith(".")]
    topic_set = set(topics)

    # 旧云数据（用于沿用 level / 描述 / 编排展示字段）
    old_cloud_courses = {}
    old_cloud_path = os.path.join(old_dir, "cloud/courses.json")
    if os.path.exists(old_cloud_path):
        for c in json.load(open(old_cloud_path, encoding="utf-8")):
            old_cloud_courses[c.get("name") or c.get("id")] = c
    old_cloud_scenes = []
    old_cloud_criteria = []
    for name, target in (("scenes.json", "scenes"), ("criteria.json", "criteria")):
        p = os.path.join(old_dir, "cloud", name)
        if os.path.exists(p):
            data = json.load(open(p, encoding="utf-8"))
            if target == "scenes":
                old_cloud_scenes = data
            else:
                old_cloud_criteria = data

    # 1. 课程（档案目录）
    studio_by_key = {}
    for c in old_studio:
        studio_by_key[COURSE_KEY_MAP.get(c["id"], c["id"])] = c
    lite_by_key = {c["slug"]: c for c in old_lite}

    cloud_courses = []
    for topic in topics:
        oc = old_cloud_courses.get(topic, {})
        studio = studio_by_key.get(topic, {})
        desc = studio.get("desc") or oc.get("description", "")
        cloud_courses.append({
            "id": topic,
            "title": course_title(topic, profile_dir, oc.get("title", "")),
            "name": topic,
            "level": oc.get("level", "领域"),
            "description": desc,
        })

    # 2. 课时（档案课目 + 生产实习四周任务）
    profile_lessons = collect_profile_lessons(profile_dir)

    # 旧 Lite 展示投影（中文 course 键迁成课程键）
    old_display_by_course = {}
    for l in old_lessons:
        entry = dict(l)
        entry["course"] = COURSE_KEY_MAP.get(l["course"], l["course"])
        old_display_by_course.setdefault(entry["course"], []).append(entry)

    # 生产实习四周任务：档案 syllabus 记载，课时实体取自现网展示投影标题
    prod_display = old_display_by_course.get("production-internship", [])
    prod_lessons = []
    for idx, d in enumerate(prod_display, start=1):
        prod_lessons.append({
            "id": d["name"],
            "topic": "production-internship",
            "leaf": d["name"],
            "rel_dir": "",
            "title": d.get("title", d["name"]),
            "description": d.get("description", ""),
            "scenes": [{
                "title": d.get("title", d["name"]),
                "description": d.get("description", ""),
            }],
            "acceptance": [],
            "content": "",
            "phase": "四周任务",
        })

    all_lessons = profile_lessons + prod_lessons

    cloud_lessons = []
    lessons_by_id = {}
    for pl in sorted(all_lessons, key=lambda x: x["id"]):
        lesson = {
            "title": pl["title"],
            "id": pl["id"],
            "courseId": pl["topic"],
            "content": pl["content"],
        }
        cloud_lessons.append(lesson)
        lessons_by_id[pl["id"]] = pl

    # 3. 场景与验收标准（保留仍属有效课时的旧实体；新课时从档案生成）
    kept_ids = set(lessons_by_id)
    remap_scene_lesson = {"production-internship-lesson1-second-brain": "devops-engineering-lesson2-second-brain"}

    cloud_scenes = []
    for sc in old_cloud_scenes:
        lid = remap_scene_lesson.get(sc.get("lessonId"), sc.get("lessonId"))
        if lid not in kept_ids:
            continue
        sc = dict(sc)
        sc["lessonId"] = lid
        cloud_scenes.append(sc)

    existing_scene_lessons = {sc["lessonId"] for sc in cloud_scenes}
    for lid, pl in sorted(lessons_by_id.items()):
        if lid in existing_scene_lessons or not pl["scenes"]:
            continue
        for i, s in enumerate(pl["scenes"], start=1):
            fb = s.get("exception")
            cloud_scenes.append({
                "id": f"scen-{lid}-{i}",
                "lessonId": lid,
                "title": s.get("title", ""),
                "slug": f"{pl['leaf']}-s{i}",
                "videoUrl": "",
                "body": s.get("description", ""),
                "steps": [],
                "verifyTip": "",
                "fallback": {"title": fb["title"], "description": fb["description"]} if fb else None,
                "choices": [],
                "sortOrder": i,
                "criteria": [],
            })

    cloud_criteria = []
    for cr in old_cloud_criteria:
        lid = remap_scene_lesson.get(cr.get("lessonId"), cr.get("lessonId"))
        if lid not in kept_ids:
            continue
        cr = dict(cr)
        cr["lessonId"] = lid
        cloud_criteria.append(cr)
    existing_criteria_lessons = {cr["lessonId"] for cr in cloud_criteria}
    for lid, pl in sorted(lessons_by_id.items()):
        if lid in existing_criteria_lessons:
            continue
        for i, text in enumerate(pl["acceptance"], start=1):
            cloud_criteria.append({
                "id": f"cri-{lid}-{i}",
                "lessonId": lid,
                "title": text,
                "description": text,
            })

    # 4. qtclass 侧车：course-meta（过滤到仍在云上的课程键）
    cloud_keys = {c["name"] for c in cloud_courses}
    course_meta = []
    for key in sorted(cloud_keys):
        lite = lite_by_key.get(key, {})
        studio = studio_by_key.get(key, {})
        entry = {"key": key, "online": lite.get("online", False)}
        for k in ("track", "level", "audience", "summary", "modules"):
            if lite.get(k) not in (None, "", []):
                entry[k] = lite[k]
        for k in ("icon", "badge", "badgeClass", "meta"):
            if studio.get(k) not in (None, "", {}):
                entry[k] = studio[k]
        # D6：Studio 编排按云上实体重建（旧 mock 阶段/课时 ID 不保留）
        if studio:
            course_lessons = [l for l in cloud_lessons if l["courseId"] == key]
            if key == "production-internship":
                entry["stages"] = [{
                    "id": "weeks", "name": "四周任务",
                    "lessonIds": [l["id"] for l in course_lessons],
                }]
            else:
                # 按 phase 分组（保持档案路径顺序），不因 ID 排序交错
                pls = [lessons_by_id[l["id"]] for l in course_lessons]
                pls.sort(key=lambda x: (x.get("rel_dir", ""), x["id"]))
                grouped = {}
                order = []
                for pl in pls:
                    phase = pl.get("phase") or "课时"
                    if phase not in grouped:
                        grouped[phase] = []
                        order.append(phase)
                    grouped[phase].append(pl["id"])
                entry["stages"] = [{
                    "id": f"s{i + 1}",
                    "name": phase,
                    "lessonIds": grouped[phase],
                } for i, phase in enumerate(order)]
        course_meta.append(entry)

    # 5. qtclass 侧车：lesson-display（绑定 lessonId，丢弃档案无对应的旧投影，补齐新课时）
    lite_keys = {c["slug"] for c in old_lite} & cloud_keys
    meta_by_key = {m["key"]: m for m in course_meta}
    display_out = []
    bound = set()

    for key in sorted(lite_keys):
        cloud_for_course = [l for l in cloud_lessons if l["courseId"] == key]
        by_id = {l["id"]: l for l in cloud_for_course}
        by_title = {l["title"]: l for l in cloud_for_course}
        old_entries = old_display_by_course.get(key, [])
        bound_existing = set(COURSE_KEY_MAP.values())

        for entry in old_entries:
            target_id = None
            if key == "production-internship":
                target_id = entry["name"] if entry["name"] in by_id else None
            else:
                leaf = LITE_BINDINGS.get(key, {}).get(entry["name"])
                if leaf:
                    cand = f"{key}-{leaf}"
                    target_id = cand if cand in by_id else None
                if target_id is None:
                    t = entry.get("title", "")
                    if t in by_title:
                        target_id = by_title[t]["id"]
            if target_id is None or target_id in bound:
                continue  # 档案无对应：丢弃
            bound.add(target_id)
            d = dict(entry)
            d["lessonId"] = target_id
            d["course"] = key
            display_out.append(d)

        # 档案新增课时（无旧投影）：从 index.json scenes 生成展示投影
        for l in cloud_for_course:
            if l["id"] in bound:
                continue
            pl = lessons_by_id[l["id"]]
            steps = []
            for i, s in enumerate(pl["scenes"], start=1):
                blocks = []
                fb = s.get("exception")
                if fb:
                    blocks.append({
                        "kind": "note",
                        "label": fb.get("title", "注意"),
                        "lines": [fb.get("description", "")],
                    })
                steps.append({
                    "num": i,
                    "title": s.get("title", ""),
                    "do": s.get("description", ""),
                    "blocks": blocks,
                })
            # 档案没有 scenes 的课时（如极端情况）给一步兜底
            if not steps:
                steps = [{
                    "num": 1,
                    "title": l["title"],
                    "do": pl["description"],
                    "blocks": [],
                }]
            # 档案新增课时默认未上架（draft）：课堂货架由侧车逐条放行
            d = {
                "lessonId": l["id"],
                "course": key,
                "name": l["id"],
                "title": l["title"],
                "description": pl["description"],
                "status": "draft",
                "phase": pl.get("phase", ""),
                "steps": steps,
            }
            if not d["phase"]:
                d.pop("phase")
            display_out.append(d)
            bound.add(l["id"])

    # 6. 外键迁移：cohorts / examples 的 course 中文名 → 课程键
    cohorts = []
    for row in old_cohorts:
        r = dict(row)
        r["course"] = COURSE_KEY_MAP.get(r.get("course"), r.get("course"))
        cohorts.append(r)
    examples = []
    for row in old_examples:
        r = dict(row)
        r["course"] = COURSE_KEY_MAP.get(r.get("course"), r.get("course"))
        examples.append(r)

    def dump(path, obj):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    dump(os.path.join(out, "cloud/courses.json"), cloud_courses)
    dump(os.path.join(out, "cloud/lessons.json"), cloud_lessons)
    dump(os.path.join(out, "cloud/scenes.json"), cloud_scenes)
    dump(os.path.join(out, "cloud/criteria.json"), cloud_criteria)
    dump(os.path.join(out, "qtclass/course/course-meta.json"), course_meta)
    dump(os.path.join(out, "qtclass/course/lesson-display.json"), display_out)
    dump(os.path.join(out, "qtclass/course/examples.json"), examples)
    dump(os.path.join(out, "qtclass/learn/cohorts.json"), cohorts)
    dump(os.path.join(out, "qtclass/crowd/tasks.json"), old_tasks)

    print(f"课程: {len(cloud_courses)} 课时: {len(cloud_lessons)} 场景: {len(cloud_scenes)} 标准: {len(cloud_criteria)}")
    print(f"侧车: course-meta={len(course_meta)} lesson-display={len(display_out)}")
    for key in sorted(lite_keys):
        n_lessons = len([l for l in cloud_lessons if l["courseId"] == key])
        n_disp = len([d for d in display_out if d["course"] == key])
        print(f"  {key}: 云课时={n_lessons} 展示投影={n_disp}")
    dropped = [k for k in set(studio_by_key) | set(lite_by_key) if k not in cloud_keys]
    print(" 丢弃课程（档案未记录）:", sorted(dropped))


if __name__ == "__main__":
    main()
