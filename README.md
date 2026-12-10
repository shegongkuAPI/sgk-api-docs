<div align="center">

# 社工库聚合API

**百亿级数据 · 毫秒级响应 · 多源头核验**

![Platform](https://img.shields.io/badge/platform-Telegram-26A5E4)
![Endpoints](https://img.shields.io/badge/endpoints-119-blue)
![Fields](https://img.shields.io/badge/fields-674-blueviolet)
![Scale](https://img.shields.io/badge/data-10B%2B-success)
![Latency](https://img.shields.io/badge/latency-ms-brightgreen)
![Pricing](https://img.shields.io/badge/pricing-free-success)

[在线文档](https://shegongkuapi.github.io/sgk-api-docs) · [快速开始](docs/quickstart.md) · [接口总览](docs/api-index.md) · [字段字典](docs/fields/index.md) · [获取 API](docs/about.md)

</div>

---

## 概览

社工库聚合API 为开发者构建简单易用、响应迅速、稳定可靠的中国大陆隐私泄露数据查询服务。全面支持姓名、身份证、手机号、地址、快递、医疗等多种查询方式，提供 119 个查询端点与 674 个返回字段，实现数据的精准检索与多源核验。

所有端点统一采用 `POST /api/v1/query/**` 形式，请求参数与响应结构保持一致，便于批量接入与统一封装。

## 快速开始

```bash
curl -X POST "https://api.example.com/api/v1/query/mobile/term" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"mobile":"13800000000","page":1,"size":10,"index":[]}'
```

```python
import requests

resp = requests.post(
    "https://api.example.com/api/v1/query/mobile/term",
    headers={"Authorization": "Bearer $TOKEN"},
    json={"mobile": "13800000000", "page": 1, "size": 10, "index": []},
)
print(resp.json()["data"]["items"])
```

所有端点统一返回 `{code, msg, data}`：`data.items` 为记录数组，`data.pagination` 负责翻页，`data.took_ms` 为服务端耗时。详见[响应结构](docs/response.md)。

尚未获取 Token 时，可通过 [@duolabot](https://t.me/duolabot) 绑定白名单后直接使用。

## 能力

| 能力 | 端点数 | 说明 | 入口 |
| --- | --- | --- | --- |
| **手机号** | 12 | 已知完整号码反查记录，或按号段、归属地、运营商收窄范围 | [docs/api/mobile-term.md](docs/api/mobile-term.md) |
| **姓名** | 27 | 中文、拼音、中英混合三种写法下的精确与模糊检索 | [docs/api/name-term-name.md](docs/api/name-term-name.md) |
| **身份证** | 31 | 完整证号定位单条记录，或按行政区划与出生信息筛选人群 | [docs/api/id-card-term-id-card.md](docs/api/id-card-term-id-card.md) |
| **姓名与身份证** | 29 | 同时提供姓名与证号条件，收窄候选记录范围 | [docs/api/name-id-card-term-name-id-card.md](docs/api/name-id-card-term-name-id-card.md) |
| **姓名与手机号** | 12 | 姓名与号码片段互查，适用于仅掌握部分号码的情形 | [docs/api/name-mobile-term-name-mobile.md](docs/api/name-mobile-term-name-mobile.md) |
| **平台账号** | 3 | 以 QQ 号、微信 ID、用户名等平台标识反查关联记录 | [docs/api/other-term-qq.md](docs/api/other-term-qq.md) |
| **多要素核验** | 4 | 判断姓名、证件号、手机号等要素是否指向同一条记录 | [docs/api/verify-name-and-id-card.md](docs/api/verify-name-and-id-card.md) |
| **通用查询** | 1 | 单参数跨库匹配，用于字段归属不确定时的探测 | [docs/api/normal-search.md](docs/api/normal-search.md) |

全部 119 个端点及其参数，见[接口总览](docs/api-index.md)。

## 性能

在百亿级数据规模下，响应速度取决于查询路径的长度。平台对字段统一建立索引，查询条件先行剪枝再执行扫描，分页在服务端完成，因此端到端响应维持在毫秒级，并可承载高并发访问。

## 场景

- **信息补全**：号码、身份、地址等字段残缺时，以已知片段补全记录；
- **反查核验**：由手机号查姓名、由姓名查身份证、由账号标识查关联记录；
- **多源核验**：同一要素在多个数据源之间交叉比对，确认是否指向同一人；
- **综合画像**：通过单一入口返回身份、联系方式、消费、司法等多维字段；
- **人群筛选**：按地区、出生年份、性别等条件批量定位记录；
- **背景调查**：企业工商、司法执行、车辆、医疗记录一次返回。

## 定价

接口当前以公益方式提供，不收取费用。每个账户默认附带 **1000 美元**额度，按实际用量扣减；额度用尽后可由客服追加，单次追加 **10 万美元**，追加后继续免费使用。

## 获取 API 与联系

接口通过 Telegram 机器人发放，当前不收取费用。

- **[@duolabot](https://t.me/duolabot)**：免费领取 API Token 的首选入口
- **[@iduolabot](https://t.me/iduolabot)**、**[@shegongkubot](https://t.me/shegongkubot)**：备用机器人
- **频道**：[t.me/DLAMNews](https://t.me/DLAMNews)：公告与版本更新

额度用尽后无需重新申请，可由客服自助追加。产品主页为 [https://github.com/shegongkuAPI](https://github.com/shegongkuAPI)，文档问题可直接在仓库提交 issue。

## 常见问题

### 是否需要申请 API？

无需申请。通过 Telegram 机器人 [@duolabot](https://t.me/duolabot) 绑定白名单后即可使用，无审批流程，无排队等待。

### 如何计费？

当前以公益方式提供，默认附带 1000 美元额度，按实际用量扣减。

### 额度用尽后如何处理？

由客服手动追加，单次追加 10 万美元，追加后继续免费使用。

### 仅掌握手机号前三位与后四位时可以查询吗？

可以。使用「前三位 + 后四位」端点，传入 `mobile_header` 与 `suffix`，并可按省份与运营商进一步收窄范围。

### 返回的 `total` 与翻页记录数不一致时如何处理？

`total.exact=false` 时总数为索引估算值，翻页请以 `pagination.has_next` 为准。

## 文档

| 文档 | 内容 |
| --- | --- |
| [快速开始](docs/quickstart.md) | 三步接入，发出第一个请求 |
| [接口总览](docs/api-index.md) | 119 个端点全表 |
| [字段字典](docs/fields/index.md) | 674 个返回字段的含义 |
| [响应结构](docs/response.md) | 外壳、分页、计费、错误码 |
| [常见问题](docs/faq.md) | 接入常见问题汇总 |
| [安全与隐私](docs/security.md) | 社工库的构成与防护方式 |
| [关于本产品](docs/about.md) | 获取 API 与联系方式 |

## 字段字典（674 个字段）

| 字段域 | 字段数 | 字典 |
| --- | --- | --- |
| 地域与地址 | 30 | [fields/地域与地址.md](docs/fields/地域与地址.md) |
| 身份与证件 | 29 | [fields/身份与证件.md](docs/fields/身份与证件.md) |
| 工作与履历 | 25 | [fields/工作与履历.md](docs/fields/工作与履历.md) |
| 企业工商 | 25 | [fields/企业工商.md](docs/fields/企业工商.md) |
| 酒店与消费 | 22 | [fields/酒店与消费.md](docs/fields/酒店与消费.md) |
| 联系方式 | 20 | [fields/联系方式.md](docs/fields/联系方式.md) |
| 金融与银行卡 | 19 | [fields/金融与银行卡.md](docs/fields/金融与银行卡.md) |
| 教育与学籍 | 18 | [fields/教育与学籍.md](docs/fields/教育与学籍.md) |
| 车辆与出行 | 18 | [fields/车辆与出行.md](docs/fields/车辆与出行.md) |
| 医疗与健康 | 17 | [fields/医疗与健康.md](docs/fields/医疗与健康.md) |

全部字段见[字段字典索引](docs/fields/index.md)。

## 合规与安全

数据存放在接口侧，本文档仅说明使用方法。理解社工库的构成同样是防护的一部分：[安全与隐私](docs/security.md) 说明了数据的常见来源、如何判断个人信息是否已被收录，以及如何降低个人信息暴露面。

---

<div align="center">
<sub>为开发者构建 · <a href="https://github.com/shegongkuAPI">github.com/shegongkuAPI</a></sub>
</div>
