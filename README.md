# mail2bark

## 项目结构

- `main.py`：启动入口、QQ IMAP 登录和断线重连
- `config.py`：环境变量读取与校验
- `imap_monitor.py`：IMAP IDLE、邮件 UID 和重试流程
- `mail_parser.py`：邮件正文解析与 HTML 转文本
- `classifier.py`：完整邮件内容的大模型判断
- `notifier.py`：Bark 分类、标题、正文和自动复制推送
- `http_client.py`：统一 HTTPS JSON 请求
- `state_store.py`：处理进度持久化

仅用于自己的邮箱和设备。无需开放端口。先在 QQ 邮箱网页版设置中开启 IMAP 服务并生成授权码。

在 `/app/mail2bark` 编辑 `.env`（缺失时用 `install -m 600 .env.example .env` 创建）：

| 配置 | 填写内容 |
| --- | --- |
| QQ_EMAIL | 完整邮箱地址，如 `123456@qq.com` |
| QQ_AUTH_CODE | 邮箱 IMAP 授权码，不是 QQ 登录密码 |
| BARK_API | 默认 `https://api.day.app`，也可填自建 HTTPS 地址，不要带设备 Key |
| BARK_KEY | Bark 应用中推送地址的设备 Key |
| LLM_API | 兼容 Chat Completions 的 HTTPS 基础地址，如 `https://example.com/v1`，自动补 `/chat/completions` |
| LLM_KEY | 模型 API 密钥，不带 Bearer 前缀 |
| LLM_MODEL | 服务商提供的模型 ID，需能按提示输出 JSON |
| POLL_SECONDS | IDLE 不可用时的兜底轮询间隔，默认 5 秒，最少 5 秒 |
| BARK_DEFAULT_ICON | 未匹配到服务时使用的图标 URL，默认邮箱图标 |

密钥有 `$` 等特殊字符时用单引号包裹。不要分享 `.env` 或完整的 `docker compose config` 输出。

```sh
cd /app/mail2bark
docker compose up -d --build
docker compose logs -f --tail 50
```

出现“正在监听收件箱”后，给自己发一封正文为“您的登录验证码为 012345，5 分钟内有效”的测试邮件。普通邮件不应触发通知。修改配置后重新运行 `docker compose up -d`，停止用 `docker compose down`。

首次连接、切换邮箱或 UIDVALIDITY 变化时跳过旧邮件。优先使用 IMAP IDLE 长连接，收到服务器的新邮件通知后立即处理；每 25 分钟主动重建一次 IDLE，并在 IDLE 不可用时使用 `POLL_SECONDS` 兜底轮询。只读监听收件箱，不改变已读状态。进度和待重试 UID 存在 Docker 卷中，重启会补处理停机期间的新邮件，可能包括已过期验证码。不要执行 `down -v`，否则会删除进度。单封处理失败最多尝试 5 次，推送成功但未收到响应或未保存进度时可能重复通知。

每封新邮件最多读取开头 256 KiB，提取发件人和主题前 400 字符、正文前 4000 字符，完整交给模型判断；当前不解析附件或图片中的验证码。模型每封调用一次，重试另计。模型返回的验证码会直接用于 Bark 推送，识别可能误判，请以原邮件为准。

Bark 推送标题使用模型识别出的服务名，并将英文服务名直接转换为 Icon Horse PNG 地址，例如 `ChatGPT` 使用 `https://icon.horse/icon/chatgpt.com/256`。中文或包含不安全字符的服务名不发送 `icon` 字段，由 Bark 使用默认图标。通知分类固定为 `mail2bark`，正文格式为“验证码：xxxx”，自动复制仅复制纯验证码 `xxxx`。Bark 服务可见明文验证码，未配置端到端加密。请只用可信服务，建议关闭手机锁屏通知预览。Docker 管理员能读取容器环境变量。
