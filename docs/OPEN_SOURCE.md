# 开源候选只读调研

2026-12-12 · [项目计划](PROJECT_PLAN.md) · P0-02 进行中

本轮查看七个上游项目的公开仓库、README、可见目录和许可证标示。表中许可为仓库级初筛。目标模块的固定版本、有效许可、第三方依赖、数据条款与实际云端运行仍待验收。

| 候选 | 上游标示 | 已看到的入口与拟验证的复用范围 |
| --- | --- | --- |
| [Daily Stock Analysis](https://github.com/ZhuLinsen/daily_stock_analysis) | MIT | 仓库首页列出 `data_provider/`，[根许可证](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/LICENSE)可读。优先定位一个日线适配器及其上游数据源授权，用固定标的和日期在 runner 取样 |
| [TrendRadar](https://github.com/sansan0/TrendRadar) | GPL-3.0 | 首页列出 `.github/` 和 `trendradar/`，README 描述 RSS 与聚合。先参考配置、去重及调度思路，逐文件确认许可义务后再考虑复用 |
| [RSSHub](https://github.com/DIYgod/RSSHub) | AGPL-3.0 | 上游提供路由文档。选一个目标站点，分别核查源站条款、路由权限、响应时延与低频调用稳定性。首轮连通性可先用发布者直接提供的 RSS |
| [World Monitor](https://github.com/koala73/worldmonitor) | README 标明 AGPL-3.0-only（源代码） | 参考宏观信息分类、看板信息架构和来源展示。代码、自带素材与数据各自的许可需要单独核对 |
| [Lightweight Charts](https://github.com/tradingview/lightweight-charts) | Apache-2.0 | README 提到 TradingView 链接与署名。用一小组行情样本验证 K 线、时间口径、署名和 Pages 子路径构建 |
| [Apache ECharts](https://github.com/apache/echarts) | Apache-2.0 | 根目录含 LICENSE 和 NOTICE。若第一版需要市场对比图，单独验证按需引入、包体和所用资源的许可 |
| [Vben Admin](https://github.com/vbenjs/vue-vben-admin) | MIT | 上游是 Vue/Vite monorepo。当前参考导航与看板结构，待需求明确后再评估单个应用的构建体量及静态部署依赖 |

下一次优先固定 Daily Stock Analysis 的一个版本，阅读目标适配器及依赖清单，同时选择一个发布者提供的公开 RSS。分别确认服务条款、最小字段和可公开的样本，再用项目自己的 GitHub Actions runner 验证手动运行、失败记录和重跑。仅在取得运行链接及脱敏样例后更新验收状态。图表依赖留到网页阶段做小样例比较。
