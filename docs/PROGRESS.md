# 项目进度与交接记录（PROGRESS）

最后更新：2026-12-12（Asia/Shanghai）  
默认分支：main  
当前工作分支：docs/documentation-refactor  
审阅入口：[PR #1](https://github.com/duanmorningsir/research/pull/1)

## 1. 当前阶段结论

项目已有静态网页和公开数据采集技术原型，但尚未完成股票投研产品闭环。当前首要事项是完成文档治理审阅，再选择首个真实标的推进业务闭环，并评估持久化数据层。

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
| 文档治理 | 待审阅 | 文档已提交到 PR #1；当前 head 的 GitHub Actions build 检查通过，待用户审阅/合并 |
| 股票行情来源 | 待开始 | 尚未对目标股票源完成 runner 测试 |
| 标的相关资讯 | 待开始 | 尚未完成标的关联规则与来源验证 |
| 博主内容与字幕 | 待开始 | 平台访问、字幕、转录和授权逐项待验证 |
| Supabase PostgreSQL | 待验证 | schema、RLS、配额、备份恢复和跨运行写入未验收 |
| 定时生产采集 | 待开始 | 当前以手动触发为主 |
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

**边界：** 当前 research-web.yml 使用临时 SQLite，运行结束后删除；不是持久化数据库。页面快照是公开静态产物。实时发布需手动触发并选择 publish，尚无定时生产采集。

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

1. 文档重构 PR 尚未合并；GitHub Actions 的 build 检查已通过，但仍需用户审阅。
2. 尚未选择并验证首个真实股票行情源。
3. 当前公开 Pages 不适合展示私有笔记或未公开研究。
4. Supabase 尚未通过 RLS、服务端写入、配额、备份和恢复验收。
5. 第三方内容平台的访问、字幕获取、留存及再发布权限需逐个平台确认。
6. 定时任务上线前需验证持久化、配额、限频、失败告警和暂停策略。
7. AI 研究尚无输入证据、版本和引用链实现。

## 6. 下一步

- [ ] 完成 PR #1 的人工审阅并合并。
- [ ] 与用户确认首个股票标的及首位博主；若复用此前关注对象，先核对账号和来源。
- [ ] 对行情、资讯、博主来源做只读条款核验和 Actions runner 小样本测试。
- [ ] 设计并实现 instruments 和 source adapter 的最小业务模型。
- [ ] 单独评估 Supabase：配额、区域连通、RLS、备份/恢复和安全密钥。

## 7. 每次交接必须记录

记录日期/时区、分支、commit/PR、测试命令和结果、Actions/线上证据、未完成事项、阻塞原因、下一项优先任务及需用户确认的决策。不要只写“开发完成”，必须说明验收范围和证据。
