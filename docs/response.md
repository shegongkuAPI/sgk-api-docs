# 响应结构

所有端点返回同一层外壳 `{{code, msg, data}}`。`data` 里再分三块：`items` 记录数组、`pagination` 分页信息，以及几个与计费、耗时相关的元数据。理解这一层，之后看任何端点都不用再猜。

## 外壳字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | int | 200 成功；非 200 见错误码 |
| `msg` | string | 状态描述 |
| `data` | object | 业务数据 |

## `data` 字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `page` / `size` | int | 当前页与页大小 |
| `total.value` | int | 命中总数 |
| `total.exact` | bool | 总数是否精确（模糊检索可能为估算） |
| `took_ms` | int | 检索耗时 |
| `token_estimate` | int | 结果令牌预估 |
| `token_amount` | int | 实际计费令牌 |
| `magnification` | number | 计费倍率 |
| `items` | array | 记录数组 |
| `pagination` | object | `current_page / page_size / prev_page / next_page / has_prev / has_next` |

## 分页约定

- `size` 的上限由服务端配置，超出会被截断。
- 判断是否继续翻页，看 `pagination.has_next`，不要用 `total` 去推。模糊检索下 `exact` 可能为 `false`，用它算页数会错。

## 错误码

| code | 含义 | 处理 |
| --- | --- | --- |
| 401 | 凭证缺失或失效 | 检查 `Authorization` |
| 403 | 无权限 / 额度耗尽 | 核对套餐与余额 |
| 422 | 参数校验失败 | 对照端点参数表 |
| 429 | 触发限速 | 退避重试 |
| 500 | 服务端异常 | 重试并记录请求体 |
