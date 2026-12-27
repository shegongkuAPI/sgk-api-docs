# 快速开始

接入分为三步：获取 Token、设置 Base URL、发出第一个请求。所有端点使用相同的请求方式与鉴权头。

## 1. 获取访问凭证

通过 Telegram 机器人 [@duolabot (https://t.me/duolabot?start=1)](https://t.me/duolabot?start=1) 领取 API Token，接口当前不收取费用；额度用尽后无需重新申请，可由客服追加。

拿到 Token 后，所有请求都通过请求头携带：

```
Authorization: Bearer $TOKEN
```

## 2. 设置 Base URL

```bash
export API_URL=https://api.example.com
export TOKEN=your_token_here
```

## 3. 发出第一个请求

以「手机号精确检索」为例：

```bash
curl -X POST "$API_URL/api/v1/query/mobile/term" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"mobile":"13800000000","page":1,"size":10,"index":[]}'
```

响应结构如下：

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "page": 1,
    "size": 10,
    "total": { "value": 3, "exact": true },
    "items": [{ "name": "张*", "mobile": "138****0000" }],
    "pagination": { "current_page": 1, "has_next": false }
  }
}
```

## 4. 三个通用参数

| 参数 | 作用 |
| --- | --- |
| `page` / `size` | 页码与每页条数，默认 1 / 100 |
| `index` | 限定库列表，`[]` 表示全部 |
| `number_of_placeholders` | 固定位置的通配符端点的通配符 `*` 个数，位置由端点路径决定；自由组合端点（`/placeholder/custom`）不需要此参数，`*` 直接写在字段值中 |

下一步：[接口总览](api-index.md) · [字段字典](fields/index.md)
