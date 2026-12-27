# 精确姓名 + 模糊身份证 · 出生日期区间 + 年份 + 月份 + 天数 + 性别检索

本端点属于社工库 API 的姓名-身份证组合查询能力，接收 sex、name、year_start、year_end、month_start、month_end、day_start、day_end，按出生日期区间 + 年份 + 月份 + 天数 + 性别匹配记录，返回命中的分页结果。

## 接口定义

| 项 | 值 |
| --- | --- |
| 方法 | `POST` |
| 路径 | `/api/v1/query/name_id_card/fuzzy/birthday_range_year_month_day_and_sex` |
| 鉴权 | `Authorization: Bearer $TOKEN` |
| 返回 | JSON，`data.items` 记录数组 + `data.pagination` 分页信息 |

## 适用场景

姓名与证号单独使用时，前者命中过多、后者范围过窄。两者组合可收窄候选记录。

通过 `index` 指定库列表，可将检索限定在指定数据集，减少无效扫描。

## 请求示例

```bash
curl -X POST 'https://api.example.com/api/v1/query/name_id_card/fuzzy/birthday_range_year_month_day_and_sex' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $TOKEN' \
  -d '{"sex": 0, "name": "张伟", "year_start": 2006, "year_end": 2007, "month_start": 8, "month_end": 9, "day_start": 30, "day_end": 31, "page": 1, "size": 10, "index": []}'
```

```python
import requests

resp = requests.post(
    "https://api.example.com/api/v1/query/name_id_card/fuzzy/birthday_range_year_month_day_and_sex",
    headers={"Authorization": "Bearer $TOKEN"},
    json={"sex": 0, "name": "张伟", "year_start": 2006, "year_end": 2007, "month_start": 8, "month_end": 9, "day_start": 30, "day_end": 31, "page": 1, "size": 10, "index": []},
    timeout=15,
)
data = resp.json()["data"]
for item in data["items"]:
    print(item["name"], item.get("mobile"))
```

## 请求参数

| 参数 | 类型 | 必填 | 默认 | 说明 |
| --- | --- | --- | --- | --- |
| `sex` | integer | 是 | — | 性别：0=女，1=男 |
| `name` | string | 是 | — | 混合精确搜索：自适应中文/拼音 |
| `year_start` | integer | 是 | — | 开始年份 |
| `year_end` | integer | 是 | — | 结束年份 |
| `month_start` | integer | 是 | — | 开始月份 |
| `month_end` | integer | 是 | — | 结束月份 |
| `day_start` | integer | 是 | — | 开始天数 |
| `day_end` | integer | 是 | — | 结束天数 |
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
        "name": "赵*",
        "id_card_masked": "5101******5678",
        "sex": "女",
        "mobile": "159****2233",
        "province": "四川",
        "city": "成都"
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

必需参数为 `sex`、`name`、`year_start`、`year_end`、`month_start`、`month_end`、`day_start`、`day_end`；分页参数 `page`、`size` 与库过滤 `index` 均可选，不传时走默认值。

### 为什么返回条数和 `total` 对不上？

`size` 只控制单页条数，`total.value` 才是全局命中数。当 `total.exact` 为 `false` 时，总数是索引估算出来的，翻页应以 `pagination.has_next` 为准。

### 调用有频率或结果量的限制吗？

单次请求受 `size` 上限约束，返回体量直接决定 `token_amount` 计费。大批量场景建议拆分条件、降低 `size` 后合并，比一味调大单页更稳。


## 相关端点

- [姓名-身份证 · 精确姓名+模糊身份证（通配符+任意位置）](name-id-card-placeholder-custom.md)
- [姓名-身份证 · 模糊姓名+模糊身份证（双通配符+任意位置）](name-id-card-placeholder-any-custom.md)
- [姓名-身份证 · 精确姓名+模糊身份证（归属地+出生日期）](name-id-card-fuzzy-area-and-birthday.md)
- [姓名-身份证 · 精确姓名+模糊身份证（归属地+出生日期+性别）](name-id-card-fuzzy-area-and-birthday-and-sex.md)
- [姓名-身份证 · 精确姓名+模糊身份证（归属地+出生年份）](name-id-card-fuzzy-area-and-year.md)
