# Supabase 黄金报价隔离测试

试点仅使用合成报价。专用数据库登录 `research_gold_pilot_writer` 通过 RLS 读取和追加试点报价。表权限禁止修改或删除历史，`first_ingested_at` 由数据库生成。`anon`、`authenticated` 和 `service_role` 均无表访问权限。

## 本地验证

在仓库根目录安装锁定版 CLI，启动本地 Supabase PostgreSQL，并应用本地迁移。以下命令使用 PostgreSQL 客户端 `psql`。

```sh
npm ci
npx supabase db start
npx supabase migration up --local
psql -X -h 127.0.0.1 -p 54322 -U postgres -d postgres
```

在管理员 `psql` 会话执行 `\password research_gold_pilot_writer`，按提示设置本地试点角色密码，用 `\q` 退出。再以实际采集身份建立两次独立连接。

```sh
for phase in initial replay; do
  psql -X -W -h 127.0.0.1 -p 54322 -U research_gold_pilot_writer -d postgres \
    --set=ON_ERROR_STOP=1 -f "supabase/pilot/pilot_${phase}.sql" || exit 1
done
```

两个阶段都检查实际登录身份、RLS 和权限。`initial` 提交原始版本。`replay` 先回读原始版本，检查重放新增 0 条，再追加修订版并核对总数为 2。PR CI 用临时 PostgreSQL 独立复验，还会检查 owner 登录被拒绝及其他来源记录不可读。执行完毕可用 `npx supabase stop` 停止本地数据库。

## 托管项目验收

1. 确认目标是专用测试项目。用管理员连接核对迁移历史，按顺序应用 `supabase/migrations/` 中尚未应用的迁移。第二个迁移可从已应用首个迁移的数据库升级，撤回旧 `service_role` 表权限并建立专用登录和 RLS 策略。对已存在的测试表先备份，再执行迁移。
2. 用管理员 `psql` 会话执行 `\password research_gold_pilot_writer`，交互式设置独立强密码。根据测试项目 Connect 面板中的地址生成专用连接串。GitHub 托管 runner 优先使用 IPv4 session pooler（端口 `5432`、用户名 `research_gold_pilot_writer.<project-ref>`）。有直连网络时也可用 `db.<project-ref>.supabase.co:5432` 和 `research_gold_pilot_writer`。连接串数据库名为 `postgres`，密码中的保留字符需 URL 编码。 [Supabase 连接说明](https://supabase.com/docs/guides/database/connecting-to-postgres)
3. 将 GitHub `supabase-pilot` 环境限制到 `main`。保留环境变量 `SUPABASE_PILOT_PROJECT_REF`，将专用连接串写入 Secret `SUPABASE_PILOT_WRITER_DB_URL`。工作流核对项目、用户名和端口，强制 TLS `verify-full`。当前共享连接池使用 Supabase 官方 CA，将证书 PEM 存为同环境的 `SUPABASE_PILOT_CA_CERT`。[Supabase TLS 配置说明](https://supabase.com/docs/guides/platform/ssl-enforcement)
4. 在 `main` 独立运行两次 [Supabase Isolation Pilot](../.github/workflows/supabase-pilot.yml)，依次选择 `initial` 和 `replay`。记录两次 Actions 链接、连接结果及回读和权限证据。当前 Pages 从 `pages-data` 的公开快照读取。

暂停或撤回时禁用试点工作流，用管理员连接执行 `alter role research_gold_pilot_writer nologin;` 阻止新连接。保留迁移记录和试点表，导出并核对备份后再安排清理。
