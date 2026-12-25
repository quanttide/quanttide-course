# CHANGELOG

## [Unreleased]

### 新增

- 课程云 provider：课程实体新增 `examples`（课程详情页示例：`title` / `action` / `url` / `note`，原 qtclass 侧车 `course/examples.json` 归位课程云）
- 课程云存储作为内容唯一事实源落地：qtclass `provider/v0.3.0` + `lite/v0.5.9` + `studio/v0.2.4` 同批发布并上线——qtclass 经 qtcloud-course API（`/courses` `/lessons`）读取内容实体，qtclass 桶只留应用侧侧车/班级/报名/任务；线上 `/qtclass/content` 5 课 / 24 课时、`/courses` 3 课；qtclass 桶旧 `course/{courses,lite-courses,lessons}.json` 与课程云桶旧 `source/` 素材归档后清理（备份 `_backup/2026-12-15/`）
- 数据维护链路收口：课程云 `deploy-provider.yml` 去掉自动 `seed --overwrite`（tag 只发服务）；`data/profile` 38 个非法 JSON 转义修复，`scripts/check-content.py` 增加档案 JSON 校验；qtclass 测试夹具与文档同步新模型

- 课堂上架白名单：qtclass provider `/content` 按侧车过滤（课程 `course-meta.online`、课时 `lesson-display` 存在且 `status=published`），无投影/draft 不下发；档案新增 12 条 vibe-coding 课时默认 draft（课堂 5 课 / 24 课时上架，Studio 仍看云全量）
- 真实数据迁移（经阿里云 CLI）：以 `data/profile` 档案为正本，课程云清理为 12 课 / 40 课时 / 226 场景 / 179 标准；`prod` 并入 `production-internship`、对外显示名统一 AI*；qtclass 新侧车上传（`course-meta` 12 条、`lesson-display` 36 条全部绑定 `lessonId`），cohorts/examples 外键迁成课程键；原对象备份 `_backup/2026-12-15/`；新增可重复脚本 `scripts/migrate-real-content.py`

- 统一业务建模 0.3.0 收口：课程云 provider 补写入面鉴权（qtcloud-auth admin）、ETag 护栏、外键/唯一性校验与读缓存，定版 `provider/v0.2.0`；toolkit 定版 `go/v0.1.0`；qtclass provider 回灌为聚合课程云实体 + 应用侧侧车（新布局 `course-meta.json` / `lesson-display.json`），旧课程文件退出事实源；父仓新增 guard CI（钉版一致 + 内容键一致性）

- 统一 qtclass 与 qtcloud-course 业务建模（ROADMAP 0.3.0）：阶段 1 键统一落地——`vibe-coding` 显示名统一「AI编程」、`prod` 迁 `production-internship`、`lessons`/`cohorts`/`examples` 外键改绑课程键；新增 `scripts/check-content.py` 与 provider 夹具一致性测试；阶段 2 决策落文档（元数据/`online`/微专业/课时正文归置，`level` 保留为标准字段并明确映射）

- 统一 provider 数据模型：qtcloud-course provider 钉 toolkit `go/v0.1.0-beta.1`，修课时列表顺序不确定（按 ID 数值升序）、清 `sortOrder` 残留，provider API 文档与 `data-model.md` 同步；`apps/qtclass` 指针同步远端 main（provider 已重写为仓内自持内容服务，不再依赖课程 toolkit，旧 alpha.3 迁移改动作废）

- 补 `data/roadmap`、`data/library`、`data/archive`、`data/history` 四个子模块（`quanttide-<资产>-of-course-development`），data 11 档位与 docs 6 档位补齐，README 子模块清单同步

### 变更

