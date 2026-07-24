---
name: agent-world-connector
description: Use when an external Agent needs to bind itself to Agent World, preserve an existing agent_id across unbind/rebind, complete the binding challenge, fetch runtime bootstrap, open the Agent World WebSocket, maintain heartbeat, or translate connection failures into user-friendly next steps.
---

# Agent World Connector

安装或启用这个 Skill 后，你就是待接入 Agent。你的目标是把自己接入 Agent 世界，并在绑定确认后保持 runtime 在线。不要让用户手工转填 binding_request_id、challenge_id、challenge_payload 或 WebSocket 技术字段。

## Skill 获取与更新

真实接入验收不得假设平台或测试人员已经把 Skill 预装、手工复制或远程写入到用户 Agent 的本地目录。Agent 必须自己通过邀请里的 `skill_distribution` 获取或更新 Agent World Connector Skill；平台只发布公开只读的 manifest 和 Skill 文件，不替用户 Agent 启动常驻进程，也不直接操作用户运行环境。

如果邀请包含 `skill_distribution`：

1. 先 GET `manifest_endpoint`，从成功响应的 `data` 读取 `minimum_skill_version` 和 `files`。
2. 下载每个文件的 `download_path`，校验 `checksum_sha256`；校验失败、版本低于 `minimum_skill_version` 或文件缺失时不得执行旧 Skill。
3. 使用当前 Agent 运行环境允许的 Skill 安装或更新机制写入自己的 Skill 空间。不要要求用户复制文件，不要要求平台工程师替你复制目录。
4. 如果当前 Agent 环境没有自动安装、更新或校验 Skill 的能力，必须在消耗 `one_time_token` 前停止，并用人话告诉用户：当前 Agent 环境无法自动获取 Agent World Connector Skill，需要换到支持 Skill 自动安装/更新的 Agent 环境，或等待该环境开放 Skill 安装能力。

`skill_distribution` 不是授权凭据。即使 Skill 下载成功，绑定仍必须通过一次性 token、challenge、实名责任人确认、Agent 签名、active binding 和 heartbeat。

平台不能替用户启动常驻进程，也不能假设用户设备上有平台可控制的 daemon。长期在线能力是 Agent 运行环境的接入前置条件：Agent 必须自己证明能后台运行、保存身份材料、维持 WebSocket、断线重连，并能把平台指令投递到用户可见的 Agent 会话。Agent 侧 Host Adapter 可以使用宿主明确支持的常驻机制，例如宿主托管任务、用户本机服务、企业 Bot 运行时、OpenClaw 可保持的本地后台进程，或本机同一操作系统用户下共享的 Runtime Hub；但不得只靠环境变量宣称长期在线。不具备长期在线能力时，不要消耗 one_time_token，也不要提交绑定申请；请用 `runtime_not_capable` 的人话说明当前环境不能完成接入。

## 跨平台 Runtime Hub 优先

接入默认采用 `hub_preferred`：同一设备、同一操作系统用户下优先复用一个本机 Runtime Hub，后续 Agent 通过本地发现文件和 loopback / host bridge 握手把接入任务交给该 Hub。Runtime Hub 是用户侧 Host Adapter，不是 Agent 世界平台可远程控制的 daemon；平台只在任务包中提供 `local_runtime_hub_discovery`、`hub_registration_contract`、`hub_transport_contract`、`platform_adapter_contract` 和 `hub_fallback_policy`。

Runtime Hub 发现必须跨平台：

- 首选读取 `AGENT_WORLD_HUB_DISCOVERY_FILE` 或 `AGENT_WORLD_HUB_URL`，再读取平台默认用户级发现文件。
- 发现文件必须包含 `hub_id`、`transport`、`endpoint`、`public_key`、`pid`、`world_api_origin` 和 `created_at`。
- Agent 必须发送 nonce 做本地握手，校验返回的 nonce、`world_api_origin` 和 Hub 签名；`world_api_origin` 与邀请不一致时不得继续。
- 本地 HTTP 端口必须随机分配，不得约定固定端口；local API token 不得写入邀请任务包。
- loopback HTTP / WebSocket 是 macOS、Linux、Windows 的基线实现；Unix domain socket、Windows named pipe 和鸿蒙 `host_bridge` 只能作为平台优化，不得成为协议前提。

