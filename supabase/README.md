# Supabase 黄金报价隔离测试

试点仅使用合成报价。一个来源对同一时点和报价的重放不会新增记录，修订价保留为独立版本。表启用 RLS。匿名与普通前端角色没有授权，服务端采集角色可追加和读取版本。

## 本地验证

在仓库根目录安装锁定版 CLI，再启动本地 Supabase PostgreSQL。数据库标识为 `research-supabase-pilot`，使用默认本地端口 54322。

```sh
npm ci
npx supabase db start
npx supabase migration up --local
for phase in initial replay access; do
  docker exec -i supabase_db_research-supabase-pilot psql -U postgres -d postgres \
    -X --set=ON_ERROR_STOP=1 < "supabase/pilot/pilot_${phase}.sql" || exit 1
done
npx supabase stop
```

`initial` 提交原始版本，`replay` 通过新连接回读、去重并提交修订版，`access` 验证客户端权限和历史版本保护。

## 托管项目验收

创建或确认一个专用测试项目，并在其中应用 [迁移](migrations/20261212134300_create_gold_quote_versions.sql)。恢复或撤回试点时先导出测试表并核对备份，再按测试项目的变更流程操作。

在 GitHub 的 `supabase-pilot` 环境设置项目变量 `SUPABASE_PILOT_PROJECT_REF` 和 Secret `SUPABASE_PILOT_DB_URL`。连接串使用测试项目的 direct 或 session pooler PostgreSQL 地址。GitHub Actions 强制校验 TLS，并核对连接串绑定到该项目。项目需要专用 CA 时，可从 Supabase 控制台下载证书，再将 PEM 填入同一环境的 Secret `SUPABASE_PILOT_CA_CERT`。

在 `main` 分别手动启动两次 [Supabase Isolation Pilot](../.github/workflows/supabase-pilot.yml)，先选 `initial`，通过后选 `replay`。两个任务均只向同一个隔离数据库写入合成报价。Pages 继续从当前公开快照读取。
