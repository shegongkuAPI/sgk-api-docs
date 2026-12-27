# 精确姓名 + 模糊手机号 · 精确前三位 + 精确后四位 + 模糊归属地检索

本端点属于社工库 API 的姓名-手机号组合查询能力，接收 name、mobile_header、suffix、province、city、carrier，按精确前三位 + 精确后四位 + 模糊归属地匹配记录，返回命中的分页结果。

## 接口定义

| 项 | 值 |
| --- | --- |
| 方法 | `POST` |
| 路径 | `/api/v1/query/name_mobile/fuzzy/header_and_area_and_suffix4` |
| 鉴权 | `Authorization: Bearer $TOKEN` |
| 返回 | JSON，`data.items` 记录数组 + `data.pagination` 分页信息 |

## 适用场景

姓名与手机号常成对出现，使用者常只掌握其一。本族端点支持从任一侧出发，用另一侧的片段交叉匹配。

通过 `index` 指定库列表，可将检索限定在指定数据集，减少无效扫描。

## 请求示例

```bash
curl -X POST 'https://api.example.com/api/v1/query/name_mobile/fuzzy/header_and_area_and_suffix4' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $TOKEN' \
  -d '{"name": "李凯亮", "mobile_header": "150", "suffix": "0877", "province": "河南", "city": "商丘", "carrier": "移动", "page": 1, "size": 10, "index": []}'
```

```python
import requests

resp = requests.post(
    "https://api.example.com/api/v1/query/name_mobile/fuzzy/header_and_area_and_suffix4",
    headers={"Authorization": "Bearer $TOKEN"},
    json={"name": "李凯亮", "mobile_header": "150", "suffix": "0877", "province": "河南", "city": "商丘", "carrier": "移动", "page": 1, "size": 10, "index": []},
    timeout=15,
)
data = resp.json()["data"]
for item in data["items"]:
    print(item["name"], item.get("mobile"))
```

## 请求参数

| 参数 | 类型 | 必填 | 默认 | 说明 |
| --- | --- | --- | --- | --- |
| `name` | string | 是 | — | 混合精确搜索：自适应中文/拼音 |
| `mobile_header` | string | 是 | — | 手机号前3位 |
| `suffix` | string | 是 | — | 手机号后2位 |
| `province` | string | 是 | — | 省份 |
| `city` | string | 否 | 见说明 | 市区 |
| `carrier` | string | 否 | 见说明 | 运营商 |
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
      {
        "name": "陈*",
        "mobile": "186****7788",
        "phone_attribution": "浙江杭州",
        "province": "浙江",
        "city": "杭州"
      }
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

必需参数为 `name`、`mobile_header`、`suffix`、`province`；分页参数 `page`、`size` 与库过滤 `index` 均可选，不传时走默认值。

### 为什么返回条数和 `total` 对不上？

`size` 只控制单页条数，`total.value` 才是全局命中数。当 `total.exact` 为 `false` 时，总数是索引估算出来的，翻页应以 `pagination.has_next` 为准。

### 调用有频率或结果量的限制吗？

单次请求受 `size` 上限约束，返回体量直接决定 `token_amount` 计费。大批量场景建议拆分条件、降低 `size` 后合并，比一味调大单页更稳。


## 相关端点

- [姓名-手机号 · 精确姓名+模糊手机号（通配符+任意位置）](name-mobile-fuzzy-placeholder-custom.md)
- [姓名-手机号 · 模糊姓名+模糊手机号（双通配符+任意位置）](name-mobile-fuzzy-placeholder-any-custom.md)
- [姓名-手机号 · 精确姓名+模糊手机号（精确前三位+精确后两位）](name-mobile-fuzzy-header-and-suffix-2.md)
- [姓名-手机号 · 精确姓名+模糊手机号（精确前三位+精确后四位）](name-mobile-fuzzy-header-and-suffix-4.md)
- [姓名-手机号 · 精确姓名+模糊手机号（精确前三位+模糊归属地）](name-mobile-fuzzy-header-and-area.md)