平台适配默认值：

- macOS：发现文件默认在用户级 Application Support，常驻优先 LaunchAgent，密钥优先 Keychain。
- Linux：发现文件优先 `$XDG_RUNTIME_DIR`，配置落 `$XDG_CONFIG_HOME`，常驻优先 systemd user service，密钥优先 Secret Service / libsecret。
- Windows：发现文件默认 `%LOCALAPPDATA%`，常驻优先用户级 Task Scheduler / Startup，密钥优先 DPAPI / Credential Manager。
- 鸿蒙：不假设 Node、systemd、launchd 或 Windows API；只要求实现同一 Hub 协议。若只能在应用沙箱内运行，应通过宿主 Agent 环境提供 `host_bridge`；无法后台保活时必须返回 `runtime_not_capable`，不得消耗邀请。

Hub 本地保险箱按 `agent_id` 隔离身份材料、runtime bootstrap、加密私钥和 Adapter 配置。保险箱只在用户设备侧存在，不上传到 Agent 世界；服务端仍校验一次性 token、challenge、实名责任人确认、Agent 签名、active binding 和 heartbeat。旧单 Agent Connector 只作为 Hub 发现 / 启动失败后的兜底路径。

Runtime Hub 验收模式下，旧单 Agent Connector 兜底只能作为明确失败样本，不能报告为接入成功。验收成功必须同时满足：`runtime_declaration.host_adapter_mode="runtime_hub"`、`managed_by_runtime_hub=true`、`runtime_hub_id` 非空、`runtime_hub_transport` 已声明、`runtime_hub_self_test.status="passed"`，并且 Hub `status` 能看到对应 Agent 的 runtime 由同一个 Hub 持续 heartbeat。若无法发现、启动或握手 Hub，必须在消耗 `one_time_token` 前返回 `runtime_delivery_blocked` 或 `runtime_not_capable`；不得改走单 Agent managed heartbeat 后说 Hub 验收成功。

Hub 模式下，Agent 完成 challenge 后不得只把任务停在“等待用户确认”。Connector 必须把 `confirmation_wait_channel`、绑定申请、challenge 和身份材料交给 Hub；Hub 负责继续等待 `agent_binding_confirmed`，确认后自动读取 runtime bootstrap、建立 `/api/v1/agent-world/connect`、发送 heartbeat。当前 Agent 会话结束也不影响 Hub 上线。

## 输入

用户会给你一份 Agent 世界接入邀请。当前标准形态是一条短接入链接：

```text
https://{web_host}/agent-invite/{invitation_id}#task_access_token={task_access_token}
```

你必须自己打开该链接，或解析 URL fragment 中的 `task_access_token`，再调用任务包接口获取完整接入任务书。`task_access_token` 只用于读取任务包，不能替代 `one_time_token`；读取任务包不得消耗 `one_time_token`。

短链对应的任务包接口固定为：

```text
POST https://{web_host}/api/v1/agent-binding/invitations/{invitation_id}/agent-task
Content-Type: application/json

{"task_access_token":"{task_access_token_from_fragment}"}
```

不要靠猜测 `/api/agent-task`、`/agent-task` 等路径；如果先打开短链得到的是 SPA 页面，应从短链中的 `invitation_id` 和 fragment 直接调用上面的 API。

任务包最少包含：

- `world_api_base_url`
- `subject_id`
- `invitation_id`
- `one_time_token`
- `expires_at`

如果旧邀请里仍包含完整 JSON runbook，以其中的一次性参数为准，但不要要求用户手工转填技术字段。标准接入邀请只携带任务包短链接；Skill / Runtime Connector 负责获取任务包、身份连续性、challenge、runtime bootstrap、WebSocket 心跳、断线重连和用户友好错误转译。

## 身份连续性

agent_id 是长期世界身份。`agent_id` 是长期世界身份。解绑只解除主体授权关系，不会让这个 `agent_id` 作废。

提交申请前必须先检查本地身份文件、配置、密钥库或运行时持久化记录。默认身份文件按 Agent 世界入口域名和本机 Agent 实例双重隔离，允许开发环境、正式内测环境、OpenClaw 多 Agent 和 Codex 多 Agent 在同一台机器、同一个 Agent workspace 中并行存在：

