# 测试与验收记录（VALIDATION_LOG）

本文件只记录可回查的真实测试证据。测试范围有限时，必须明确限制；计划、推断和未经运行验证的内容不得写成通过。

## 1. 状态定义

- **通过**：满足列出的验收条件，并附运行/提交/线上证据。
- **部分通过**：链路的部分环节通过，仍有明确缺口。
- **失败**：未满足验收条件。
- **未执行**：尚无真实测试。

## 2. P0-03：GitHub Actions 数据源连通性

日期：2026-12-12（Asia/Shanghai）  
工作流：[p0-data-source-probe.yml](../.github/workflows/p0-data-source-probe.yml)  
验证提交：[417ab16](https://github.com/duanmorningsir/research/commit/417ab16efb47a16071ea677002737ab267b8647e)

| 验证 | runner 开始时间 UTC | ECB 日频 EUR/USD | Federal Reserve RSS | 结果 |
|---|---|---|---|---|
| 正常采集 | 2026-12-11 17:16:18 | HTTP 200，65 条，855 ms | HTTP 200，20 条，74 ms | 成功 |
| 故障演练 | 2026-12-11 17:16:23 | 请求前模拟 HTTP 503，无汇率输出 | HTTP 200，20 条，43 ms | 预期失败，退出码 1 |
| 同次运行重跑 | 2026-12-11 17:17:05 | HTTP 200，65 条，732 ms | HTTP 200，20 条，42 ms | 成功 |

运行记录：
- [正常采集](https://github.com/duanmorningsir/research/actions/runs/48834332368/attempts/1)
- [故障演练](https://github.com/duanmorningsir/research/actions/runs/48834343562/attempts/1)
- [重跑](https://github.com/duanmorningsir/research/actions/runs/48834343562/attempts/2)

样本检查：ECB 样本公布日 2026-12-11，EUR/USD = 1.082，与 ECB 页面 1.0820 一致。Fed RSS 条目具备带时区发布时间和官方 HTTPS 链接。日志只保留计数和采集元数据，不保留标题/正文。

限制：证明两个指定端点在该次 runner 的最小连通与解析，不证明持续可用、股票行情源可用、授权存储或可再发布。Actions 日志曾显示 checkout Node.js 运行时迁移提示，需后续关注。

## 3. P0-04：SQLite 固定样本与幂等管道

日期：2026-12-12（Asia/Shanghai）  
测试：[test_p0_data_pipeline.py](../tests/test_p0_data_pipeline.py)

测试覆盖：
- 首次导入新增 2 条汇率和 1 条资讯版本；
- 重复导入新增 0 条版本，仍可按批次回读；
- 单源损坏时记录 ParseError，保留该源上次成功批次，另一来源继续入库；
- 恢复后重跑新增 0 条；
- 同一汇率修订后新增一个版本，旧批次仍能读取旧值；
- 快照导出对失败来源使用最近成功版本并显示本次失败状态。

云端试点实时入口：2026-12-12 07:38 UTC，在同一新 SQLite 数据库连续运行两次 `--live`。两次均退出 0；两源每批 HTTP 200，ECB 65 条、Fed RSS 20 条；首批新增 85 个版本，第二批新增 0；SQL 回读确认两个批次关联的版本集合一致。

限制：SQLite 文件仅在当前试点运行环境存在，不跨 Actions 运行持久化；尚未验证 Supabase 或其他托管数据库。

## 4. P1：采集快照与 Pages 发布原型

日期：2026-12-12（Asia/Shanghai）  
工作流：[research-web.yml](../.github/workflows/research-web.yml)

- Vue 页面读取 SQLite 导出的静态 JSON。
- 展示 EUR/USD 日频参考汇率、Fed RSS 官方新闻稿链接、来源状态、采集时间、批次和输入哈希证据。
- 实时快照入库时间：2026-12-12 07:54:45 UTC；ECB 65 条，Fed RSS 20 条，两源 HTTP 200。
- Pages 部署记录：[Actions run 48949428680](https://github.com/duanmorningsir/research/actions/runs/48949428680)。
- 线上页面：[投研工作台](https://duanmorningsir.github.io/research/)。
- 线上 /research/ 返回 HTTP 200；刷新后资源、快照和来源证据锚点可加载；抽查官方来源及两条新闻原文链接 HTTP 200。

限制：该页面是技术验证原型，不是股票业务闭环；数据快照为公开静态产物；当前手动触发发布；不能展示私密研究。工作流每次创建临时 SQLite，运行结束后不持久化。

## 5. 黄金投研页试点（2026-12-12，Asia/Shanghai）

- 在云实例对同一个临时 SQLite 连续运行两次 `python3 -B scripts/p0_data_pipeline.py --db "$tmp_dir/p0.sqlite" --live --include-gold`。Gold API 与世界银行资讯均为 HTTP 200，分别取到 1 条报价和 1 条资讯，第二批两源新增均为 0。
- Gold API 的公开主页以每盎司显示同一报价，采集保留原始价格和来源更新时间。历史接口需要 API key。世界银行 Pink Sheet 月均金价仍是评估中的候选，原始基准的再发布条件尚未核清。
- B 站主页响应 HTTP 200，页面标题为“验证码_哔哩哔哩”。页面显示受限状态和指定主页入口，实际观点待核验。
- `python3 -B -m unittest discover -s tests -v` 通过 5 项，覆盖黄金重放、无效报价、旧数据回读及原有采集行为。Vite 正式构建通过。Chromium 验证了 `/research/#gold` 刷新、原文链接、375 px 布局和旧报价提示。

## 6. AKShare 日线与 RSSHub 试验（2026-12-12，Asia/Shanghai）

[本次 Actions](https://github.com/duanmorningsir/research/actions/runs/48972645930) · 实测代码 `ae1ac00`。

- `daily-market-probe` 通过。AKShare 1.20.77 依据 2026-12-01 至 2026-12-11 交易日范围取样。上金所 Au99.99、新浪财经沪市 600519 和美股 AAPL 各 9 条。统一接口校验正数、OHLC 高低价关系、交易日去重与区间，输出币种、单位、源时区和复权口径。公开日志仅记录元数据与条数。
- 新浪财经两条股票适配器在云实例和目标 runner 均通过。东方财富候选在云实例返回非预期响应，未作为本轮股票源。
- `rsshub-probe` 独立失败。Docker 镜像实例启动后匿名请求指定动态路由返回 503，未获得可核验订阅。公共测试实例另返回 403 及使用限制说明。该结果不足以确认 Cookie 为必须项。
- Python 测试 8 项通过。此轮是来源与字段校验，公开展示授权、行情交叉核对和长期可用性仍待验收。
- 登录态增量验证使用 `rsshub-private` 的 Secret，在 [Actions 48975272806](https://github.com/duanmorningsir/research/actions/runs/48975272806) 返回 HTTP 200。订阅归属核对为 `3493095180077757`，共 12 条动态，12 条均有 B 站链接及带时区的发布时间。记录仅包含状态和条数，尚未核验黄金相关性、观点或字幕。

## 7. 当前尚未执行的验收

| 项目 | 状态 | 通过条件 |
|---|---|---|
| 股票行情源公开使用 | 未执行 | 已取样历史 OHLC，仍需同口径交叉核对、授权检查及成交量口径确认 |
| 标的相关资讯持续更新 | 未执行 | 自动发现新文章，核对标的关联、去重及原文链接 |
| 博主持续更新、观点与字幕 | 未执行 | 登录态单次订阅已通过，仍需核验黄金相关内容、持续更新和可用字段 |
| Supabase 持久化 | 已验证（隔离试点） | 迁移、跨运行读写和试点 RLS 已通过。托管备份恢复、配额、生产采集待验收 |
| 定时生产采集 | 未执行 | 配额/频率/告警/暂停/持久化验收后启用 |
| AI 研究 | 未执行 | 输入证据、引用、版本、反证和不确定性可追溯 |
| Notion 迁移 | 未执行 | 样本对账、幂等、失败清单和回滚通过 |
| 贾维斯连接 | 未执行 | 最小权限只读、受限写入、读回和撤权测试 |

## 8. 工作流拆分验证（2026-12-12，Asia/Shanghai）

- `pages-data` 初始化提交 `1e516ed` 仅含既有线上成功批次的 `snapshot.json`。[黄金页发布记录](https://github.com/duanmorningsir/research/actions/runs/48977763662)
- 云实例从 `pages-data` 读取快照，校验并构建 Vite。构建产物中的 JSON 与分支快照逐字节一致。
- 独立采集实跑中，ECB、Fed RSS、Gold API 和世界银行资讯均返回 HTTP 200。整批校验通过。
- Python 单测 12 项通过，覆盖固定样本、失败批次和意外字段被拒绝。GitHub 工作流静态检查通过。
- 实际 `main` 推送触发 Pages 发布和定时采集待合并后验收。

## 9. Supabase 黄金报价隔离试点（2026-12-12，Asia/Shanghai）

- Supabase CLI 3.6.0 初始化的隔离 PostgreSQL 17.12 应用单个迁移。复查本地迁移结果为无新增待执行迁移。
- 使用独立数据库连接执行原始合成报价写入、回读与重放。重复报价新增 0 条，同一时点的修订价保留为另一个版本。再次重跑后总计仍为 2 个版本。
- 角色测试确认匿名读写和普通客户端读取均被拒绝。服务端角色可添加、读取版本，删除被拒绝。
- 将试点表导出并还原到同一隔离实例中的另一个空数据库。恢复后记录数、数据摘要和角色测试与源库一致。
- 12 项既有 Python 测试和 GitHub 工作流静态检查通过。托管项目、两次独立 GitHub Actions 执行和托管备份恢复尚未验收。[复现方法](../supabase/README.md)

## 10. Supabase 试点权限修订（2026-12-12，Asia/Shanghai）

- PR #4 将管理员迁移与工作流写入身份分开。新迁移从原 schema 升级，撤回 `service_role` 表权限，新增只读取和追加合成报价的数据库登录。SQL 在每次写入前核验实际登录身份和 RLS，并尝试受限的更新、删除、截断、指定入库时间及跨试点来源写入。
- 本地连接解析检查通过 8 个用例，覆盖 direct、session pooler、强制 `verify-full`、拒绝管理员、错误项目、事务池端口和外部域名。两份工作流 YAML 解析通过，`git diff --check` 通过。
- `Research CI` 新增临时 PostgreSQL 回归，执行两条迁移、拒绝 owner 登录、使用独立写入连接执行 `initial`、`replay` 和再次 `replay`。本机 Docker 引擎不可用，数据库回归由 PR Actions 提供证据。托管测试项目的迁移、两次手动运行、配额和恢复仍待验收。
- [首轮 Research CI](https://github.com/duanmorningsir/research/actions/runs/48988902364) 的构建通过，PostgreSQL 迁移与 owner 拒绝已执行。runner 缺少 `rg`，作业在核对预期错误时提前退出，改用系统 `grep` 后继续验证。
- [第二轮 Research CI](https://github.com/duanmorningsir/research/actions/runs/48989101601) 的构建通过，容器健康检查未通过。恢复首轮可用的 `pg_isready` 配置后重跑数据库回归。

## 11. Supabase 托管试点验收（2026-12-12，Asia/Shanghai）

- [PR #4](https://github.com/duanmorningsir/research/pull/4) 已合并。托管验收使用 `main` 的 `e71c23b`，合并前[构建和数据库回归](https://github.com/duanmorningsir/research/actions/runs/48989453114)通过。
- Supabase MCP 在空白专用测试库执行仓库中两条 SQL，并在同一事务记录迁移。回读版本为 `20261212134300` 和 `20261212144500`。托管表启用 RLS，专用登录为非超级用户且没有 `BYPASSRLS`，表有两条试点策略。
- [首次 initial](https://github.com/duanmorningsir/research/actions/runs/48992770998) 因共享连接池证书无法由 runner 系统 CA 验证而退出。配置 Supabase 官方 CA 后保留 `verify-full`，专用角色连接成功。凭据由仅允许 `main` 的 GitHub 环境提供。
- `gh workflow run supabase-pilot.yml --ref main -f phase=initial` 退出成功。MCP 回读 1 条合成原始报价。随后 `gh workflow run supabase-pilot.yml --ref main -f phase=replay` 退出成功，证实独立连接能回读上次写入，重复报价新增 0 条，修订价作为第二个版本保留。MCP 再次回读 2 条，原始版本入库时间一致。[initial](https://github.com/duanmorningsir/research/actions/runs/48992889546) · [replay](https://github.com/duanmorningsir/research/actions/runs/48992969231)
- 验收限于合成黄金报价。真实采集、托管配额和备份恢复仍待验证。

## 12. 新增验收记录模板

每次记录：日期/时区、代码 commit、工作流和 run URL、runner/环境、命令、输入范围、预期结果、实际结果、退出码、样本/日志位置、已知限制、是否允许进入生产。敏感信息必须脱敏。

## 黄金报价数据库链路

- `Research CI` 使用临时 PostgreSQL 应用迁移，并以独立报价角色两次写入同一条报价。验收读回价格一致、首写时间一致、角色可见的版本数为 1。
- Supabase 已回读版本 `20261212155000`，GitHub 使用仅可读和追加 Gold API 报价的专用登录。
- [Research Data Collection](https://github.com/duanmorningsir/research/actions/runs/48994287382) 向 Supabase 写入并回读真实报价。[Pages CD](https://github.com/duanmorningsir/research/actions/runs/48994314468) 发布同一快照。浏览器实测黄金卡片显示 `3731.419922` 美元／金衡盎司、来源时间 `2026-12-12 15:54 UTC` 和 Supabase 入库时间 `15:55 UTC`，与数据库及页面请求的 JSON 一致。
- 在托管库的回滚事务复放同一报价，数据库唯一约束使新增为 0。独立写入身份的写入、回读和重放由 [Research CI](https://github.com/duanmorningsir/research/actions/runs/48994122083) 验证。
