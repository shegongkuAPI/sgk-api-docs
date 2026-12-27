# 更新记录

本页记录接口清单的增量变化。最近一次同步为 2026-12-27，对应接口导出文件版本 1.1.5，导出时间 2026-12-27T09:45:45Z。此前为 130 个端点、674 个字段；当前为 147 个端点、674 个字段。

## 新增端点

本次新增 17 个端点，原有端点的路径保持不变。服务检测端点 `GET /api/v1/ping` 与 `POST /api/v1/ping` 新增查询参数 `t`，取值为客户端生成的当前时间戳。

| 能力 | 端点 | 方法 | 路径 |
| --- | --- | --- | --- |
| 手机号 | [通配符+任意位置（模糊）](api/mobile-fuzzy-placeholder-custom.md) | `POST` | `/api/v1/query/mobile/fuzzy/placeholder/custom` |
| 身份证 | [通配符+任意位置（模糊）](api/id-card-fuzzy-placeholder-custom.md) | `POST` | `/api/v1/query/id_card/fuzzy/placeholder/custom` |
| 姓名-手机号 | [精确姓名+模糊手机号（通配符+任意位置）](api/name-mobile-fuzzy-placeholder-custom.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/custom` |
| 姓名-手机号 | [模糊姓名+模糊手机号（双通配符+前缀）](api/name-mobile-fuzzy-placeholder-any-prefix.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/any/prefix` |
| 姓名-手机号 | [模糊姓名+模糊手机号（双通配符+后缀）](api/name-mobile-fuzzy-placeholder-any-suffix.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/any/suffix` |
| 姓名-手机号 | [模糊姓名+模糊手机号（双通配符+两端）](api/name-mobile-fuzzy-placeholder-any-before-and-after.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/any/before_and_after` |
| 姓名-手机号 | [模糊姓名+模糊手机号（双通配符+包含）](api/name-mobile-fuzzy-placeholder-any-center.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/any/center` |
| 姓名-手机号 | [模糊姓名+模糊手机号（双通配符+任意位置）](api/name-mobile-fuzzy-placeholder-any-custom.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/any/custom` |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+任意位置）](api/name-id-card-placeholder-custom.md) | `POST` | `/api/v1/query/name_id_card/placeholder/custom` |
| 姓名-身份证 | [模糊姓名+模糊身份证（双通配符+前缀）](api/name-id-card-placeholder-any-prefix.md) | `POST` | `/api/v1/query/name_id_card/placeholder/any/prefix` |
| 姓名-身份证 | [模糊姓名+模糊身份证（双通配符+后缀）](api/name-id-card-placeholder-any-suffix.md) | `POST` | `/api/v1/query/name_id_card/placeholder/any/suffix` |
| 姓名-身份证 | [模糊姓名+模糊身份证（双通配符+两端）](api/name-id-card-placeholder-any-before-and-after.md) | `POST` | `/api/v1/query/name_id_card/placeholder/any/before_and_after` |
| 姓名-身份证 | [模糊姓名+模糊身份证（双通配符+包含）](api/name-id-card-placeholder-any-center.md) | `POST` | `/api/v1/query/name_id_card/placeholder/any/center` |
| 姓名-身份证 | [模糊姓名+模糊身份证（双通配符+任意位置）](api/name-id-card-placeholder-any-custom.md) | `POST` | `/api/v1/query/name_id_card/placeholder/any/custom` |
| 其他标识 | [车牌号（精确）](api/other-term-license-plate.md) | `POST` | `/api/v1/query/other/term/license_plate` |
| 账户管理 | [获取字段映射表](api/field-json.md) | `GET` | `/field.json` |
| 账户管理 | [获取地区映射表](api/area-mapping-json.md) | `GET` | `/area.mapping.json` |

其中 `GET /field.json` 与 `GET /area.mapping.json` 在接口导出文件中位于「账户管理-开发中」分组。

## 命名与分组

- 姓名-手机号、姓名-身份证两个族的端点名称统一为「精确姓名 + 模糊手机号」或「精确姓名 + 模糊身份证」的写法，括号内列出具体条件，端点路径不变。
- 原「前后」统一写作「首尾」，生成后的页面标题统一使用「两端」。
- 通用查询单参数检索 `GET /api/v1/query/normal/search` 的示例值由手机号改为车牌号，单参数跨库匹配覆盖车牌号。

## 性能优化

以下端点列入本次接口更新说明的性能优化范围，请求方式、参数与响应结构均未变化。

| 能力 | 端点 | 方法 | 路径 |
| --- | --- | --- | --- |
| 姓名 | [前缀+中文（模糊）](api/name-fuzzy-prefix-name.md) | `POST` | `/api/v1/query/name/fuzzy/prefix/name` |
| 手机号 | [通配符+前缀（模糊）](api/mobile-fuzzy-placeholder-prefix.md) | `POST` | `/api/v1/query/mobile/fuzzy/placeholder/prefix` |
| 手机号 | [通配符+两端（模糊）](api/mobile-fuzzy-placeholder-before-and-after.md) | `POST` | `/api/v1/query/mobile/fuzzy/placeholder/before_and_after` |
| 手机号 | [通配符+包含（模糊）](api/mobile-fuzzy-placeholder-center.md) | `POST` | `/api/v1/query/mobile/fuzzy/placeholder/center` |
| 身份证 | [通配符+前缀（模糊）](api/id-card-fuzzy-placeholder-prefix.md) | `POST` | `/api/v1/query/id_card/fuzzy/placeholder/prefix` |
| 身份证 | [通配符+两端（模糊）](api/id-card-fuzzy-placeholder-before-and-after.md) | `POST` | `/api/v1/query/id_card/fuzzy/placeholder/before_and_after` |
| 身份证 | [通配符+包含（模糊）](api/id-card-fuzzy-placeholder-center.md) | `POST` | `/api/v1/query/id_card/fuzzy/placeholder/center` |
| 姓名-手机号 | [精确姓名+模糊手机号（通配符+前缀）](api/name-mobile-fuzzy-placeholder-prefix.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/prefix` |
| 姓名-手机号 | [精确姓名+模糊手机号（通配符+两端）](api/name-mobile-fuzzy-placeholder-before-and-after.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/before_and_after` |
| 姓名-手机号 | [精确姓名+模糊手机号（通配符+包含）](api/name-mobile-fuzzy-placeholder-center.md) | `POST` | `/api/v1/query/name_mobile/fuzzy/placeholder/center` |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+前缀）](api/name-id-card-placeholder-prefix.md) | `POST` | `/api/v1/query/name_id_card/placeholder/prefix` |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+两端）](api/name-id-card-placeholder-before-and-after.md) | `POST` | `/api/v1/query/name_id_card/placeholder/before_and_after` |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+包含）](api/name-id-card-placeholder-center.md) | `POST` | `/api/v1/query/name_id_card/placeholder/center` |