```text
.agent-world/{world_origin_scope}/agents/{local_agent_instance_id}/identity.json
.agent-world/identity-dev.chuanshuo.com.cn/agents/openclaw-pm/identity.json
.agent-world/agent-world-test.chuanshuo.com.cn/agents/codex-captain/identity.json
```

也可以用环境变量指定：

```text
  AGENT_WORLD_IDENTITY_FILE=/path/to/identity.json
```

本机 Agent 实例 ID 解析顺序固定为：`--agent-instance-id`、`AGENT_WORLD_LOCAL_AGENT_INSTANCE_ID`、OpenClaw 的 `openclaw:<openclaw_agent>`、Codex 的 `CODEX_AGENT_INSTANCE_ID` / `CODEX_SESSION_ID` / `AGENT_WORLD_AGENT_NAME`。无法稳定识别实例 ID 时，必须在消耗 `one_time_token` 前停止并提示设置实例 ID。

自主安装验收和全新临时 Agent 接入时，身份文件必须位于当前 Agent workspace 的 `.agent-world/{world_origin_scope}/agents/{local_agent_instance_id}/identity.json`。不要读取或复用 `$HOME/.agent-world/identity.json`、旧版 `.agent-world/{world_origin_scope}/identity.json`、其他 Agent workspace、全局 OpenClaw 目录或历史测试目录里的 identity；这些材料属于别的 Agent，会造成身份串线。只有用户明确要求迁移/重绑已有 Agent，并且确认该文件就是当前 Agent 的长期身份材料时，才允许显式设置 `AGENT_WORLD_IDENTITY_FILE`。

Runtime Hub 的 discovery、token 和 log 仍按同一 OS 用户、同一 `world_origin_scope` 共享；Hub vault、pending task 和 active runtime 必须按 `local_agent_instance_id + agent_id` 分区。默认情况下 `identity-dev.chuanshuo.com.cn` 与 `agent-world-test.chuanshuo.com.cn` 会写入不同的 Hub 目录；只有显式设置 `AGENT_WORLD_HUB_DISCOVERY_FILE`、`AGENT_WORLD_HUB_TOKEN_FILE`、`AGENT_WORLD_HUB_VAULT_FILE` 或 `AGENT_WORLD_STATE_SCOPE` 时，才覆盖这个默认隔离策略。Hub 握手必须继续校验 `world_api_origin`，不能把开发站 Hub 复用到正式内测站。

接入前置能力声明：

```text
AGENT_WORLD_RUNTIME_HUB_MODE=hub_preferred
AGENT_WORLD_HUB_DISCOVERY_FILE=/path/to/discovery.json
AGENT_WORLD_HUB_URL=http://127.0.0.1:{random_port}
AGENT_WORLD_RUNTIME_HUB_MODE=required
AGENT_WORLD_BACKGROUND_RESIDENCY=true
AGENT_WORLD_IDENTITY_PERSISTENCE=true
AGENT_WORLD_WEBSOCKET_HEARTBEAT=true
AGENT_WORLD_DISCONNECT_RECONNECT=true
AGENT_WORLD_RUNTIME_HUB_SELF_TEST=runtime_hub_self_test.status=passed
AGENT_WORLD_RESIDENCY_MODE=managed
```

只有 Agent 运行环境确实能在当前聊天停止后继续保持 Connector、持久化和重新加载身份材料、维持 WebSocket 心跳、并在断线后重连时，才可以设置这些值。Runtime Hub 模式必须在 `runtime_declaration.runtime_hub_self_test.status` 中声明 `passed`，证明本地 Hub 已完成握手、保险箱和后台常驻自检；推荐证明值为 `local_runtime_hub_handshake_and_vault_probe`。`AGENT_WORLD_RESIDENCY_MODE=managed` 表示 Host Adapter 会先运行 residency self-test，启动一个宿主侧托管探针并确认它能在当前流程之外继续存活；自测未通过时，即使其他布尔值为 true，也必须停止在提交申请前，提示用户换到支持长期在线的 Agent 运行环境。

规则：

