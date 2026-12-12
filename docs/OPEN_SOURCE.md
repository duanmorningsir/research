# 开源候选只读调研

更新日期：2026-12-13 · [项目计划](PROJECT_PLAN.md) · P0-02 进行中

本文件记录候选项目，不代表已采用。此前只查看了上游公开仓库、README、可见目录和许可证标示；仓库级许可证仅作初筛。目标模块的固定版本、传递依赖、数据条款和目标云端运行仍待验收。

## 1. 候选项目

| 候选 | 上游标示（初筛） | 优先研究范围 | 当前结论 |
|---|---|---|---|
| [Daily Stock Analysis](https://github.com/ZhuLinsen/daily_stock_analysis) | MIT | `data_provider/` 中一个日线适配器、多源降级、Actions 入口 | 优先源码审查；未采用 |
| [TrendRadar](https://github.com/sansan0/TrendRadar) | GPL-3.0 | RSS 聚合、去重、筛选和调度思路 | 先借鉴设计；代码复用前逐文件审查义务 |
| [RSSHub](https://github.com/DIYgod/RSSHub) | AGPL-3.0 | 目标平台路由、部署依赖和公开 RSS 可用性 | 优先寻找现成公开 RSS；未部署 |
| [World Monitor](https://github.com/koala73/worldmonitor) | README 标示 AGPL-3.0-only（源代码） | 宏观信息分类、看板信息架构、来源目录 | 优先借鉴 UI/信息组织；代码未采用 |
| [Lightweight Charts](https://github.com/tradingview/lightweight-charts) | Apache-2.0 | K 线组件、时间口径、署名、Pages 子路径 | 网页图表阶段做小样例 |
| [Apache ECharts](https://github.com/apache/echarts) | Apache-2.0 | 统计图、热力图、按需引入和包体 | 按页面需求评估 |
| [Vben Admin](https://github.com/vbenjs/vue-vben-admin) | MIT | Vue/Vite 导航和后台壳层、构建体量 | 先评估是否过重 |

## 2. 采用前必须完成的检查

每个候选项目单独记录：
1. 上游仓库 URL、审查日期、固定 tag/commit SHA；不要只记录 main/master。
2. 根 LICENSE 与目标目录/文件的实际许可证；检查 NOTICE、署名要求和商标限制。
3. 传递依赖、前端资源、模型、字体和样例数据的独立许可证。
4. 是否要求公开修改后的源代码、网络服务分发或其他 copyleft 义务；有疑问先不引入并寻求合规确认。
5. 目标模块与当前 Vue + Python + Actions + Pages 架构的适配程度。
6. 是否需要常驻服务器、数据库、账号、密钥或付费 API。
7. 上游数据源的访问、缓存、存储、摘要、展示和再发布条款。
8. 在本仓库目标 runner/构建环境做最小冒烟测试，记录日志和产物。
9. 比较直接依赖、提取小模块、仅借鉴设计或自行实现的维护成本。
10. 明确采用/暂缓/拒绝决定和理由。

## 3. 状态定义

- 候选：已发现，尚未审查。
- 已初审：已看 README/许可证入口，仍需模块和依赖检查。
- 待测试：范围和固定版本已选，尚无目标环境运行证据。
- 已验证可用：目标环境冒烟测试通过；不代表已批准进入生产。
- 已采用：许可证、数据条款、技术适配和测试均通过，已记录引入位置及升级策略。
- 暂缓/拒绝：记录原因和替代方案。

## 4. 下一步建议

优先固定 Daily Stock Analysis 的一个 commit，审查目标行情 adapter 和依赖清单；同时选一个发布者直接提供的公开 RSS 做最小样本。分别核对源站条款、字段和公开使用范围，再在项目 Actions runner 验证成功、失败和重跑。图表依赖等实际 UI 需求明确后再做对比。不要为了“复用开源”整体引入需要常驻服务器的大型应用。

## 5. 投研工作台采用的前端组件

| 组件 | 固定版本及许可 | 使用和依赖 |
| --- | --- | --- |
| [uPlot](https://github.com/leeoniya/uPlot/tree/1.6.32) | `1.6.32`，MIT | `RateChart.vue` 使用折线、日期轴和游标。无运行时传递依赖，无远程行情、服务账号或 API 费用。 |
| [Lucide Vue](https://github.com/lucide-icons/lucide) | `@lucide/vue@1.91.0`，ISC，保留包内 Feather MIT 许可 | 仅按名导入使用到的图标。复用既有 Vue 对等依赖，无运行时传递依赖或外部请求。 |

项目锁文件固定发布包及完整性校验值，许可证随 Pages 构建发布。两项组件均消费项目已有的公开快照字段。当前只有汇率序列，暂缓引入完整后台模板和覆盖更多图形类型的图表库。
