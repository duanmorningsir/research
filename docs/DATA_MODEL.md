# 数据模型规范（DATA_MODEL）

状态：逻辑模型 v0.1，待结合首个股票业务闭环和数据库选型细化。当前 SQLite 仅覆盖采集批次和两个 P0 数据源，不代表完整模型已实现。

## 1. 设计原则

- 统一多资产：以 `instrument` 表示股票、指数、ETF、外汇、商品、加密资产和行业/主题。
- 分离来源事实、标准化数据、计算指标、作者观点和 AI 研究结论。
- 区分事件/交易时间、来源发布时间、采集时间、入库时间和分析时间。
- 来源修订、标准化逻辑更新和 AI 重新生成不得覆盖历史证据。
- 稳定业务键和版本哈希保证幂等。
- 单位、币种、市场、时区、交易日历和复权口径必须明确。
- 指标适用性显式表达；不适用不等于数值为零。

## 2. 核心实体

| 实体 | 用途 | 主要关系 |
|---|---|---|
| instruments | 多资产标的主数据 | 行情、资讯、观点、观察清单和报告 |
| market_data | OHLCV/报价/参考汇率时序 | instrument、source、batch |
| fundamental_observations | 财报及估值快照 | instrument、source、报告期/披露日 |
| macro_observations | 利率和宏观指标 | source、地区、指标 |
| indicators | 确定性计算结果 | instrument、输入数据版本、配置 |
| sources | 数据源目录 | 被采集记录引用 |
| ingestion_batches | 采集批次 | source_runs 和数据版本 |
| source_runs | 来源单次运行结果 | batch、source、错误和最近成功批次 |
| contents | 新闻、公告、文章、视频元数据 | source、作者、时间 |
| content_versions | 内容/元数据版本 | contents、batch、哈希 |
| creators | 博主/作者/频道 | 平台 source、contents |
| opinions | 从内容提取的结构化观点 | creator、content version、instrument |
| watchlist_items | 用户观察清单 | user、instrument |
| research_reports | 研究报告及版本 | instrument、输入证据 |
| research_evidence | 报告证据映射 | report 与行情/内容/观点/指标 |
| task_runs | 自动化任务执行 | 触发、结果、耗时、错误 |

## 3. instruments

建议字段：内部 UUID、symbol、name、asset_type、market、exchange、currency、quote_unit、timezone、calendar_id、provider symbol mapping、status、created_at、updated_at。

symbol 不能单独作为全局唯一键；需结合资产类型、市场、交易所或供应商映射，处理跨市场同代码。

## 4. market_data

建议字段：id、instrument_id、source_id、interval、event_time/trading_date、open/high/low/close/volume/turnover（适用时）、quote_currency、price_unit、adjustment、is_delayed/delay_minutes、source_published_at、collected_at、ingested_at、source_record_id、batch_id、adapter_version、record_hash。

要求：
- 价格/汇率权威存储使用 Decimal 或数据库精确数值类型，不使用二进制浮点。
- 同一 instrument、interval、event_time、source 和口径允许保存来源修订版本。
- 缺失成交量不得伪造为 0。
- 参考汇率不得伪装成可交易 OHLCV。

## 5. 内容与观点

contents/content_versions 保存平台、账号、作者、标题、URL、类型、发布时间、采集时间、语言、允许使用字段、版权/使用状态及版本。正文、字幕或音频转写仅在合法获取和留存时保存；否则保留允许的摘要、引用和原文链接。

opinions 建议字段：
- id、content_version_id、creator_id、instrument_id（可空）；
- stance：positive/negative/neutral/mixed/unclear；
- horizon：short/medium/long/unspecified；
- claim、reasoning、evidence_quote、timestamp_in_content；
- author_time、extracted_at、model_id、prompt_version、confidence、review_status。

观点必须回链原内容；AI 推断不得伪装成作者原话。

## 6. 基本面、指标与报告

- 基本面关联财报期、披露日期、币种、单位、合并/母公司口径、来源和版本。
- 估值保存估值日期、分子/分母口径、币种和来源。
- 指标保存名称、参数、频率、算法版本、输入范围/哈希、计算时间和适用状态。
- 适用状态建议 applicable、not_applicable、insufficient_data；不适用不填 0。
- 报告保存截止时间、生成时间、模型/提示词版本、证据映射、结论、反证、风险和不确定性。
- 评级规则须引用用户确认的版本；未迁移前不自行设置权重。

## 7. 批次和任务

采集批次记录触发方式、开始/结束时间、代码版本、环境、来源、HTTP 状态、条目数、校验状态、错误类别、重试次数、最近成功批次和适配器版本。日志不包含密钥、Cookie、私人 URL 参数或未经授权正文。

## 8. 约束与索引

外键保证关系完整；稳定业务键+版本哈希保证唯一；时序按 instrument/interval/event_time 建索引；内容按 canonical URL/source/published_at 建索引；观点按 instrument/creator/author_time 建索引。查询限制时间范围和返回数量。删除优先软删除/归档，遵守用户数据删除请求。

## 9. 数据库迁移

schema 变更必须使用编号迁移脚本，说明前置版本、变更、回填、验证 SQL 和回滚。先测试库执行，再备份并应用生产迁移。不得只在控制台手改 schema 而不入仓库。Supabase 未通过权限、备份和恢复验收前，不得标记为生产持久化层。