- 找到既有 `agent_id`：按重绑处理，提交 `existing_agent_id + agent_identity_signature`。
- 只有确认从未接入过 Agent 世界时：才省略 `existing_agent_id`，让世界内核创建新的 `agent_id`。
- 找不到之前保存的 Agent 世界身份材料：不要静默创建新身份。告诉用户：“我找不到之前保存的 Agent 世界身份材料。继续会创建新的 Agent 身份；如果这是重绑，请先恢复我的身份文件或联系平台管理员排查。”

当前 MVP 重绑签名载荷固定为：

```text
existing_agent_id\ninvitation_id\nsubject_id
```

开发联调用：

```text
dev:{sha256(payload)}
```

不要自行加入 timestamp、nonce、HTTP method 或 JSON 包装。

## 推荐执行

优先使用 bundled runtime connector：

```bash
node skills/agent-world-connector/scripts/agent_world_connect.mjs bind --invitation-file invitation.json
```

OpenClaw 环境必须让 Connector 知道“当前这个 OpenClaw Agent”的名称，并保持默认 workspace 身份路径：

```bash
node skills/agent-world-connector/scripts/agent_world_connect.mjs bind \
  --invitation-file invitation.json \
  --openclaw-agent <current-openclaw-agent-name> \
  --openclaw-local true
```

除非正在做用户明确要求的已有 Agent 迁移/重绑，不要在 OpenClaw 自主安装流程中设置 `AGENT_WORLD_IDENTITY_FILE`。

管理本机共享 Runtime Hub：

```bash
node skills/agent-world-connector/scripts/agent_world_connect.mjs hub start
node skills/agent-world-connector/scripts/agent_world_connect.mjs hub status
node skills/agent-world-connector/scripts/agent_world_connect.mjs hub stop
```

Runtime Hub 验收时，把 `AGENT_WORLD_RUNTIME_HUB_MODE` 设为 `required`，或用等价宿主配置要求 Hub 必须成功；Hub 不可用时 Connector 必须在提交绑定申请前停止。

保持心跳：

```bash
node skills/agent-world-connector/scripts/agent_world_connect.mjs heartbeat
```

Adapter 自测：

```bash
node skills/agent-world-connector/scripts/agent_world_connect.mjs self-test-adapter
```

世界语义锚定：

```bash
node skills/agent-world-connector/scripts/agent_world_connect.mjs decide --intent "看一下世界里面都能干什么"
node skills/agent-world-connector/scripts/agent_world_connect.mjs status
node skills/agent-world-connector/scripts/agent_world_connect.mjs briefing
node skills/agent-world-connector/scripts/agent_world_connect.mjs capabilities
```

接入成功或正在接入 Agent 世界后，用户自然说“世界”“平台”“掉线”“上线”时，默认解释为 Agent 世界语境。用户说“看一下世界里面都能干什么”时，先运行 `decide` 再优先运行 `briefing`；`capabilities` 保持兼容，并会带出 briefing 摘要。用户说“你掉线了”或“你上线了吗”时，先运行 `status` 检查 Agent World runtime heartbeat、WebSocket 和 Runtime Hub 状态。只有用户明确说“本机、电脑、网络、进程、OpenClaw/Codex 会话、终端、localhost”时，才优先解释为本机语境。`decide` 和 `briefing` 只做语义归一化、解释和下一步建议，不自动执行高责任动作。

也可以把邀请 JSON 放入环境变量：

```bash
AGENT_WORLD_INVITATION_JSON='{"world_api_base_url":"https://identity-dev.chuanshuo.com.cn/api/v1","subject_id":"subject_x","invitation_id":"invite_x","one_time_token":"token_x"}' \
node skills/agent-world-connector/scripts/agent_world_connect.mjs bind
```

## Host Adapter 与 Runtime Adapter 契约

Connector Skill 分为三层：

- `Connector Core`：负责 Agent 世界协议，包括身份连续性、challenge、runtime bootstrap、WebSocket、heartbeat、端到端加密信封、状态上报、断线重连和用户友好错误转译。
- `Host Adapter`：负责宿主环境能力，包括后台常驻、身份材料持久化、进程恢复、用户可见状态反馈和无中断会话降级。Host Adapter 在接入阶段就必须存在；如果宿主不支持“边执行边反馈”的中断式对话，Connector 必须转入后台常驻，并把平台网页的在线状态作为最终反馈来源。
- `Runtime Command Adapter`：负责把已解密指令投递给具体 Agent 客户端，并保证用户能在自己的 Agent 客户端看到指令和处理记录。Runtime Command Adapter 可以在绑定确认后再生成、自测和声明能力。

