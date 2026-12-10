<div align="center">

# 社工库聚合API

**百亿级真实数据 · 毫秒级响应 · 一条 API 查清一个人**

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

社工库聚合API 是一个面向开发者的百亿级数据查询平台。手机号、姓名、身份证号、地址、快递、核酸、医保——凡是能用来定位一个人的字段，都在这里。119 种查询方式覆盖身份、联系方式、企业工商、司法执行、车辆、医疗等维度，毫秒级响应，支持高并发。

给它一个残缺的信息，它还你一个完整的人。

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

所有端点统一返回 `{code, msg, data}`：`data.items` 是记录数组，`data.pagination` 负责翻页，`data.took_ms` 是服务端耗时。细节见[响应结构](docs/response.md)。

还没有 Token？打开 [@duolabot](https://t.me/duolabot) 绑定白名单，直接就能用。

## 能力

| 能力 | 端点数 | 说明 | 入口 |
| --- | --- | --- | --- |
| **手机号** | 12 | 已知完整号码反查记录，或用号段、归属地、运营商缩小范围 | [docs/api/mobile-term.md](docs/api/mobile-term.md) |
| **姓名** | 27 | 中文、拼音、中英混合三种写法下的精确与模糊检索 | [docs/api/name-term-name.md](docs/api/name-term-name.md) |
| **身份证** | 31 | 完整证号定位单条记录，或按行政区划与出生信息筛选人群 | [docs/api/id-card-term-id-card.md](docs/api/id-card-term-id-card.md) |
| **姓名与身份证** | 29 | 同时给出姓名与证号条件，把候选集合收窄到最小 | [docs/api/name-id-card-term-name-id-card.md](docs/api/name-id-card-term-name-id-card.md) |
| **姓名与手机号** | 12 | 姓名加号码片段互查，适合只记得部分号码时补齐记录 | [docs/api/name-mobile-term-name-mobile.md](docs/api/name-mobile-term-name-mobile.md) |
| **平台账号** | 3 | QQ 号、微信 ID、用户名等平台标识反查关联记录 | [docs/api/other-term-qq.md](docs/api/other-term-qq.md) |
| **多要素核验** | 4 | 判断姓名、证件号、手机号等是否指向同一条记录 | [docs/api/verify-name-and-id-card.md](docs/api/verify-name-and-id-card.md) |
| **通用查询** | 1 | 单参数跨库匹配，用于不确定字段归属时的探测 | [docs/api/normal-search.md](docs/api/normal-search.md) |

完整 119 个端点与参数，见[接口总览](docs/api-index.md)。

## 为什么快

数据规模到了百亿级，快不是靠堆机器，是靠查询路径足够短：字段统一索引、条件先剪枝再扫描、分页在服务端完成。结果是毫秒级响应，并且扛得住高并发。

## 场景

- **信息补齐**：号码、身份、地址残缺，拿已知片段补全；
- **反查**：手机号查姓名、姓名查身份证、账号查背后的人；
- **社工画像**：一个入口进去，身份、联系方式、消费、司法等多维字段一次带回；
- **核验**：多个要素是否指向同一个人；
- **人群筛选**：按地区、出生年份、性别批量定位；
- **背景调查**：企业工商、司法执行、车辆、医疗记录一次带出。

## 定价

公益免费。每个账户默认自带 **1000 美金**额度，用多少扣多少，不花钱。额度用完找客服手动加，一次加 **10 万美金**，继续免费用。

## 获取 API 与联系

接口通过 Telegram 机器人提供，目前**完全免费**。

- **[@duolabot](https://t.me/duolabot)** —— 通过它免费领取 API Token（首选入口）
- **[@iduolabot](https://t.me/iduolabot)**、**[@shegongkubot](https://t.me/shegongkubot)** —— 备用机器人
- **频道**：[t.me/DLAMNews](https://t.me/DLAMNews) —— 公告与更新

额度用完不需要重新申请，找客服**自助添加**即可。产品主页在 [https://github.com/shegongkuAPI](https://github.com/shegongkuAPI)，遇到文档问题也可以直接在仓库提 issue。

## 常见问题

### API 需要申请吗？

不需要。打开 Telegram 机器人 [@duolabot](https://t.me/duolabot)，绑定白名单后直接就能用，没有审批流程，也没有排队。

### 怎么收费？

目前公益免费，默认 1000 美金额度，用多少扣多少。

### 额度用完了怎么办？

找客服手动加，一次加 10 万美金，继续免费用。

### 只有手机号前三位和后四位，能查吗？

能。用「前三位 + 后四位」端点，传 `mobile_header` 与 `suffix`，可叠加省份与运营商缩小范围。

### 返回的 total 和翻页对不上？

`total.exact=false` 时总数是索引估算，翻页以 `pagination.has_next` 为准。

## 文档

| 文档 | 内容 |
| --- | --- |
| [快速开始](docs/quickstart.md) | 三步接入，发出第一个请求 |
| [接口总览](docs/api-index.md) | 119 个端点全表 |
| [字段字典](docs/fields/index.md) | 674 个返回字段的含义 |
| [响应结构](docs/response.md) | 外壳、分页、计费、错误码 |
| [常见问题](docs/faq.md) | 接入踩坑合集 |
| [安全与隐私](docs/security.md) | 社工库是什么、怎么防 |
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

数据在接口那一侧，文档这一侧只讲怎么用。理解社工库的运作方式也是防御的一部分——[安全与隐私](docs/security.md) 里写了数据从哪来、怎么判断自己有没有被入库、怎么减少个人信息暴露。

---

<div align="center">
<sub>Built for developers · <a href="https://github.com/shegongkuAPI">github.com/shegongkuAPI</a></sub>
</div>