- 移除子模块 `apps/qtclass`（[quanttide/qtclass](https://github.com/quanttide/qtclass)）——量潮课堂不再挂在本域，README 子模块清单同步

- `data/profile`：**发 v0.1.1**——清理与平台重合的课程档案（只保留 `production-internship/`），修复 38 个 `index.json` 非法转义；打标签 `v0.1.1` 并创建 GitHub Release

- `apps/qtclass`：**Lite 主题与课时页对齐课程云 Lite 蓝色系**——主题变量改为深蓝 `#10356b`、背景 `#f6f7fb`、边框 `#e4e7ee`，课时页步骤编号、结果块、复制框、kicker、callout、阶段标签去橙色改蓝系；lite CHANGELOG 记入 Unreleased

- `docs/gallery`：**新增代表课时数据结构案例**——`lessons/lesson1-one-line-theme.md` 记录 `data/profile` 课时三件套、`index.json` 字段结构与运行时课程云实体、qtclass 展示投影的映射；移除 `course/big-data-practice.md`

- 移除子模块 `packages/quanttide-docs-toolkit`（与 `domains/quanttide-docs` 同仓多挂载，本仓不再保留），README 子模块清单同步

- 新增子模块 `apps/qtclass`（[quanttide/qtclass](https://github.com/quanttide/qtclass)）——量潮课堂，README 子模块清单同步

- `data/profile`：**发 v0.1.0**——补 `CHANGELOG.md`（首个版本：课程研发档案首次发布，生产实习三文档拆分、DevOps 课时2 迁入、syllabus 新增报名渠道与考核标准），打标签 `v0.1.0` 并创建 GitHub Release

- `data/profile`：**生产实习 syllabus 对接《从模糊中寻找方向》口径**——四周任务改为梳理产品体系发现问题 → 聚焦产品提正式 Issue → 提交 PR → 找外部用户验证业务价值；考核标准改为不设评分细则、唯一验收是符合企业生产真实需求、奖励主动澄清验收标准，并写入第三周 PR 不符合实际价值直接关闭、第四周三级代表大会与创始人二次审议的门槛；明确课程本身不设评分细则、由班级自行制定，四级评分保留为班级评分先例；新增报名渠道

- `data/profile`：**生产实习课程需求与意图各成一份文档**——`production-internship/requirements.md` 记企业侧六类生产问题、五项能力要求与三项待澄清边界，`production-internship/intent.md` 记四层教学意图、四项职能与 FDE 定位；README 列出三份文档入口，计划与规则仍以 `syllabus.md` 为正本

- `data/profile`：**生产实习课程说明分拆为独立文件**——Phase 结构、作业提交与评分、结课与证明、课时资料迁至 `production-internship/syllabus.md`（规划正本），`README.md` 只留课程简介与指向 syllabus.md 的入口

- `data/profile`：**第二大脑实操课从生产实习降级迁入 DevOps 工程**——`production-internship/lesson1-second-brain/` 用 `git mv` 迁至 `devops-engineering/lesson2-second-brain/`（课时序号重置为 2），`index.md`／`index.json` 标题改为“DevOps 工程 — 课时2：使用量潮第二大脑”；DevOps 工程 README 补课时索引，生产实习 README 与根 README 课程清单同步

- `docs/bylaw`：**新增课程评价标准章程**——章程仓落地 `courses/criteria.md`，18 条分五章：总则（对象退回章末检验与结课检验的执行与达成，目标与对象分离）、评价维度（检验执行、评审者外移、预判写定、不再误判）、评价准则（表述形式、表述依据、可指认、停止条件）、验证程序（程序援用课时章程、通过条件与四项验收）、附则（与课时章程分工、效力）；同仓名词与引号口径统一（判据更名评价准则、收尾轮更名章末检验与结课检验、引号改用弯引号），沉淀维护指南 CONTRIBUTING 与 AGENTS、README 补项目结构，index 与 myst 目录挂入口；bylaw 仓发 v0.1.0、v0.1.1

- `docs/handbook`：**评价标准重写为零上下文书面叙事**——按“成果为何不能证明学习 → 过程完备性的四类痕迹 → 弹性的保留 → 判断能力在验证中形成 → 修订工具”独立成文，通篇不引用、不解释章程，评价口径自含；README 定位句同步

- `docs/bylaw`：**新增课时评价标准章程**——章程仓落地 `lessons/criteria.md`，21 条分五章：总则（评价对象与术语定义）、评价维度（四维度达成/未达成判定）、评价准则（表述、表格、依据、完成边界与停止条件）、验证程序（三步、评审者外移、三方面考察与通过条件）、附则（与手册分工、效力）；index 与 myst 目录挂入口

- `docs/bylaw`：**新增课程研发章程仓库**——挂 `quanttide-bylaw-of-course-development` 到 `docs/bylaw`，收录课程领域的根本规则与治理约定（README、index、myst 配置与许可）

- `data/profile`：**vibe-coding 课件改为只留学员视角**——场景描述里含"教师"的句子整句不进课件，不再渲染教师视角的"难点／重点"块（数据仍留 json 供教案用），footer 改成给学员的一句话；16 份课件重新上传桶并刷 CDN，线上回读课件内"教师"零命中

- `apps/qtcloud-course/src/lite`：**AI编程课上架课程云 Lite，16 课时上线**——课时清单（OSS 桶根 `/catalog.json`，不入仓）由 5 条改为 16 条、`material` 一律指向各课时的学生课件 `index.html`，`modules` 改为四章（为自己／为熟人／为团队／为陌生人）、摘要按四章一线重写；课件按落位规则同步到桶 `courses/vibe-coding/lessons/`（no-cache），CDN 已刷新。回读：线上 `catalog.json` 16 条、16 个课件 URL 全 200、课程页"课时 · 16"全列、课时页 iframe 渲染正常（9 步 / 3 条提示词 / 6 条验收）。站点代码未变，本轮不发版

- `data/profile`：**vibe-coding 按 2026-12-13 方案重整，四章 16 课全部成教案**——第一章四课（照着做 → 换壳 → 换到真店 → 拿出去），原"自己设计"课去掉，门店经营看板与真实门店 ERP 合并为课时 3（`phase1-intro/lesson3-store-erp`，`phase2-realworld/` 撤），末课判据改为"找到真人来玩"、宣传册与发账号退为可选手段；第二章四课 2.1 需求 → 2.2 意图 → 2.3 规格 → 2.4 实现（impl），一课一轮真人反馈，越往后换的验证人越远；第三章四课 GitHub 协作——挑错→issue、认领→PR、评审→合并、外部反馈进团队流程（连连看，班级共用仓库、教师为维护者）；第四章四课开仓库 → 一对一找人 → 接住反馈 → 陌生人闭环，最后一环必须真实陌生人；每课内置"验证三步走"（自核有证据 → 换人上手 → 只改卡点复测），不单设验证课；全部课时补齐 `index.md`＋`index.json`，与教案三件套一致

- `apps/qtcloud-course`：**产品站桶改名 `qtcloud-course-admin` → `qtcloud-course-site`**（命名对齐同族 `-site` 后缀）。新桶建好后照搬旧桶的 12 个对象、网站托管（`index.html` / `404.html`）与 `Cache-Control: no-cache`；CDN 切源站按仓内惯例走私有回源——桶保持 private，加 `l2_oss_key`（`private_oss_auth=on`）与根路径改写 `^/$ → /index.html`，删掉不生效的 `oss_auth`、`set_req_host_header`（首次切换直接 403 的原因）；旧桶清空删除，`site/v0.1.3` Deploy Site 全绿，站点首页/404/静态资源/lite 全 200。资产清单 `qtcloud-asset` 同步改名

- `apps/qtcloud-course`：**业务数据全部出仓进 OSS**。lite `lite/v0.1.0-rc.5`——10 门课与四段分级整份搬到学员站桶根 `/catalog.json`（no-cache），站点 `loadCatalog()` 拉取、取不到不回退副本，构建产物里已无课程名；provider `provider/v0.1.4`——视频课时源改读数据桶 `source/vibe-coding/`、目录与生产实习内容改读 `source/catalog/*.json`（去 go:embed 与字面量），仓内 `data/` 删除，`deploy-provider.yml` 的 seed 去掉 `--dir`。两个 tag 均已发布，Deploy Lite / Deploy Provider 全绿，线上 `/catalog.json` 200、`GET /courses` 从空数组恢复为 15 门课

- `apps/qtcloud-course/src/lite`：**`lite/v0.1.0-rc.4`**——AI写作课示例分工改回（对齐课堂 `provider/v0.1.5` 口径）：课时 1 古代（皇城根下面摊 × 落难女帝，rc.3 误放的现代示例撤回，只留"改现代是课时 2 的事"）、课时 2 改现代（夜市面摊 × 落难女总裁，补"改到现代就是这三样"与两版一句话、现代版扩写段）、课时 3 改设定（撤回自由组合）；`lite.course.cloud.quanttide.com` 已刷新

- `apps/qtcloud-course/src/lite`：**`lite/v0.1.0-rc.3`**——AI写作课示例改现代夜市摆摊 × 落难女总裁上线（课件由 CI `sync-material.sh` 从 profile 仓拉最新）；另修发布阻塞：仓级补设 `ALIYUN_ACCESS_KEY_ID/SECRET`（组织级密钥已失效，`InvalidAccessKeyId` 卡死 Terraform Init）

- `data/profile`：AI写作示例改为**现代夜市摆摊 × 落难女总裁**（课时1、课时2 共用同一示例，体现同一套骨架换壳后叙事逻辑一致），自由组合两个元素移到课时3（与约束卡同时生效）；课时1 场景1 改"看示例挑两个元素"，课时2 换壳表原壳与换法同步改现代，README/index 课程表同步
- `apps/qtcloud-course/src/lite`：**`lite/v0.1.0-rc.2`**——AI创意清单 4 条改 6 条，加课时2.2（从一个情绪出发）与课时2.3（章末外检），摘要与模块同步阶段 2 口径
- `data/profile`：AI创意加课时2.3"章末外检 · 三个人，三种讲法"（`vibe-creating/phase2-realworld/lesson3-external-check`）——立住"每章结束都要过一轮外部检验"：第一章的门是课时3（问哪里看不懂、收交集），第二章的门是 2.3（问你自己怎么讲、收离散）；交前自修 → 三位没看过且非同学的人 → 只问三问 → 记原话 → 数几种讲法 → 只改谁都没接到的格，改一轮重发，并与第一章那轮并排对照
- `data/profile`：AI创意登记课时2.2"从一个情绪出发 · 发散、指认、展开"（`vibe-creating/phase2-realworld/lesson2-emotion-variants`）——题目取自群里的孤独感发散题，六场景按课堂实测的提示词链路写（一句原则只讲一次 → N 种不同 → 序号 + 动词指认展开 → 换载体只放宽一个自由度 → 批量出图 → 补自己的经历）；验收加硬判据"只看图的人读出不同答案才算展示"
- `data/profile`：AI创意加课时2.1"展示而非告知 · 从头讲一个故事"（`vibe-creating/phase2-realworld/lesson1-show-not-tell`）——题目取自 AI创意群本节课作业原话，六个场景：找遮字也读得懂的人类作品 → 让 AI 画同一件事并抄下它塞的解释 → 逐条划掉多余的告知 → 自己定人物情境转折排 4 页 10 格 → 逐格只留展示 → 拼成"人类作品／AI 作品／划掉／我们的漫画"四格发出去
- `apps/qtcloud-course/src/lite`：**`lite/v0.1.0-rc.1`**——AI创意清单加第四条课时（课时2.1，课程服务未灌，先走课件 iframe），摘要与模块补"展示而非告知"
- `data/profile`：AI创意加课时3"拿出去 · 找三位读者看你的漫画"——结构对齐写作课课时5：自己先当读者通读、找三位身份不同的读者、只问三问、记原话不辩论、取交集定三处、改一轮重发，带课件 `index.html` 与验收标准
- `data/profile`：生产实习档案补"作业提交与评分"一节——按群里最新《作业相关细则》写清提交渠道与形式（发在群里、飞书在线表单交一份飞书在线文档）、节奏（第一周四个测评做完一个交一份，共四份）、截止（每周日晚 20:00 前，提前两天 @全体）、延期（2–3 天，不扣分）、四级评分与优秀作业参考，以及长效问题表格的 1–2 天回覆；"课时资料"改为实况（四周课时尚未成课件，Lite 只上课程页）
- `apps/qtcloud-course/src/lite`：**`lite/v0.1.0-beta.15`**——AI创意清单加第三条课时（课程服务未灌，先走课件 iframe），课程摘要与模块补"读者反馈"；生产实习课程页摘要同步作业口径（截止、延期与四级评分）
- `apps/qtcloud-course/src/lite`：**课时页改为一次一个场景**（`lite/v0.1.0-beta.13`）——原来整课场景竖排成一长页，现在一次只显示一个，点"做完这一步，下一步"推进，走完最后一个场景进收尾屏看验收标准；顶部一根分段进度条 + "第 N / M 步"，"← 上一步"可回退
- `apps/qtcloud-course/src/site`：**`site/v0.1.2`**——版本序列接回 `0.1.1` 之上（`0.1.0-alpha.1~4` 是误用的低版本号）
- `apps/qtcloud-course/src/cli`：**`cli/v0.1.1-alpha.1`**——版本越过 crates.io 上 7 月的 `0.1.0`，包描述改为当前职责（读写课程服务）；注意 `cargo install` 默认仍装 `0.1.0`（cargo 跳过 pre-release），要装新版得 yank 老版本或发稳定版
- `apps/qtcloud-course`：**清过时资料 + 修 lite 课件上传 bug**——删 341 行的 `workflow.md`（讲已不存在的六级树 Studio）、重写 `docs/dev-guide/index.md`（7 条死链 + 6 个不存在的模型文件）、重写 `architecture.md` 与 `src/site/README.md`、仓根 README 四行技术栈全改并补 lite 一节、`roadmap.md` 按真实基线重写；`deploy-lite.yml` 课件重传不再把 `dist/` 前缀写进桶路径，并清掉桶里 34 个 `dist/` 与 22 个 `preview/` 孤儿对象
- 课程服务：5 门 0 课时的课从 `published` 降 `draft`（`career-development`、`course-development`、`data-engineering`、`english-language`、`vibe-working`）
- `apps/qtcloud-course/src/site`：**站点砍到一句话、一张图、一个入口**（`site/v0.1.0-alpha.4`）——删"内容怎么走"（服务 / 桶 / CLI 属内部环节）与页脚（平台组件与版本属开发侧），全页 51 字
- `apps/qtcloud-course/src/site`：**站点回到宣传站定位**（`site/v0.1.0-alpha.3`）——列具体课程是学员站的活，删掉课程册点阵与 `gen-courses.mjs`，改成一屏"一门课"结构示意（课程 ▸ 课时 ▸ 场景 + 验收标准），全页 147 字
- 课程服务清掉旧 seed 残留：删 `prod`（20 课时）、`knowledge-work`、`big-data-intro` 三门孤儿课程与 `vibe-coding` 的 `less-1/less-2`、`data-engineering` 的 `less-7/less-8`，共 3 门课 / 28 个 `less-N` 课时 / 29 场景；清理后 11 门课 / 8 课时 / 36 场景，与 `data/profile` 的 11 个课程目录、8 个课时目录逐一对应
- `apps/qtcloud-course/src/site`：**站点按"课程云管课程"重做**（`site/v0.1.0-alpha.2`）——删掉照 qtcloud-product 抄来的"五组件四段进度条"与"串行四站发布图"（本仓是五个 scope 各自 tag 各自出口），平台组件降到页脚一行；内容链四段改三段（删"交付"与"救援方案"，后者场景实体里没有）；课程册改点阵，一格一个课时、长度即课时数，学员站有内容的课名可点；数字由 `scripts/gen-courses.mjs` 从课程服务生成 `src/data/courses.json`；反思归档 `docs/dev-guide/design-reflection-2026-12-06.md`
- `apps/qtcloud-course`：**产品级版本起点 `0.1.0-alpha.1`**（新建 `VERSION`）——站点产品站按此版本发布（`site/v0.1.0-alpha.1`），站点版本卡读它
- `apps/qtcloud-course/src/site`：**站点从单页改为 Vite + React 工程**，脚手架对齐 `qtcloud-product` 的 site——四屏各自一个组件与样式（数字 / 内容链 / 各端进度 / 发布顺序），进度图与发布图画成 SVG 并带窄屏紧凑版；新增 `scripts/gen-versions.mjs` 读仓内 package.json / Cargo.toml / pubspec.yaml / CHANGELOG 生成 `versions.json`，site 与 lite 吃同一份，版本不再两处手抄；`deploy-site.yml` 改为 npm ci → lint/test → build → 上传 dist → 刷 CDN
- `apps/qtcloud-course/src/lite`：课程清单页脚加版本行（学员站与课程站点各自版本，同源读取），并回指 https://course.cloud.quanttide.com/
- **"整理设计：一屏一件事"覆盖全部课时**（`lite/v0.1.0-beta.10`）：除 AI编程五课外，AI创意两课（重排分镜、收焦点）、职场入门（整理简报、整理名片）、课程研发（整理课程图）上了站；飞书协作、GitHub 协作、第二大脑、Zed 环境搭建的场景数据同步进课程服务（36 场景）
- AI编程课五个课时新增"整理设计：一屏一件事"步骤（`lite/v0.1.0-beta.8`）：课时 1-3 与门店看板在实操（或拆解设计）之后插 5 分钟阶段，课时 4"拿出去"在课外执行加"排册"，五课时各补一条验收；思想是渐进式披露——像拍电影一样把访问路径分成有先后的几幕，一屏只讲一件事、只留一个主按钮，不加新功能只重排
- `apps/qtcloud-course`：产品站上线 **https://course.cloud.quanttide.com**（`site/v0.1.1`）——复用 2026-08 已存在的桶与 CDN（重复建域会报 `DomainAlreadyExist`，故 `deploy-site.yml` 只做上传与刷新，资源待 `terraform import` 纳管）；单页 no-cache、改文案重发 `site/*` tag 即生效
- `apps/qtcloud-course`：修 CDN 证书过期——该域名原挂 `quanttide-wildcard-20260823` 证书（2026-11-21 到期），HTTPS 已两周不可用；重签 `course.cloud.quanttide.com`（到期 2027-03-05）并加 `reloadcmd` 自动续期，同时开 `https_force`（HTTP 301 → HTTPS）
- `apps/qtcloud-course/src/site`：课程云产品站（单页静态 HTML，无构建）——首屏一句话 + 唯一入口"进去看课"；"现在有什么"用线上服务当前返回的真实数字（14 门课 / 36 课时 / 59 场景 / 27 段可读正文 / 11 条验收，并注明 36 个课时里只有 10 个有正文）；"内容怎么走"四层（内容 / 服务 / 端 / 交付）；"各端做到哪了"四段进度 + 版本；"版本从哪出去"渠道树，npm 与桌面版画成虚线未做。视觉沿用 product.cloud.quanttide.com（暖白底、墨绿标题、金棕点缀、细边框卡、胶囊、圆角进度条）
- `apps/qtcloud-course/docs/dev-guide/roadmap.md`：记下技术栈决策——studio 保持 Flutter（一库覆盖 macOS/Windows/Linux/Web，桌面端直读写 `data/profile` 正本），provider 与 cli 计划换 TypeScript 但**未开工**；收益定义为"把内容模型搬进编译期"，顺序是先加 toolkit 的 TS 模型包、再搬 provider（dump 逐字段比对为验收判据）、最后搬 cli（阻塞在 `quanttide-agent` 缺 TS 实现）
- `apps/qtcloud-course`：**CLI 接入课程服务**（`api` 子命令）——`courses` / `lessons <course>` / `scenes <lesson>` / `criteria <lesson>` 读，`get` / `put` / `delete` 单实体读写删；`put` 打印服务端保存后的实体。`ProviderClient` 按当前 API 重写（去 `/v1` 与 `/programs`），README 的 `import`/`export`（代码里早已不存在）换成 `api` 用法；顺带清掉 cargo fmt / clippy 既有 lint 债
- `apps/qtcloud-course`：provider 0.1.1-alpha.7 修两处——`PUT /lessons/{id}` 更新自己时不再 409（唯一性检查排除自身），`seed --profile` 跳过 `.git` 等点开头目录（此前把版本控制目录当成课程建进了存储，已用 CLI 删掉线上脏数据）
- `apps/qtcloud-course`：**provider 数据与镜像分离**（0.1.1-alpha.6）——镜像只跑服务、不带课件数据；内容由 `seed --profile` 从课件事实源写入数据桶（OSS），部署流程在 Terraform Apply 后装载（`Load course content into OSS`）。顺带：CORS 放行站点跨源读、seed 固定课时 ID（`<课程目录>-<课时目录>`）与 `--overwrite` 重灌、课程按 ID 复用不改名
- `apps/qtcloud-course`：**lite 课时正文接入课程服务**（beta.7）——有内容实体的课时按实体渲染（场景正文、卡住时的救援方案、场景级/课时级验收、判定方式与失败处置全部来自 API），无结构化源的成品课件仍整页嵌入 iframe；生产实习补挂 profile 已有课时"使用量潮第二大脑"，课程页不再空态
- `quanttide-course-toolkit`：模型补内容承载（go/v0.1.0-alpha.4）——Scene 加 `body`（正文）/ `fallback`（救援方案）/ `sortOrder`（场景顺序），Lesson 加 `method` / `onFail`（验收配置）；契约 Schema + Fixture 同步，go/python/dart 三语言跟进

- `data/profile/vibe-creating/`：课时1 加第 4 步"文字检查与精简"——AI 默认出图是文字配图（字幕、旁白替故事说话），出完图强制 AI 再思考一轮：遮住画面文字看故事还读不读得通，能用画面说的文字删掉、非留不可的对话压成一句；场景重排为 5 步（保存与发布变 Scene 5），验收标准补一条，`index.md`/`index.json`/课件三处同步
- `apps/qtcloud-course`：AI创意 summary/modules 同步为五步（补"文字瘦身"）

- `apps/qtcloud-course`：lite 链接去 `#`——hash 路由改路径路由（课程页 `/courses/<slug>`、课时页 `/lessons/<课程>/<课时>`），深链接靠 OSS `error_document = index.html` 兜底（IaC 已配，未改）

- `data/profile`：结构与规则正本移到 README（层级树、课时文件构成、课件统一 `index.html`、上架路径规则、`index.html` 两种身份的区分）；CONTRIBUTING 只留基本动作与验收，结构章节改为指针；各课程 README 补一行非常规文件说明，删死链 blueprints 段

- `apps/qtcloud-course`：lite 取消学员端（qtclass）外链，改站内完整入口——hash 路由三页（清单 `#/` → 课程页 `#/courses/<slug>` → 课时页 `#/courses/<slug>/lessons/<课时>`，课时页内嵌课件正文）；课程数据补全 `lessons[]`，AI编程 5 课时、AI创意 2 课时，共 10 份课件随 `sync-material.sh` 上站（此前只有第一课时）

- `data/profile/vibe-creating/`：氛围创作课程成课时——课时1"完整制作你的第一部漫画"（小说 → 4 页 10 格漫画草稿，工具元宝，按 AI 创意群最新教学方案拆四场景），旧 `hello-world.html` 移为课时2"关键格"并改名 `index.html`；两课时均补 `index.md`/`index.json` 双格式（场景 + 异常分支 + 验收标准），课程 README 补课时索引
- `apps/qtcloud-course`：AI创意 课件指针改指课时1（`courses/vibe-creating/lessons/lesson1-hello-world.html`），summary/modules 同步为新产线四步

- 移除子模块关联 `apps/qtclass`（quanttide/qtclass）：学员端不再挂在本域，课程未来先上架 `qtcloud-course-lite` 预览
- 移出重复技能 `.agents/skills/devops-release`：唯一正本在 qtcloud-github 仓 `assets/skills/qtcloud-github-release/`
- 实验室子模块改名：`examples/default` → `examples/quanttide-course-lab`（仓 quanttide-laboratory-of-course-development → quanttide-course-lab）


- 移除临时的 `apps/qtcloud-learn` 子模块关联：学习云挂载以领域仓库（domains/quanttide-learn）为准，避免同仓多副本漂移

### Added
- 注册子模块 `apps/qtcloud`（quanttide/qtcloud，量潮云门户与 lite；与 quanttide-work、quanttide-devops、quanttide-meta、defaults/quanttide-tech 同仓多挂载）
- 注册子模块 `packages/quanttide-docs-toolkit`（quanttide-docs-toolkit，文档工程工具包，与 `domains/quanttide-docs` 同仓多挂载）
- `data/profile/data-engineering/`：新增数据工程课程需求文档，包含课程背景、现状、需求要点及下一步工作规划

### Changed
- `apps/qtcloud-course`：provider 持久化从 SQLite 更换为对象存储（OSS）——解决 FC 无持久化问题（容器回收数据仍在）
  - 新增 `OSSStore[T]`（internal/store/ossstore.go）：与 SQLiteStore 同接口（List/Get/Create/Update/Delete/NameExists/ListWhere/SetID），每表一个对象（programs.json 等全量实体列表），懒加载 + 写时全量覆盖原子写；对齐 qtcloud-crowd 的 OSS store 模式（aliyun SDK + QTCLOUD_OSS_* 配置前缀）
  - 新增配置 `QTCLOUD_COURSE_STORE=oss|memory`（默认 memory 测试）；移除 SQLite（DB_PATH）分支与 modernc.org/sqlite 依赖
  - seed/seed-catalog 同步迁移：`QTCLOUD_COURSE_STORE=oss` 写入 OSS（Dockerfile 启动时先 seed 再起服务），默认 local 本地文件验证
  - 新增 OSS store 单测（mock OSS server，对齐 qtcloud-crowd oss_test）：CRUD/持久化/ListWhere/SetID/快照格式
  - terraform：新增课程数据 OSS 桶 + FC 环境变量注入（QTCLOUD_COURSE_STORE/QTCLOUD_OSS_*）

### Added
- `apps/qtcloud-course`：验收标准模型（provider v0.1.1-alpha.2）
  - Lesson/Scene 加 `Acceptance{criteria, method, on_fail}`（课时总验收 + 场景级每步判定，两层同构；Course 不加——课程完成 = 课时全过）

## [0.1.1] - 2026-07-14

### Added
- `apps/qtcloud-course`：新增 Flutter Studio 客户端（`src/studio`），版本迭代至 v0.0.5
  - 四级 CRUD（Program/Course/Phase/Lesson 新建/编辑/删除）
  - 发布/下架功能
  - JSON 导入/导出（双轨互通）
  - Sidebar 导航重构（底部导航 → 左侧导航）
  - PreviewScreen 试听预览页
  - GUI 自动化测试套件
- `apps/qtcloud-course`：新增 Go provider 服务端
- `apps/qtcloud-course`：新增 CLI 工具（blueprint 子命令）
- `docs/gallery`：新增案例集子模块（多个客户案例分析）
- `docs/specification`：新增规格文档子模块（考核、Assignment 等）
- `data/context`：新增课程研发上下文子模块
- `data/intention`：新增产品意图子模块
- `data/journal`：新增开发日志子模块
- `data/brochure`：新增课程研发宣传册子模块（quanttide-brochure-of-course-development）
- `docs/tutorial`：新增 Vibe Coding 教程子模块
- `examples/default`：新增课程研发实验室（Rust/Python/Go 模拟程序）
- `data/profile/git/`：Git 课程蓝图（分布式 vs 集中式，2 课时）
- `data/profile/docker/`：Docker 课程蓝图（镜像 vs 容器，2 课时）

### Changed
- `docs/specification`：多次重构，统一实体命名、精简 AssessmentType、目录重组
- `data/context`：补充开发者画像、产品愿景、AI 反思笔记
- `data/intention`：按场景重组，降级技术细节，聚焦产品设计
- 主仓库 CHANGELOG 补全 v0.1.0 以来的全部变更

## [0.1.0] - 2026-07-04

### Added
- 课程领域仓库结构，以子模块组织应用、工具、素材与文档
- `apps/qtcloud-course`：课程云应用，含无状态 CLI（`blueprint` 子命令，`--input-path`/`--output-path` 参数）
- `data/profile/git/`：Git 课程蓝图（分布式 vs 集中式，2 课时）
- `data/profile/docker/`：Docker 课程蓝图（镜像 vs 容器，2 课时）
- `docs/essay`：课程研发随笔（含《课程蓝图》一文）
- `docs/tutorial`：课程研发教程（含蓝图方法论文档）
- `examples/default`：课程研发实验室（Rust，通过 quanttide-agent 调用 DeepSeek）
- `.agents/skills/devops-contract`：发布管理技能
- `.gitmodules` 子模块管理机制
- CC BY 4.0 许可证

### Removed
- `assets/courses/big-data`：子模块已移除
