# ROADMAP

> 意图：统一 qtclass 与 qtcloud-course 的业务建模，让 qtclass 逐渐依赖 qtcloud-course 为底层（内容实体归课程云，展示投影与班级/任务留 qtclass）。

## 阶段 1 · 键统一与一致性守卫（不切底层）

- [x] **同课异名拍板**：`vibe-coding` 在 Studio 叫「氛围编程」、在 Lite 与课程云叫「AI编程」——确认是同一门，对外显示名统一「AI编程」（Studio 目录同步；profile 正本保留概念词，展示名以课程云 title 为准）
- [x] **同课异键迁移**：Studio 目录的 `prod` 迁到 `production-internship`，同步该课在 `lessons.json` / `cohorts.json` / `examples.json` 的全部引用
- [x] **外键改绑键**：`lessons.json` / `cohorts.json` / `examples.json` 的 `course` 从中文课名改为课程云路由短名，改名不再静默断链
- [x] **跨文件一致性测试**：同键必同名、外键必在册、两套课程契约（`courses.json` / `lite-courses.json`）的键集为课程云键集子集（`scripts/check-content.py` + provider 夹具测试；云端子集检查需传入拉取的课程云清单）
- [x] **三份清单副本核对**：确认学员站取课程云清单 `/courses.json`（新契约），仓内 `public/catalog.json` 是忽略的旧模型残留（非法 JSON）；唯一下发路径定为课程云 OSS 清单，qtclass 侧文件为缓存/投影（记录见 `course-model-unification-2026-12-15.md`）

## 阶段 2 · 落点决策与课程云补齐

- [x] **展示/编排元数据落点**：`icon` `badge` `meta` `track` `audience` `summary` `modules` `online` 定为应用侧侧车字段，不进课程云 `Course`
- [x] **`level` 撞名消除**：保留 `level` 为标准字段不更名；明确映射——qtclass `track` 对应课程云 `Course.level`（段），qtclass `level` 语义为难度
- [x] **`online` / `status` 落点**：归应用侧侧车（`online`），课程云不补字段
- [x] **微专业选择落点**：归应用侧侧车（课程云 Program 已裁剪）
- [x] **课时正文形态取舍**：内容实体以课程云 `Scene.body` Markdown / 视频场景为正本；qtclass 块结构 `steps[].blocks` 五类为展示投影，不写入课程云模型，回灌时由应用侧转换
- [x] **课程云写入面鉴权**：写入面经 qtcloud-auth `/userinfo` 核对 `role=admin`（读公开；401/403/502 口径对齐 qtclass）
- [x] **课程云写入校验与 ETag**：Lesson `courseId` / Scene `lessonId` 外键校验，Criterion title 全局唯一（409）；表快照 ETag + PUT `If-Match` 412；OSSStore 读缓存 60 秒过期重拉
- [x] **课程云发稳定版**：toolkit 定版 `go/v0.1.0`（双标签 + Release），课程云 provider 定版 `provider/v0.2.0`
- [x] **课程云 IaC 收口**：数据桶、lite/studio 桶与 CDN、FC 函数与 HTTP 触发器均在 `manifests/terraform`；补鉴权环境变量 `QTCLOUD_API_BASE_URL`

## 阶段 3 · 回灌：qtclass 改依赖课程云为底层

- [x] **qtclass provider 改聚合**：内容实体从课程云 `/courses` `/lessons` 读（toolkit `go/v0.1.0`），应用侧只留侧车（`course-meta` / `lesson-display` / 班级 / 示例 / 任务）
- [x] **停写 qtclass OSS 课程文件**：`course/courses.json` / `lite-courses.json` / `lessons.json` 退出事实源，快照迁到 `course-meta.json` + `lesson-display.json`
- [x] **缓存纪律落地**：课程实体以课程云为准，qtclass 侧车只做展示投影；快照供对齐与本地直读、不进镜像
- [x] **上游不可用口径对齐**：课程云请求 5 秒超时、60 秒缓存、失败陈旧降级；无缓存才 503

## 阶段 4 · 回归验收与常态防线

- [x] **回归缝验收**：客户端契约与字段形状不变（Studio / Lite / Site 零改动），provider 输出经测试与集成验证
- [x] **e2e 场景回归**：`tests/run-e2e.sh` 39 项全过，`tests/provider-lite-e2e.sh` 12 项全过
- [x] **一致性守卫进 CI**：新增父仓 `.github/workflows/guard.yml`（`scripts/check-toolkit-pin.sh` + `scripts/check-content.py` + provider 夹具测试）
- [x] **文档同步**：两仓 CHANGELOG / API 参考 / data-model / provider README / 本路线图
- [x] **第二消费者接入**：当前无第二个消费者（条件未触发，无动作；契约已稳定可接）

## 已完成（0.2.0）

- [x] toolkit go 定契约：确认 `go/v0.1.0-beta.1` 为统一契约基线（`Course` id/title/name/level/description、`Lesson` title/id/courseId/content），不加回 `status` / `sortOrder`
- [x] qtcloud-course provider 收口：课时列表按 ID 数值升序（修 beta.1 后顺序不确定），清 `sortOrder` 残留
- [x] 条件评估：qtclass 依赖 qtcloud-course 为底层的条件尚不成熟（键未统一、模型覆盖不足、写入面与稳定性未就绪），转入本四阶段