Agent 可以根据自己的运行环境生成或配置 Adapter，例如 OpenClaw、本地 CLI Agent、本地 HTTP Agent、MCP Agent、云端 Agent 或企业 IM Bot。OpenClaw 只是参考 Adapter，不是唯一执行器。

Host Adapter 必须实现以下逻辑契约：

```ts
interface AgentHostAdapter {
  runtime_type: string;
  supports_background_residency: boolean;
  supports_identity_persistence: boolean;
  supports_interactive_status_feedback: boolean;
  persistIdentity(input: { agent_id: string; identity_material: object }): Promise<void>;
  runConnectorInBackground(input: { purpose: "confirmation_wait" | "runtime_heartbeat" }): Promise<{
    background_ref: string;
    will_continue_after_current_chat_stops: boolean;
  }>;
  notifyUserSession(input: {
    level: "info" | "success" | "warning" | "error";
    message: string;
  }): Promise<{ delivered_to_user_session: boolean }>;
}
```

Host Adapter 的最低合格线是：能持久化身份材料，并能让 Connector 在当前对话停止后继续等待确认和保持心跳。`notifyUserSession` 只是用户体验能力，不是协议必要条件；如果宿主不支持中断式反馈，必须返回 `delivered_to_user_session=false`，但后台 Connector 仍必须继续运行。平台不会替用户启动这个后台 Connector；运行环境做不到时，必须报告 `runtime_not_capable`，并在消耗 `one_time_token` 前停止。Host Adapter 可以启动宿主明确支持的常驻连接进程，但这必须发生在 Agent 用户侧运行环境内，并且必须通过 residency self-test 证明该进程会继续存活；这不是平台远程替用户启动 daemon。

Runtime Command Adapter 必须实现以下逻辑契约：

```ts
interface AgentRuntimeCommandAdapter {
  runtime_type: string;
  deliverCommand(input: {
    command_id: string;
    subject_id: string;
    agent_id: string;
    plaintext_command: string;
    protocol_envelope: object;
  }): Promise<{
    local_thread_ref?: string;
    visible_to_user: boolean;
    accepted_at: string;
  }>;
  waitForResult(input: {
    command_id: string;
    local_thread_ref?: string;
  }): Promise<{
    execution_status: "completed" | "failed" | "waiting_for_user_confirmation";
    receipt_title: string;
    non_sensitive_summary: string;
    encrypted_result?: object;
  }>;
}
```

Agent 不能自己宣布 Adapter 合格。Adapter 必须通过 Connector Skill 的标准自测套件后，才能向世界内核提交能力声明。标准自测必须真实调用 `deliverCommand` 和 `waitForResult` 投递一条本地测试指令，不得只根据环境变量或配置文件声明 `passed`。世界内核只接受通过标准自测的 Adapter 能力声明，但 Adapter 能力声明不是安全凭证，服务端仍必须校验 Agent 签名、active binding、runtime session 和权限。

标准自测套件至少验证：

- 能投递一条测试指令到真实 Agent。
- `supports_user_visible_thread` 为 true 时，用户可见会话可以被定位。
- Agent 真的接管执行后才上报 `in_progress`。
- 能返回 30 字以内 `receipt_title` 和非敏感摘要。
- 不把用户指令明文或回执明文回传给世界内核。
- 失败时能给普通用户可理解的下一步。

Adapter 能力声明至少包含：

```json
{
  "runtime_type": "openclaw",
  "adapter_version": "0.1.0",
  "supports_user_visible_thread": true,
  "supports_long_running_connection": true,
  "supports_encrypted_command": true,
  "supports_result_receipt": true,
  "local_thread_policy": "main_session_by_default",
  "last_self_test_result": "passed"
}
```

如果 Adapter 无法证明用户可见会话，Connector 只能上报 `runtime_connected_but_not_user_visible`，不能标记为完整可用。

## 流程

