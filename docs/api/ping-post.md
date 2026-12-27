# 账户管理：服务检测（POST）

本端点用于检测接口连通性，携带 Token 时同时校验鉴权状态。

## 接口定义

| 项 | 值 |
| --- | --- |
| 方法 | `POST` |
| 路径 | `/api/v1/ping` |
| 鉴权 | `Authorization: Bearer $TOKEN` |
| 返回 | JSON |

## 适用场景

账户管理用于查询账户信息、余额与 API 配额，也用于获取字段映射表与地区映射表。服务检测用于确认接口连通性与 Token 状态。

## 请求示例

```bash
curl -X POST 'https://api.example.com/api/v1/ping?t=1767225600' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $TOKEN' \
  -d '{}'
```

```python
import requests

resp = requests.post(
    "https://api.example.com/api/v1/ping?t=1767225600",
    headers={"Authorization": "Bearer $TOKEN"},
    json={},
    timeout=15,
)
print(resp.json())
```

## 请求参数

| 参数 | 类型 | 必填 | 默认 | 说明 |
| --- | --- | --- | --- | --- |
| `t` | integer | 否 | — | 时间戳，由客户端在每次请求时生成 |

## 响应

返回 JSON，`code` 为状态码，`msg` 为提示信息，`data` 为返回内容。

## 常见问题

### 这个端点需要什么鉴权？

请求头携带 `Authorization: Bearer $TOKEN`，使用与查询端点相同的 Token。

### 响应是什么结构？

返回 JSON，`code` 为状态码，`msg` 为提示信息，`data` 为返回内容。


## 相关端点

- [账户管理 · 获取字段映射表](field-json.md)
- [账户管理 · 获取地区映射表](area-mapping-json.md)
- [账户管理 · 获取账户信息](manage-account.md)
- [账户管理 · 获取账户余额](manage-balance.md)
- [账户管理 · 获取赠送余额](manage-points.md)
