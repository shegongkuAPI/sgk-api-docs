# 账户管理：获取账户信息

本端点返回账户相关信息，请求需携带 Token。

## 接口定义

| 项 | 值 |
| --- | --- |
| 方法 | `GET` |
| 路径 | `/api/v1/query/manage/account` |
| 鉴权 | `Authorization: Bearer $TOKEN` |
| 返回 | JSON |

## 适用场景

账户管理用于查询账户信息、余额与 API 配额，也用于获取字段映射表与地区映射表。服务检测用于确认接口连通性与 Token 状态。

## 请求示例

```bash
curl -X GET 'https://api.example.com/api/v1/query/manage/account' \
  -H 'Authorization: Bearer $TOKEN'
```

```python
import requests

resp = requests.get(
    "https://api.example.com/api/v1/query/manage/account",
    headers={"Authorization": "Bearer $TOKEN"},
    timeout=15,
)
print(resp.json())
```

## 请求参数

本端点不需要请求参数。

## 响应

返回 JSON，`code` 为状态码，`msg` 为提示信息，`data` 为返回内容。

## 常见问题

### 这个端点需要什么鉴权？

请求头携带 `Authorization: Bearer $TOKEN`，使用与查询端点相同的 Token。

### 响应是什么结构？

返回 JSON，`code` 为状态码，`msg` 为提示信息，`data` 为返回内容。


## 相关端点

- [账户管理 · 服务检测+Ping（GET）](ping-get.md)
- [账户管理 · 服务检测+Ping（POST）](ping-post.md)
- [账户管理 · 获取字段映射表](field-json.md)
- [账户管理 · 获取地区映射表](area-mapping-json.md)
- [账户管理 · 获取账户余额](manage-balance.md)

<!-- keepalive: 2026-12-31T17:54:23Z -->