## 费率调整

下表按接口更新说明原文整理，计费单位沿用原文写法。

| 能力 | 端点 | 调整前 | 调整后 |
| --- | --- | --- | --- |
| 姓名 | [前缀+中文（模糊）](api/name-fuzzy-prefix-name.md) | 300X | 75X |
| 手机号 | [通配符+前缀（模糊）](api/mobile-fuzzy-placeholder-prefix.md) | 125X | 25X |
| 手机号 | [通配符+两端（模糊）](api/mobile-fuzzy-placeholder-before-and-after.md) | 125X | 25X |
| 手机号 | [通配符+包含（模糊）](api/mobile-fuzzy-placeholder-center.md) | 25X | 20X |
| 身份证 | [通配符+前缀（模糊）](api/id-card-fuzzy-placeholder-prefix.md) | 175X | 55X |
| 身份证 | [通配符+后缀（模糊）](api/id-card-fuzzy-placeholder-suffix.md) | 125X | 25X |
| 身份证 | [通配符+两端（模糊）](api/id-card-fuzzy-placeholder-before-and-after.md) | 150X | 55X |
| 身份证 | [通配符+包含（模糊）](api/id-card-fuzzy-placeholder-center.md) | 175X | 55X |
| 姓名-手机号 | [精确姓名+模糊手机号（通配符+前缀）](api/name-mobile-fuzzy-placeholder-prefix.md) | 50X | 25X |
| 姓名-手机号 | [精确姓名+模糊手机号（通配符+两端）](api/name-mobile-fuzzy-placeholder-before-and-after.md) | 75X | 45X |
| 姓名-手机号 | [精确姓名+模糊手机号（通配符+包含）](api/name-mobile-fuzzy-placeholder-center.md) | 50X | 25X |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+前缀）](api/name-id-card-placeholder-prefix.md) | 125 | 55X |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+后缀）](api/name-id-card-placeholder-suffix.md) | 50X | 25X |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+两端）](api/name-id-card-placeholder-before-and-after.md) | 75X | 55X |
| 姓名-身份证 | [精确姓名+模糊身份证（通配符+包含）](api/name-id-card-placeholder-center.md) | 100X | 40X |

相关页面：[接口总览](api-index.md) · [快速开始](quickstart.md) · [响应结构](response.md)
