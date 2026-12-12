# 运维与运行手册（OPERATIONS）

状态：v0.1。当前覆盖 GitHub Actions、临时 SQLite 试点和 GitHub Pages；Supabase、定时生产采集和 AI 服务尚未验收。

## 1. 环境职责

| 服务 | 用途 | 状态 |
|---|---|---|
| GitHub | 源代码、文档和版本管理 | 已使用 |
| GitHub Actions | CI、采集试点、构建发布 | 已使用 |
| GitHub Pages | 静态网页托管 | 已使用 |
| SQLite | CI/临时数据试点 | 已使用，不持久化 |
| Supabase | 候选数据库与 Auth | 待验证 |
| AI API | 内容理解和研究分析 | 未接入 |
| 常驻云服务器 | 长时间任务/后端 | 暂不需要 |

## 2. 常用验证命令

~~~bash
python3 -B -m unittest discover -s tests -v
npm --prefix web ci
npm --prefix web run build
~~~

固定样本管道：

~~~bash
tmp_dir=$(mktemp -d)
python3 -B scripts/p0_data_pipeline.py --db "$tmp_dir/p0.sqlite" --samples tests/fixtures/p0 --include-gold
python3 -B scripts/export_research_snapshot.py --db "$tmp_dir/p0.sqlite" --mode sample --output web/data/snapshot.json
npm --prefix web run build
~~~

样本构建不是生产数据验证。

## 3. GitHub Actions

当前工作流：
- `.github/workflows/p0-data-source-probe.yml`：手动触发公开来源连通/故障演练。
- `.github/workflows/research-web.yml`：push/PR 用固定样本测试和构建。手动触发时，`live_probe=true` 只采集和构建。在 `main` 选择 `publish=true` 才会部署 Pages。黄金任一来源采集失败时，实时验收和发布任务会停止。

尚未启用定时生产采集。增加 schedule 前必须核对源站更新和频率限制、Actions 配额、任务延迟/并发/超时、失败告警、持久化和暂停策略，并由用户确认。

手动运行 `research-web.yml` 的 `source_probe=true` 会分别检查 AKShare 日线和临时匿名 RSSHub。每个作业单独记录结果。该模式只做数据源验证。

指定 UP 主路由为 `/bilibili/user/dynamic/3493095180077757`。手动运行 `research-web.yml` 的 `rsshub_private_probe=true` 时，现有 GitHub 环境 `rsshub-private` 提供 Secret `BILIBILI_COOKIE`。任务从 Cookie 的 `DedeUserID` 读取登录账号 UID。若该字段缺失，则读取同一环境的可选 Secret `BILIBILI_LOGIN_UID`。任务向临时 RSSHub 容器传入 `BILIBILI_COOKIE_<登录账号UID>`。验证只报告 HTTP 状态、错误类别及有效数目，作业结束后销毁容器。

## 4. Pages 发布

- Pages 使用 GitHub Actions 部署。
- Vite base path 保持 `/research/`。
- PR/push 构建不得意外发布实时或私有数据。
- 发布前检查 `web/data/` 和 `web/dist/` 仅包含允许公开字段。
- 发布后访问线上地址，检查页面、资源、快照和原文链接。
- 实时采集失败时保留上次已发布版本，不以空数据覆盖有效页面。

## 5. 秘密和权限

- 仓库为 Public；禁止提交密钥、token、Cookie 和私有数据。
- 使用 GitHub Actions Secrets 保存后端凭据，按工作流最小权限授权。
- 不在命令输出、异常堆栈、调试日志和 Artifacts 中打印秘密。
- 前端变量会进入公开 bundle，不能保存服务端秘密。
- Supabase service-role key 仅用于受控服务端/Actions，不进入浏览器。
- 数据库公开读写默认关闭；上线前用匿名、用户 A、用户 B、后端服务身份验证权限矩阵。
- 若发现密钥泄露，撤销/轮换并检查历史日志和提交；仅删除当前文件不能消除历史泄露。

## 6. 备份与恢复

Supabase 启用前确认计划备份能力和保留期限；定期导出 schema 和必要数据，存于访问受控位置；备份不得提交公开仓库；在隔离数据库执行恢复测试并记录恢复点、步骤、耗时和差异。恢复演练通过前不得把数据库视为唯一数据副本。

## 7. 故障处理

- 来源失败：记录错误类别和时间；保留最后成功数据并显示过期；429/403 或连续失败时暂停重试并检查条款/频率。
- 构建失败：查看 Actions 日志，先定位依赖、测试、数据导出或 Vite 构建环节；不要直接跳过测试发布。
- Pages 发布失败：确认 Actions 权限、Pages 配置和部署环境；保留上一个成功部署。
- 数据异常：暂停发布受影响数据，保存批次/版本证据，检查源格式和标准化器；修复后先重跑测试样本。
- 凭据泄露：立即撤销并轮换，检查日志、提交历史、构建产物和访问记录。

## 8. 上线生产定时任务前检查

- [ ] 数据写入跨 Actions 运行持久保留。
- [ ] 幂等和版本修订测试通过。
- [ ] 数据源频率、授权和配额核验。
- [ ] 秘密只存在受控环境。
- [ ] 超时、响应大小和重试有界。
- [ ] 失败告警、人工暂停和恢复方式明确。
- [ ] 备份和恢复演练通过。
- [ ] 公开/私有数据隔离通过。
- [ ] 用户确认启用。
