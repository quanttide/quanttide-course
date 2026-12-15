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
- [ ] **课程云写入面鉴权**：对齐 qtcloud-auth（RS256 验签、`role=admin` 判定），当前 provider CRUD 全公开
- [ ] **课程云写入校验与 ETag**：键一致性校验、名称冲突 409、ETag 护栏与读缓存失效，对齐 qtclass `content-api-2026-12-14.md` 口径
- [ ] **课程云发稳定版**：脱离破坏性 beta（beta.1 刚删 Course/Lesson 一批字段），模型稳定是回灌的前置
- [ ] **课程云 IaC 收口**：存储桶、CDN、provider 函数与触发器纳入 IaC，当前需手点

## 阶段 3 · 回灌：qtclass 改依赖课程云为底层

- [ ] **qtclass provider 改聚合**：内容实体从课程云读，应用侧只留侧车（展示元数据、班级、示例、任务）
- [ ] **停写 qtclass OSS 课程文件**：`course/*.json` 退出事实源，课程内容正本切到课程云
- [ ] **缓存纪律落地**：仓内内容按「缓存不是事实源，带出处、可重建，回灌以云为准」收敛
- [ ] **上游不可用口径对齐**：超时 / 降级 / 陈旧缓存 / 503，不把上游失联伪装成内容不存在

## 阶段 4 · 回归验收与常态防线

- [ ] **回归缝验收**：客户端契约不变、应用侧零改动（Studio / Lite / Site）
- [ ] **e2e 场景回归**：课程目录 / 课时 / 班级 / 报名四类场景跑通
- [ ] **一致性守卫进 CI**：课程云 toolkit 钉版一致、键一致性测试常驻
- [ ] **文档同步**：两仓 CHANGELOG / API 参考 / data-model / 本路线图
- [ ] **第二消费者接入**：若第二个消费者先于回灌出现，按同一契约接入（回灌触发条件的另一半）

## 已完成（0.2.0）

- [x] toolkit go 定契约：确认 `go/v0.1.0-beta.1` 为统一契约基线（`Course` id/title/name/level/description、`Lesson` title/id/courseId/content），不加回 `status` / `sortOrder`
- [x] qtcloud-course provider 收口：课时列表按 ID 数值升序（修 beta.1 后顺序不确定），清 `sortOrder` 残留
- [x] 条件评估：qtclass 依赖 qtcloud-course 为底层的条件尚不成熟（键未统一、模型覆盖不足、写入面与稳定性未就绪），转入本四阶段
