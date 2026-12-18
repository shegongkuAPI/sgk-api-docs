# 姓名 · 两端 + 混合 + 通配符模糊检索

本端点属于社工库 API 的姓名查询能力，接收 number_of_placeholders_prefix、number_of_placeholders_suffix、query，按两端、混合、通配符匹配记录，返回命中的分页结果。

## 接口定义

| 项 | 值 |
| --- | --- |
| 方法 | `POST` |
| 路径 | `/api/v1/query/name/fuzzy/placeholder/before_and_after/hybrid` |
| 鉴权 | `Authorization: Bearer $TOKEN` |
| 返回 | JSON，`data.items` 记录数组 + `data.pagination` 分页信息 |

## 适用场景

中文姓名存在同音与多写法的问题。本族端点支持中文、拼音、中英混合三种写法，避免因写法不一致而遗漏记录。

通配符的位置由所调用的端点决定：`/placeholder/prefix`、`/placeholder/suffix`、`/placeholder/center`、`/placeholder/before_and_after` 分别对应前缀、后缀、中间与两端；请求体中的 `number_of_placeholders` 只指定占位符的个数。

通过 `index` 指定库列表，可将检索限定在指定数据集，减少无效扫描。

## 请求示例

```bash
curl -X POST 'https://api.example.com/api/v1/query/name/fuzzy/placeholder/before_and_after/hybrid' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $TOKEN' \
  -d '{"number_of_placeholders_prefix": 1, "number_of_placeholders_suffix": 1, "query": "林", "page": 1, "size": 10, "index": []}'
```

```python
import requests

resp = requests.post(
    "https://api.example.com/api/v1/query/name/fuzzy/placeholder/before_and_after/hybrid",
    headers={"Authorization": "Bearer $TOKEN"},
    json={"number_of_placeholders_prefix": 1, "number_of_placeholders_suffix": 1, "query": "林", "page": 1, "size": 10, "index": []},
    timeout=15,
)
data = resp.json()["data"]
for item in data["items"]:
    print(item["name"], item.get("mobile"))
```

## 请求参数

| 参数 | 类型 | 必填 | 默认 | 说明 |
| --- | --- | --- | --- | --- |
| `number_of_placeholders_prefix` | integer | 是 | — | 开头占位符数量 |
| `number_of_placeholders_suffix` | integer | 是 | — | 结尾占位符数量 |
| `query` | string | 是 | — | 中间部分: ,自适应中文/拼音 |
| `page` | integer | 否 | 1 | 页码 |
| `size` | integer | 否 | 100 | 条数 |
| `index` | array | 否 | 所有 | 只查询指定数据库列表 |

其中 `index` 用于把检索限定在指定库列表，空数组表示全部库；`page` 与 `size` 分别控制页码与每页条数，二者相互独立。

## 响应示例

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "page": 1,
    "size": 10,
    "total": { "value": 1287, "exact": true },
    "took_ms": 86,
    "token_estimate": 2400,
    "token_amount": 1,
    "magnification": 1.0,
    "items": [
              "name": "李*华",
        "sex": "女",
        "birth_date": "1990-**-**",
        "province": "江苏",
        "city": "南京",
        "id_card_masked": "3201******1234",
        "source_site": "batch_20240102"
    ],
    "pagination": {
      "current_page": 1,
      "page_size": 10,
      "has_prev": false,
      "has_next": true
    }
  }
}
```

## 响应字段

| 字段 | 含义 |
| --- | --- |
| `code` | 200 表示成功，其余为错误码 |
| `data.total.value` | 命中总数，`exact=false` 时为估算值 |
| `data.took_ms` | 服务端检索耗时（毫秒） |
| `data.token_estimate` | 本次结果消耗令牌的预估量 |
| `data.token_amount` | 实际计费令牌数量 |
| `data.magnification` | 结果相对基础计费的倍率 |
| `data.items[]` | 记录数组，字段含义见[字段字典](../fields/index.md) |
| `data.pagination.has_next` | 是否还有下一页 |

## 常见问题

### 这个端点需要哪些参数？

必需参数为 `number_of_placeholders_prefix`、`number_of_placeholders_suffix`、`query`；分页参数 `page`、`size` 与库过滤 `index` 均可选，不传时走默认值。

### 为什么返回条数和 `total` 对不上？

`size` 只控制单页条数，`total.value` 才是全局命中数。当 `total.exact` 为 `false` 时，总数是索引估算出来的，翻页应以 `pagination.has_next` 为准。

### 调用有频率或结果量的限制吗？

单次请求受 `size` 上限约束，返回体量直接决定 `token_amount` 计费。大批量场景建议拆分条件、降低 `size` 后合并，比一味调大单页更稳。

### 通配符的位置与个数分别由什么决定？

位置由端点路径决定：`/placeholder/prefix`、`/suffix`、`/center`、`/before_and_after` 分别对应前缀、后缀、中间与两端。个数由请求体 `number_of_placeholders` 指定，例如 `3` 表示开头三位为通配符。占位符越多，命中范围越宽，耗时与计费随之上升。


## 相关端点

- [姓名 · 中文（精确）](name-term-name.md)
- [姓名 · 拼音（精确）](name-term-pin-yin.md)
- [姓名 · 混合（精确）](name-term-hybrid.md)
- [姓名 · 前缀+中文（模糊）](name-fuzzy-prefix-name.md)
- [姓名 · 前缀+拼音（模糊）](name-fuzzy-prefix-pin-yin.md)

<!-- keepalive: 2026-12-18T16:15:24Z -->
