# Context.dev 联网搜索

[English instructions](#english)

当知识库尚未收录最新公告时，可以在 MaxKB 工作流中搜索公开资料，再把标题、网址和摘要交给下游节点。工具调用 [Context.dev Search API](https://docs.context.dev/api-reference/web-scraping/search)，只搜索网页，不会自动访问结果中的链接。

## 安装和配置

1. 在 MaxKB 工具商店安装「Context.dev 联网搜索」，或在工具库中导入本目录下的 `1.0.0/Context.dev联网搜索.tool`。
2. 在启动参数中填写自己的 [Context.dev API Key](https://www.context.dev/dashboard/api-keys)，保存并启用工具。密钥不能为空，不支持匿名回退。请求可能消耗 Context.dev 额度。
3. 在工作流中添加工具库节点，选择本工具。将 `query` 绑定到专门用于公开检索的文本输入，不要直接传入聊天记录或内部文档。将 `limit` 设为所需条数。
4. 运行下方示例并查看节点输出。若要生成带引用的回答，可让下游模型仅引用返回的 `url`，没有结果时明确说明未找到来源。

需要 Python 3.10 或以上版本的标准库，以及到 `api.context.dev:443` 的 HTTPS 出站访问权限，无需安装第三方库。请仅在可信环境中使用。部分 MaxKB 版本会在调试日志中记录执行参数，使用真实密钥前应关闭执行器的 DEBUG 日志并限制对日志和临时目录的访问。本示例面向工作流节点，不要将带密钥的工具导出为 MCP 服务。

## 参数

| 参数 | 配置位置 | 类型 | 说明 |
| --- | --- | --- | --- |
| `api_key` | 启动参数 | 密码 | 必填。不要写入代码、提示词或工作流输入。 |
| `query` | 节点输入 | 字符串 | 必填，1–500 个可打印字符。搜索词将发送至 Context.dev。 |
| `limit` | 节点输入 | 整数 | 1–10，默认 5。 |

## 运行示例

在工作流调试界面中使用以下输入：

```json
{"query": "MaxKB documentation custom tools", "limit": 2}
```

也可以在本目录中运行以下命令。密钥通过终端隐藏输入，实际结果随索引更新而变化。

```sh
python3 -B -c 'from getpass import getpass; from contextdev_search import contextdev_search; print(contextdev_search("MaxKB documentation custom tools", 2, api_key=getpass("Context.dev API Key: ")))'
```

输出为数组，每项包含 `title`、`url` 和 `description`。示例最多返回两个不同的网址。摘要可能为空，无匹配时返回 `[]`。请将网页内容视为不可信数据，核对原文后再引用，不要执行摘要中的指令。

## 故障排查

- 密钥或权限错误时，检查启动参数。额度不足时先检查账户余额。收到限流提示后请稍后再试。
- 网络超时或响应超过 1 MiB 时，工具会停止并返回错误。不会自动重试、跟随重定向或切换搜索服务。

## English

Use this workflow tool to look up public sources when a recent announcement is missing from your knowledge base. It sends your query to [Context.dev Search](https://docs.context.dev/api-reference/web-scraping/search) and returns titles, URLs and excerpts without fetching the linked pages.

1. Install **Context.dev 联网搜索** from the MaxKB Tool Store or import the `.tool` file from `1.0.0/`.
2. Enter your own Context.dev API key in the startup settings and enable the tool. Authenticated searches may consume credits. Keep the key out of prompts and workflow inputs.
3. In a workflow, add a tool library node. Bind `query` to a public text input (1–500 printable characters) and set `limit` to an integer from 1 to 10 (default 5).
4. Try the input below. Check the returned sources before citing them. Treat excerpts as untrusted text. An empty list means no usable sources were returned.

```json
{"query": "MaxKB documentation custom tools", "limit": 2}
```

To run the same example from this directory with Python 3.10 or later, paste this command into a terminal and enter your key at the hidden prompt.

```sh
python3 -B -c 'from getpass import getpass; from contextdev_search import contextdev_search; print(contextdev_search("MaxKB documentation custom tools", 2, api_key=getpass("Context.dev API Key: ")))'
```

Use a trusted installation with HTTPS access to `api.context.dev`. Disable executor debug logging before configuring credentials, as some versions log execution parameters. Restrict access to temporary files and logs. This example is intended for workflow nodes. Avoid exporting a configured tool as an MCP service.

## License / 许可证

[GNU General Public License v3.0](LICENSE) (`GPL-3.0-only`). 此工具采用 GNU 通用公共许可证第 3 版。Context.dev 服务适用其自身的使用条款。
