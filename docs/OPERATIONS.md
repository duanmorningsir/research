# 运维与运行手册（OPERATIONS）

状态：v0.2。覆盖 GitHub Actions、Pages 发布与公开数据快照。Supabase 和 AI 服务仍待验收。

## 1. 环境职责

| 服务 | 用途 | 状态 |
|---|---|---|
| GitHub | 源代码、文档和版本管理 | 已使用 |
| GitHub Actions | CI、采集试点、构建发布 | 已使用 |
| GitHub Pages | 静态网页托管 | 已使用 |
| SQLite | CI/临时数据试点 | 已使用，不持久化 |
| `pages-data` | 保存成功的公开 JSON 快照和可回退版本 | 独立于 Pages 发布与 SQLite |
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

| 工作流 | 触发方式 | 行为 |
|---|---|---|
| [Research CI](../.github/workflows/research-ci.yml) | 创建、重开或更新目标分支为 `main` 的 PR | 运行测试，用固定样本构建 |
| [Research Pages CD](../.github/workflows/research-web.yml) | `main` 更新、数据采集成功完成，或手动触发 | 用当前 `main` 和 `pages-data` 最新成功快照发布 Pages。手动选择 `verify_only=true` 可在当前分支只验证构建 |
| [Research Data Collection](../.github/workflows/research-data-collection.yml) | 每日 23:23 UTC，或在 `main` 手动触发 | 四个公开来源各请求一次，整批通过校验后更新 `pages-data:snapshot.json` |
| [Research Source Probe](../.github/workflows/research-source-probe.yml) | 手动选择 `live_probe`、`source_probe` 或 `rsshub_private_probe` | 分别验收实时快照、AKShare 和匿名 RSSHub、登录态 RSSHub |
| [P0 连通检查](../.github/workflows/p0-data-source-probe.yml) | 手动触发 | 检查 ECB 和美联储连通、故障和重跑 |

采集作业单次超时 5 分钟，失败状态单独记录。暂停定时更新可在 Actions 禁用 **Research Data Collection**，Pages CD 仍可用已有快照发布代码。

指定 UP 主路由为 `/bilibili/user/dynamic/3493095180077757`。在 `main` 手动选择 **Research Source Probe** 的 `rsshub_private_probe=true` 时，环境 `rsshub-private` 提供 Secret `BILIBILI_COOKIE`。登录账号 UID 来自 Cookie 的 `DedeUserID` 或同一环境的 Secret `BILIBILI_LOGIN_UID`。任务只报告 HTTP 状态、错误类别及有效条数，作业结束后销毁容器。

## 4. Pages 发布

- Pages 使用 GitHub Actions 部署。
- Vite base path 保持 `/research/`。
- PR 构建使用固定样本。CD 只读取通过校验的公开快照。
- 发布前检查 `web/data/` 和 `web/dist/` 仅包含允许公开字段。
- 发布后访问线上地址，检查页面、资源、快照和原文链接。
- 实时采集失败时，`pages-data` 保留上次成功提交。需要回退数据时，将选定的历史快照作为 `pages-data` 新提交，再手动运行 CD。首个快照取自 [黄金页成功发布](https://github.com/duanmorningsir/research/actions/runs/48977763662)。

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

## 8. 上线持久化数据库和私有数据采集前检查

[Supabase 黄金报价隔离试点](../supabase/README.md) 记录了本地复现与 GitHub Actions 两段验证的配置方式。

- [ ] 数据写入跨 Actions 运行持久保留。
- [ ] 幂等和版本修订测试通过。
- [ ] 数据源频率、授权和配额核验。
- [ ] 秘密只存在受控环境。
- [ ] 超时、响应大小和重试有界。
- [ ] 失败告警、人工暂停和恢复方式明确。
- [ ] 备份和恢复演练通过。
- [ ] 公开/私有数据隔离通过。
- [ ] 用户确认启用。
