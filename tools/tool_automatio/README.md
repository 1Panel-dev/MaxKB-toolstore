# Automatio 智能体与联网搜索

把任务交给 [Automatio](https://automatio.ai) 的 AI 智能体，由它自行搜索并阅读网页后写出回答；也可以直接搜索网页、读取页面和截图。

## 配置

1. 在 [automatio.ai/integrations](https://automatio.ai/integrations) 创建 API Key。如需执行任务，请为该密钥开启智能体权限。
2. 从 MaxKB 工具商店添加本工具，在启动参数 `API Key` 中填写密钥，然后启用工具。
3. 在智能体或工作流中传入 `action` 和 `text`。

## 参数

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `action` | 是 | 要执行的操作，见下表 |
| `text` | 是 | 操作的内容，见下表 |

| `action` | `text` | 返回 |
| --- | --- | --- |
| `run_task` | 完整的任务目标（智能体看不到当前对话） | `task_id`、`status`、`result` |
| `get_task` | 任务 ID | `task_id`、`status`、`result` |
| `search` | 搜索内容 | 结果列表：`title`、`url`、`description`、`date` |
| `read_page` | 以 `https://` 开头的网址 | `url`、`title`、`content`（Markdown） |
| `screenshot` | 以 `https://` 开头的网址 | `url`、`screenshot_url` |

`run_task` 最多等待 180 秒。更长的任务会继续运行并返回 `status: running`，之后可用 `get_task` 和 `task_id` 读取结果。

## 调用示例

```json
{"action": "run_task", "text": "在维也纳三家最大博物馆的官网上查找当前开放时间，用表格回答：博物馆、开放时间、来源网址。"}
```

```json
{"action": "read_page", "text": "https://example.com"}
```

返回：

```json
{"url": "https://example.com", "title": "Example Domain", "content": "This domain is for use in documentation examples ..."}
```

请求失败时抛出异常，并说明原因和处理方法。

## 说明

- 每次调用会消耗 Automatio 账户的积分，价格见 [automatio.ai/pricing](https://automatio.ai/pricing)。
- 工具只把 `text` 的内容发送到 `https://automatio.ai/api/v1`。
- 仅使用 MaxKB 自带的 `requests`，无需安装其他依赖。
- 开源协议：MIT。

## English

Give a task to an Automatio AI agent, which searches and reads the web on its own and writes the answer. Or search the web, read a page as Markdown, or take a screenshot directly. Create an API key at [automatio.ai/integrations](https://automatio.ai/integrations), paste it into **API Key**, and pass `action` and `text` as in the tables above.

Questions: support@automatio.ai

## 版本

- 1.0.0：首个版本。