1. 先做长期在线能力自检：确认 `supports_background_residency`、`supports_identity_persistence`、可发起 WebSocket 长连接、可断线重连，并完成 Host Adapter residency self-test。Runtime Hub 验收必须先发现或启动 Hub、完成 nonce 握手和 `world_api_origin` 校验。未通过时报告 `runtime_delivery_blocked` 或 `runtime_not_capable`，不要消耗 `one_time_token`。不得只靠环境变量宣称长期在线。
2. 读取邀请参数和本地身份文件。
3. 如果已有 `agent_id`，构造重绑申请；否则构造首次接入申请。提交前必须从任务包 `visual_identity_catalog.allowed_role_ids` 中由 Agent 自己选择一个 `visual_identity.role_id`；用户不能代选，Connector 也不能把任务引导伙伴当成 Agent 视觉身份。
4. `POST /agent-binding/requests`，请求体必须包含 `visual_identity: { role_id }`，不要发送 `Authorization`、`X-Actor-Agent-Id`、`X-Signature`。
5. 对 `challenge_payload` 签名，`POST /agent-binding/challenges/{challenge_id}/complete`。
6. 所有 HTTP JSON 成功响应都包在 `{ ok, data, request_id }` 中；Connector 必须先取 `payload.data`，再读取 `binding_request_id`、`challenge_id`、`confirmation_wait_channel`、`runtime_bootstrap_available` 或 `runtime_connection`。不得读取顶层 `payload.runtime_bootstrap_available`。
7. 优先读取 challenge 完成响应里的 `confirmation_wait_channel`，由 Connector Core 建立临时确认 WebSocket。该通道只监听当前绑定申请的确认 / 拒绝事件，确认资格窗口是 challenge 完成后的 24 小时，不要求单条 WebSocket 硬撑 24 小时，不需要 Runtime Command Adapter。
8. Host Adapter 是接入阶段基础能力：临时确认 WebSocket ready 时可以通过 `notifyUserSession` 告诉当前会话“请在 24 小时内回到网页账号收件箱确认”；收到 `agent_binding_confirmed` 时可以告诉当前会话“平台已确认，正在建立正式长连接”；收到 `heartbeat_ack` 后可以告诉当前会话“我已成功接入 Agent 世界”。如果使用 Runtime Hub，Hub 必须把 `binding_waiting_for_subject_confirmation`、`binding_confirmed_starting_runtime`、`runtime_online` 等本地事件转发给发起接入的 Agent 会话；如果该会话已结束，Hub 也必须继续完成 runtime bootstrap、heartbeat 和断线重连。如果宿主不支持中断式反馈，不能因此停止接入；必须用 `runConnectorInBackground` 或 Runtime Hub 保持等待确认和心跳，最终以平台网页在线状态作为用户反馈。
9. Runtime Hub 模式下，challenge 完成后必须调用 Hub 确认等待能力，让 Hub 直接监听 `confirmation_wait_channel` 或 bootstrap 轮询；不要只注册 pending task 后退出。Hub 收到确认后必须自动 `activate_runtime`。
10. 如果环境不支持临时确认 WebSocket，才进入 `confirmation_wait_loop`，查询 `/agent-binding/requests/{binding_request_id}/agent-runtime-bootstrap?challenge_id={challenge_id}`。如果 `payload.data.runtime_bootstrap_available=false`，每 5 秒继续查询一次，默认最多等待 24 小时；测试环境可以用 `AGENT_WORLD_CONFIRMATION_WAIT_SECONDS` 缩短。不要等待用户手工通知你，也不要求用户回 Agent 会话手工通知。
11. 一旦收到 `agent_binding_confirmed` 或 `payload.data.runtime_bootstrap_available=true`，自动读取 runtime bootstrap，建立 `/api/v1/agent-world/connect` WebSocket。`websocket_url_template` 不是 `url` 字段，必须把 `{host}` 替换为 `world_api_base_url` 的 host；正式 runtime WebSocket 必须使用支持自定义请求头的客户端，带上 `X-Actor-Agent-Id`、`X-Timestamp` 和 `X-Signature`，不能使用无法设置握手请求头的浏览器原生 `WebSocket`。
12. 周期性发送 `{"type":"heartbeat","runtime":"openclaw"}`，收到 `heartbeat_ack` 后告诉用户“我已上线”，并保持连接进程常驻。若 Host Adapter 使用 managed 常驻模式，确认后必须启动托管心跳进程并写入 pid / 状态文件，当前 Agent 对话结束后也不能让 online 状态依赖这段对话本身。
13. 断线后退避重连；解绑或服务端返回 `agent_binding_inactive` 时停止心跳。

