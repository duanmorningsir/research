# 项目进度与交接记录（PROGRESS）

最后更新：2026-12-17（Asia/Shanghai）
默认分支：main  
当前工作分支：`codex/pages-public-creators`

文档基线：[已合并的 PR #1](https://github.com/duanmorningsir/research/pull/1)

## 1. 当前阶段结论

Pages 候选版本保留市场工作台首页，新增「博主更新」入口。公开目录覆盖三个平台各一位博主的 65 条帖子和视频链接，随站点发布更新。待 PR 审阅及 Pages 线上验收。

首个真实标的确认为黄金。黄金详情区已接入美元参考报价与一条世界银行黄金相关资讯。历史日线和实际博主观点是本轮剩余验收项。

## 2. 状态总览

| 工作项 | 状态 | 证据/缺口 |
|---|---|---|
| GitHub 仓库、Actions、Pages | 已验证 | 仓库工作流和 Pages 站点存在 |
| Vue 3 + Vite 子路径构建 | 已验证 | 当前页面线上可访问 |
| ECB EUR/USD XML 采集 | 已验证（最小范围） | 成功/失败演练/重跑见 VALIDATION_LOG |
| Federal Reserve RSS 采集 | 已验证（最小范围） | 成功/失败演练/重跑见 VALIDATION_LOG |
| SQLite 样本管道 | 已验证 | 幂等、版本、单源失败和恢复测试 |
| 临时 SQLite 实时试点 | 已验证（单次/重跑） | 两源重跑新增 0 条；不是跨运行持久化 |
| 静态快照导出与 Pages 发布 | 已验证（试点） | 实时快照和线上页面验收见 VALIDATION_LOG |
| 工作流拆分 | 待验证 | 已合入 `main`，独立 CI 与 Pages CD 已通过，实际定时采集及自动发布待验证 |
| 文档治理 | 已验证 | PR #1 已合并，main 构建通过 |
| 黄金参考报价 | 待验证 | 云实例通过真实报价与重跑，历史日线需单独接入 |
| 多市场日线 | 已验证（取样） | Actions 取得 Au99.99、600519、AAPL 各 9 条日线，统一字段。授权与页面接入待验收 |
| 标的相关资讯 | 待验证 | 已核验一条世界银行资讯的标题、日期、黄金关联和原文链接 |
| 博主动态订阅 | 已验证（单次取样） | Actions 通过 `rsshub-private` 获取指定账号 12 条有链接和发布时间的动态。黄金观点与字幕待验证 |
| Supabase PostgreSQL | 待验证 | PR #4 增加专用写入身份和列权限，托管项目、跨 Actions 写入、配额及托管恢复待验收 |
| 公开快照定时更新 | 已验证（定时链路） | 12 月 17 日定时写入 `pages-data` 的 `9cc3642` 后，Pages 发布成功。[采集](https://github.com/duanmorningsir/research/actions/runs/49966564988) · [发布](https://github.com/duanmorningsir/research/actions/runs/49966606526) |
| AI 投研分析 | 待开始 | 尚未接入持久化输入与报告版本链 |
| Notion 迁移 | 待开始 | 尚无数据盘点和样本对账证据 |
| 贾维斯接入 | 待验证 | 尚未完成实际连接、只读及受限写入验收 |

## 3. 已完成技术原型

- Python 采集 ECB 日频 EUR/USD 参考汇率和 Federal Reserve 官方 RSS。
- 保存采集批次、来源运行、记录版本和批次关联。
- 固定样本验证重复导入幂等、单源失败、恢复和数据修订版本。
- 导出只读 JSON 快照。
- Vue 页面展示汇率序列、新闻源链接、批次和来源证据。
- GitHub Actions 构建并部署 GitHub Pages。

**边界：** 采集使用临时 SQLite，运行结束后删除。独立的 `pages-data` 分支保存成功的公开 JSON 快照。多市场行情样本、博主内容和私有研究的跨运行持久化仍待验收。

## 4. 文档重构交付

分支：`docs/documentation-refactor`

新增：
- `AGENTS.md`：仓库级 AI 开发、安全、数据质量和交接规范。
- `README.md`：项目入口、当前实现和文档导航。
- `docs/PRODUCT_SPEC.md`：产品定位、模块需求和首个业务闭环验收。
- `docs/ARCHITECTURE.md`：当前实现与目标架构、数据流和公开/私有边界。
- `docs/DATA_MODEL.md`：多资产领域实体、时间/版本/单位规范。
- `docs/DATA_SOURCES.md`：数据源注册表和接入验收流程。
- `docs/UI_SPEC.md`：页面信息架构、图表和状态展示规范。
- `docs/OPERATIONS.md`：测试、Actions、Pages、安全和恢复手册。
- `docs/DECISIONS.md`：已确认决策及理由。
- `docs/VALIDATION_LOG.md`：历史测试与线上验收证据归档。

保留：
- `docs/PROJECT_PLAN.md`：精简为目标、边界、阶段和里程碑。
- `docs/OPEN_SOURCE.md`：保留候选只读调研，增加许可证、版本和采用门槛。

## 5. 当前阻塞与风险

1. Au99.99 日线已取样，公开展示权待核验。它是人民币/克，与现有美元金价保留为独立序列。
2. 已获取指定 B 站账号的动态订阅。黄金相关原帖、可展示字段和观点仍待核验。
3. 当前公开 Pages 不适合展示私有笔记或未公开研究。
4. Supabase 尚未通过 RLS、服务端写入、配额、备份和恢复验收。
5. 第三方内容平台的访问、字幕获取、留存及再发布权限需逐个平台确认。
6. 定时任务上线前需验证持久化、配额、限频、失败告警和暂停策略。
7. AI 研究尚无输入证据、版本和引用链实现。

## 6. 下一步

- [x] 完成 PR #1 的审阅并合并。
- [x] 确认首个标的为黄金和指定的 B 站动态主页。
- [x] 黄金页 PR 已合入，Pages CD 通过。
- [ ] 接入有明确展示权限的黄金日线。核验已取样动态的黄金相关性与可用字段，再验收博主观点。
- [ ] 完成 PR #4 权限回归和审查，再验收托管 Supabase 的跨运行读写、配额、区域连通和恢复。

## 7. 本地接手核对（2026-12-12，Asia/Shanghai）

- 本地 `main` 与 GitHub `main` 均为 `f6ba39e`。黄金页和工作流拆分已合入，最近一次 [Pages CD](https://github.com/duanmorningsir/research/actions/runs/48980183550) 成功，[站点](https://duanmorningsir.github.io/research/) 返回 HTTP 200。定时采集与自动发布仍待实际调度证据。
- Supabase 黄金报价隔离试点保存在 [PR #4](https://github.com/duanmorningsir/research/pull/4)（`origin/feat/supabase-isolated-pilot`，`03ba58a`），尚未合并。[Research CI](https://github.com/duanmorningsir/research/actions/runs/48982908129) 通过。PR 记录了隔离 PostgreSQL 的迁移、幂等、版本保留和恢复演练，托管 Supabase 尚待验收。
- PR #4 针对[两条权限审查意见](https://github.com/duanmorningsir/research/pull/4#pullrequestreview-6313244811)新增迁移和真实连接回归。Actions 使用专用非 owner 登录角色，`INSERT` 限于报价字段，入库时间由数据库生成。既有 `service_role` 表权限随迁移撤回。
- 已将 GitHub 环境 `supabase-pilot` 的部署分支限制到 `main` 并回读确认。环境已有旧 `SUPABASE_PILOT_DB_URL` 和 `SUPABASE_PILOT_PROJECT_REF`。托管验收前在专用测试项目应用版本化迁移、设置写入角色密码，并配置新的 `SUPABASE_PILOT_WRITER_DB_URL`。修复经审查合入后，依次执行 `initial`、`replay`，保留运行链接和跨运行回读证据。[操作步骤](../supabase/README.md)
- 本地默认 Python 3.10 执行 `python -B -m unittest discover -s tests -v` 得到 11 通过、1 失败，黄金样本的 `Z` 时间戳无法被该版本的 `datetime.fromisoformat` 解析。Python 3.12 复跑受当前 Windows 沙箱临时目录权限阻塞。

## 8. 每次交接必须记录

记录日期/时区、分支、commit/PR、测试命令和结果、Actions/线上证据、未完成事项、阻塞原因、下一项优先任务及需用户确认的决策。不要只写“开发完成”，必须说明验收范围和证据。

## 9. 黄金报价接入 Supabase

- 现有公开采集流程写入并回读 Gold API 的 XAU/USD 参考价，再发布 Pages 快照。黄金卡片显示来源更新时间和 Supabase 首次入库时间。
- 接入范围限于现有单点公开报价。[真实采集](https://github.com/duanmorningsir/research/actions/runs/48994287382)和[公开发布](https://github.com/duanmorningsir/research/actions/runs/48994314468)通过。采集、数据库写入或回读校验失败时保留上次成功快照。

## 10. 投研工作台前端改造

- 首屏展示现有公开数据中的黄金报价与 ECB 汇率走势。下方按类别浏览资讯，并可展开各来源的状态和采集证据。[页面规范](UI_SPEC.md)
- 汇率图复用 uPlot，导航和操作图标复用 Lucide Vue。黄金卡片使用生成的装饰性金条图片。现有数据采集、Supabase 入库与 Pages 快照接口沿用。
