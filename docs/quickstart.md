# 快速开始

接一个请求其实就三步：拿到 Token、定好 Base URL、发一个 `POST`。整份文档里所有端点都遵循同样的格式，学会一个就都通了。

## 1. 获取访问凭证（免费）

通过 Telegram 机器人 [@duolabot](https://t.me/duolabot) 免费领取 API Token。目前接口**完全免费**；额度用完不需要重新申请，找客服**自助添加**即可。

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

返回的结构是统一的：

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
| `page` / `size` | 分页，默认 1 / 100 |
| `index` | 限定库列表，`[]` 表示全部 |
| `placeholder` | 通配符 `*` 的位置控制 |

下一步：[接口总览](api-index.md) · [字段字典](fields/index.md)
