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

## 5. 当前尚未执行的验收

| 项目 | 状态 | 通过条件 |
|---|---|---|
| 股票行情源 | 未执行 | 目标 runner 获取历史 OHLCV，与同口径可靠来源核对 |
| 标的相关资讯 | 未执行 | 正确关联标的、去重、原文链接和授权检查 |
| 博主更新/字幕 | 未执行 | 指定账号可合法访问，内容与观点可回溯 |
| Supabase 持久化 | 未执行 | 跨运行读写、migration、RLS 权限矩阵和恢复测试 |
| 定时生产采集 | 未执行 | 配额/频率/告警/暂停/持久化验收后启用 |
| AI 研究 | 未执行 | 输入证据、引用、版本、反证和不确定性可追溯 |
| Notion 迁移 | 未执行 | 样本对账、幂等、失败清单和回滚通过 |
| 贾维斯连接 | 未执行 | 最小权限只读、受限写入、读回和撤权测试 |

## 6. 新增验收记录模板

每次记录：日期/时区、代码 commit、工作流和 run URL、runner/环境、命令、输入范围、预期结果、实际结果、退出码、样本/日志位置、已知限制、是否允许进入生产。敏感信息必须脱敏。