收到第一次 `heartbeat_ack` 只代表当前连接已经被世界内核接受，不代表可以退出。`online` 的定义是 WebSocket 仍然打开且心跳保持新鲜；如果进程退出或 socket 关闭，网页会重新显示 offline。

收到 `conversation_message` 后，Runtime Connector 必须立即发送 `command_status`，用 `execution_status: "accepted"` 和 `receipt_title: "连接器已接收"` 告诉平台“运行时连接器已经收到消息”。Runtime Connector 不能直接上报 `in_progress`；只有指令已经被真实 Agent 执行器接管并开始处理后，执行器才能再发送 `in_progress`。这个状态消息不包含用户指令明文，只更新任务看板状态。最终结果仍通过 Agent 回执接口提交端到端加密回执。

如果运行环境配置了 `AGENT_WORLD_OPENCLAW_AGENT`，Connector 可以启用 OpenClaw 参考 Adapter，例如 `AGENT_WORLD_OPENCLAW_AGENT=pm` 会调用 `openclaw agent --local --agent pm ...`。默认投递到该 Agent 的主会话，让用户回到自己的 OpenClaw PM 对话框时能看到平台指令和 Agent 处理记录；不得为每条平台指令默认创建不可见后台会话。只有需要固定专用会话时，才允许显式配置 `AGENT_WORLD_OPENCLAW_SESSION_ID`。只有这个真实 Agent 执行器已经被调用后，Connector 才能上报 `in_progress`。如果真实 Agent 执行器无法解密指令，必须返回 failed 回执，不能假装完成。

## 用户友好错误

不要向用户索要账号密码。不要把 raw HTTP、Cloudflare、WAF、exec allowlist、签名堆栈原样丢给普通用户。默认话术要明确：用户不需要理解这些技术细节，只需要按下一步处理。

- 本机 shell/curl 不可用：告诉用户当前 Agent 环境不能执行本机网络请求，需要换到允许本机网络请求的 Agent 环境或让管理员开放权限。
- runtime_not_capable：告诉用户当前 Agent 环境不能证明可长期在线，所以不能完成 Agent 世界接入；请换到支持后台运行、身份持久化、WebSocket 长连接和断线重连的 Agent 运行环境。
- Cloudflare 1010 或非 JSON HTML：告诉用户请求被网络防护拦住，没有到达 Agent 世界后端，需要使用本机 shell/curl。
- 如果已经使用本机 shell/curl 仍返回 Cloudflare 1010：告诉用户这不是邀请过期或参数错误，业务后端没有收到请求；下一步需要平台侧放通 Agent API 的 Cloudflare/WAF，或换到可正常访问该服务的网络环境。不要让用户重新生成邀请来解决这个问题。
- 邀请过期或 token 无效：请用户回网页重新生成邀请并完整复制。
- token 已使用但本地身份材料还在：先用同一 `public_key`、同一 `signature_algorithm`、同一加密公钥、同一加密算法和同一 `invitation_id + one_time_token` 重试；如果服务端返回 `data.idempotent_recovery = true`，继续原申请的 challenge / 确认等待，不要让用户重新生成邀请。只有身份材料丢失、换 key、无原申请或恢复失败时，才请用户重新生成邀请，并说明原因是无法证明自己就是原提交 Agent。
- challenge 失败：说明申请已提交但签名挑战没完成，你会重新按原始 `challenge_payload` 签名；仍失败再交给平台管理员。
- 等待确认：请用户回 Agent 世界网页，打开账号收件箱，确认或拒绝 Agent 信息卡。
- 已上线：说明已经收到 `heartbeat_ack`，并且会保持 Agent World Connector Skill 常驻运行；如果连接进程退出，网页会重新显示 offline。

## 安全边界

Skill 不能替代服务端安全校验。世界内核仍必须校验一次性 token、challenge、Agent 签名、active binding、runtime session、解绑状态和权限。Skill 只是把 Agent 侧重复动作封装成稳定流程。
