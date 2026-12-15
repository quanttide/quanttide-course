# ROADMAP

> 意图：统一 qtclass 与 qtcloud-course 的业务建模，让 qtclass 依赖 qtcloud-course 为底层（课程云 OSS 为内容唯一事实源、qtcloud-course 以 API 提供；展示投影与班级/任务留 qtclass 应用侧）。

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

## 0.5.0 — 课程云存储为唯一事实源（已完成）

- [x] **依赖方式定案**：课程云 OSS 是课程内容实体（Course / Lesson / Scene / Criterion）的唯一事实源；qtcloud-course 通过 API（`<API_BASE>/qtcloud-course` 的 `/courses` `/lessons`）提供给 qtclass，qtclass 不直读课程云桶；qtclass 桶只留应用侧侧车、班级、报名与任务
- [x] **回灌上线**：qtclass `provider/v0.3.0` + `lite/v0.5.9` + `studio/v0.2.4` 同批发布（含 GitHub Release）；线上验收 `/qtclass/content` 5 课 / 24 课时（全部课程键），`/courses` 3 课（data-engineering / production-internship / vibe-coding）
- [x] **旧副本清理**：qtclass 桶 `course/{courses,lite-courses,lessons}.json` 删除（备份 `_backup/2026-12-15/`）；qtclass 测试夹具旧内容文件清理；课程云桶 `source/` 旧 seed 素材归档到 `_backup/2026-12-15/source/`
- [x] **数据维护链路收口**：课程云 `deploy-provider.yml` 去掉自动 `seed --overwrite`（tag 只发服务，避免发版隐式覆盖生产数据）；`data/profile` 38 个非法 JSON 修复，`scripts/check-content.py` 增加档案 JSON 合法性校验；qtclass 文档与路线图同步

## 0.4.0 — 真实数据迁移（已完成）

- [x] **档案为正本清理课程云**：仅保留 `data/profile` 12 门课程（丢弃 knowledge-work / big-data-intro）；课时按档案 index.json 重建为 40 条（含生产实习四周任务），统一 ID `<course>-<leaf>` 与清洗后标题；场景 226 条、验收标准 179 条同步重建
- [x] **D2/D3**：`prod` 并入 `production-internship`（四周任务 4 条，旧 20 条与第二大脑旧条目归档）；对外显示名统一 AI编程 / AI创意 / AI办公 / AI写作 / 生产实习
- [x] **D6**：Studio 编排按云上实体重建（vibe-coding 四章 16 课、production-internship 四周任务 4 课；data-engineering 档案无课时为空）
- [x] **qtclass 侧车**：生成并上传 `course/course-meta.json`（12 条）与 `course/lesson-display.json`（36 条，Lite 5 门全覆盖、全部绑定 `lessonId`，无 title 兜底）；cohorts/examples 外键迁成课程键；旧三文件保留待回滚
- [x] **课堂上架白名单**：`/content` 按侧车过滤（`course-meta.online=true` 且 `lesson-display` 存在、`status=published`）；无投影或 draft 不下发；档案新增的 vibe-coding 12 条课时默认 draft，课堂可见 5 课 / 24 课时
- [x] **验证与备份**：原 OSS 对象备份到 `_backup/2026-12-15/`；回读新对象本地跑 provider：Lite 5 课 / 36 课时 / 4 班级 / 2 示例 / 10 任务，Studio 3 课；`check-content.py --cloud` 通过；仓库快照同步到新侧车

## 已完成（0.2.0）

- [x] toolkit go 定契约：确认 `go/v0.1.0-beta.1` 为统一契约基线（`Course` id/title/name/level/description、`Lesson` title/id/courseId/content），不加回 `status` / `sortOrder`
- [x] qtcloud-course provider 收口：课时列表按 ID 数值升序（修 beta.1 后顺序不确定），清 `sortOrder` 残留
- [x] 条件评估：qtclass 依赖 qtcloud-course 为底层的条件尚不成熟（键未统一、模型覆盖不足、写入面与稳定性未就绪），转入本四阶段
