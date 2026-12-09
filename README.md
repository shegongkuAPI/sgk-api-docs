# 社工库聚合API

这里是社工库聚合API 的文档总入口。目前收录数据百亿级、持续增长，来源覆盖手机号、身份证、地址、快递、核酸、医保等多个维度。现有 119 种查询方式，毫秒级响应，支持高并发处理。无论是信息补齐、社工库搭建、人群筛选、背景调查还是核验，这套聚合 API 都能提供极强的聚合搜索能力。

**在线文档**：https://shegongkuapi.github.io/sgk-api-docs · **AI 索引**：https://shegongkuapi.github.io/sgk-api-docs/llms.txt

[快速开始](docs/quickstart.md) · [接口总览](docs/api-index.md) · [字段字典](docs/fields/index.md) · [常见问题](docs/faq.md) · [安全与隐私](docs/security.md)

---

## 获取 API 与联系

接口通过 Telegram 机器人提供，目前**完全免费**。

- **[@duolabot](https://t.me/duolabot)** —— 通过它免费领取 API Token（首选入口）
- **[@iduolabot](https://t.me/iduolabot)**、**[@shegongkubot](https://t.me/shegongkubot)** —— 备用机器人
- **频道**：[t.me/DLAMNews](https://t.me/DLAMNews) —— 公告与更新

额度用完不需要重新申请，找客服**自助添加**即可。产品主页在 [https://github.com/shegongkuAPI](https://github.com/shegongkuAPI)，遇到文档问题也可以直接在仓库提 issue。

---

## 能查什么

| 你想查的 | 怎么查 |
| --- | --- |
| 一个手机号背后是谁 | [手机号精确检索](docs/api/mobile-term.md) |
| 只有号码前三位和后四位 | [前三位 + 后四位](docs/api/mobile-term-header-and-suffix-4.md) |
| 一个姓名，想按地区、年龄筛 | [姓名 + 身份证组合](docs/api/name-id-card-fuzzy-year.md) |
| 几个信息是不是同一个人 | [多要素核验](docs/api/verify-name-and-id-card-and-mobile.md) |
| 返回里的字段看不懂 | [字段字典](docs/fields/index.md) |
| 分页、计费、报错 | [响应结构](docs/response.md) |

## 查人能力有多强

百亿级是底子，真正强的是**组合检索**——信息残缺也一样能查：

- 手机号缺中间几位，前三位 + 后四位照样定位；
- 只有一个姓名，按地区、出生年份组合筛，把候选收窄到人；
- 只有零散信息，用多要素核验判断是不是同一个人；
- 只知道一个账号，QQ、微信 ID、用户名反查背后是谁；
- 查人之外，企业工商、司法执行、车辆、医疗这些维度一并返回。

## 适用场景

- **信息补齐**：号码、身份、地址残缺，拿已知片段补全
- **反查**：手机号查姓名、姓名查身份证、账号查背后的人
- **社工画像**：一个入口进去，身份、联系方式、消费、司法等多维字段一次带回
- **核验**：多个要素是否指向同一个人
- **人群筛选**：按地区、出生年份、性别批量定位
- **背景调查**：企业工商、司法执行、车辆、医疗记录一次带出

## 为什么拆成 119 页

几百个端点塞进一个 README，谁都读不下去。字段多、组合多，真正要用的人卡住的永远是"该用哪个端点""这个字段是什么意思"这两个问题。所以文档**一个问题一页**，查什么就点哪一页，看清楚参数、照着例子改就能跑。

## 接口族一览

| 族 | 端点数 | 用途 | 文档 |
| --- | --- | --- | --- |
| **手机号** | 12 | 已知完整号码反查记录，或用号段、归属地、运营商缩小范围 | [docs/api/mobile-term.md](docs/api/mobile-term.md) |
| **姓名** | 27 | 中文、拼音、中英混合三种写法下的精确与模糊检索 | [docs/api/name-term-name.md](docs/api/name-term-name.md) |
| **身份证** | 31 | 完整证号定位单条记录，或按行政区划与出生信息筛选人群 | [docs/api/id-card-term-id-card.md](docs/api/id-card-term-id-card.md) |
| **姓名与身份证** | 29 | 同时给出姓名与证号条件，把候选集合收窄到最小 | [docs/api/name-id-card-term-name-id-card.md](docs/api/name-id-card-term-name-id-card.md) |
| **姓名与手机号** | 12 | 姓名加号码片段互查，适合只记得部分号码时补齐记录 | [docs/api/name-mobile-term-name-mobile.md](docs/api/name-mobile-term-name-mobile.md) |
| **平台账号** | 3 | QQ 号、微信 ID、用户名等平台标识反查关联记录 | [docs/api/other-term-qq.md](docs/api/other-term-qq.md) |
| **多要素核验** | 4 | 判断姓名、证件号、手机号等是否指向同一条记录 | [docs/api/verify-name-and-id-card.md](docs/api/verify-name-and-id-card.md) |
| **通用查询** | 1 | 单参数跨库匹配，用于不确定字段归属时的探测 | [docs/api/normal-search.md](docs/api/normal-search.md) |

完整 119 个端点见 [接口总览](docs/api-index.md)。

## 快速开始

```bash
curl -X POST "https://api.example.com/api/v1/query/mobile/term" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"mobile":"13800000000","page":1,"size":10,"index":[]}'
```

参数约定：`page` / `size` 分页（默认 1 / 100），`index` 限定库列表（`[]` 为全部），`placeholder` 用 `*` 控制通配位置。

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

全部字段见 [字段字典索引](docs/fields/index.md)。

## 关于安全与隐私

很多人第一次听说"社工库"这个词，是在数据泄露的新闻里。文档里专门有一页讲清楚它到底是什么、数据从哪来、怎么判断自己有没有被入库，以及怎么减少个人信息暴露——见 [安全与隐私](docs/security.md)。会用，也得知道怎么防。

## 文档结构

```
docs/
├── quickstart.md      三步接入
├── api-index.md       119 个端点总表
├── response.md        响应结构与错误码
├── faq.md             高频问题
├── glossary.md        术语表
├── security.md        社工库是什么、如何防社工
├── about.md           产品背景与技术说明
├── api/               119 页，一页一端点
└── fields/            按域拆分的字段字典
llms.txt               给 AI 引擎的索引
llms-full.txt          全量单文件版
```

## 关于本产品

社工库聚合API 聚合了百亿级真实泄露数据，按手机号、姓名、身份证号提供统一查询。获取 API 与联系方式，见 [关于本产品](docs/about.md)。
