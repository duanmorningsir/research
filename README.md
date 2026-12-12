# MornLight Research

个人多资产投研信息终端：整合金融市场数据、宏观资讯、内容创作者观点、标的跟踪和 AI 辅助研究，形成可追溯、可复用的研究工作流。

- **在线工作台**：[duanmorningsir.github.io/research](https://duanmorningsir.github.io/research/)
- **代码仓库**：[duanmorningsir/research](https://github.com/duanmorningsir/research)
- **当前进度**：[docs/PROGRESS.md](docs/PROGRESS.md)
- **总体计划**：[docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md)

> 项目仍在迭代。当前线上原型展示 ECB 日频 EUR/USD 参考汇率和美联储 RSS，用于验证采集、校验、快照导出和静态部署链路；尚不是完整股票投研产品。真实验收范围见 [VALIDATION_LOG.md](docs/VALIDATION_LOG.md)。

## 项目原则

1. 云端优先，尽量不要求用户本地编写代码或管理项目文件。
2. 复用成熟开源组件，但须核查许可证、依赖、数据条款并完成实际测试。
3. 原始来源、标准化数据、确定性计算和 AI 研究产物分层管理。
4. 重要数据和结论可追溯到来源、时间、采集批次或输入记录。
5. 免费/低成本优先；新增付费、扩大权限或公开私有内容须用户确认。
6. 不做自动交易；不以单一指标机械评价所有资产。

## 当前技术实现

| 层 | 当前实现 | 边界 |
|---|---|---|
| 前端 | Vue 3 + Vite（web/） | 当前页面为技术验证工作台 |
| 静态托管 | GitHub Pages | 项目站点子路径 /research/ |
| 采集 | Python 标准库脚本 | 当前验证 ECB XML 与美联储 RSS |
| 试点存储 | SQLite | 工作流使用临时数据库，不是长期持久化存储 |
| 自动化 | GitHub Actions | PR 验证、Pages 部署、公开快照采集和来源探测独立运行。[运维手册](docs/OPERATIONS.md#3-github-actions) |
| 目标数据库 | Supabase PostgreSQL | 候选，权限/RLS、配额、备份和写入验收待完成 |
| AI 分析 | 未接入生产流程 | 待设计与验证 |

## 文档导航

| 文档 | 说明 |
|---|---|
| [AGENTS.md](AGENTS.md) | 所有 AI 开发工具必须遵循的仓库级规范 |
| [PROJECT_PLAN.md](docs/PROJECT_PLAN.md) | 总体目标、阶段和里程碑 |
| [PRODUCT_SPEC.md](docs/PRODUCT_SPEC.md) | 产品范围、模块需求和验收场景 |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | 系统组件、数据流和部署边界 |
| [DATA_MODEL.md](docs/DATA_MODEL.md) | 数据实体、字段口径和关系 |
| [DATA_SOURCES.md](docs/DATA_SOURCES.md) | 数据源清单、状态和接入标准 |
| [UI_SPEC.md](docs/UI_SPEC.md) | 页面结构、展示和交互要求 |
| [OPERATIONS.md](docs/OPERATIONS.md) | 构建、发布、安全和恢复流程 |
| [PROGRESS.md](docs/PROGRESS.md) | 当前任务、状态、阻塞和下一步 |
| [DECISIONS.md](docs/DECISIONS.md) | 已确认技术决策及原因 |
| [VALIDATION_LOG.md](docs/VALIDATION_LOG.md) | 可复核的测试、运行和线上验收证据 |
| [OPEN_SOURCE.md](docs/OPEN_SOURCE.md) | 开源项目调研、许可证和采用记录 |

## 开发与验证

在仓库根目录执行：

~~~bash
python3 -B -m unittest discover -s tests -v
npm --prefix web ci
npm --prefix web run build
~~~

固定样本管道：

~~~bash
tmp_dir=$(mktemp -d)
python3 -B scripts/p0_data_pipeline.py --db "$tmp_dir/p0.sqlite" --samples tests/fixtures/p0
python3 -B scripts/export_research_snapshot.py --db "$tmp_dir/p0.sqlite" --mode sample --output web/data/snapshot.json
npm --prefix web run build
~~~

样本构建不是生产数据验证；持久化、数据授权和公开展示权限须单独验收。
