#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
神秘生成器
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_source" if (ROOT / "_source").exists() else ROOT.parent / "_source"
DOCS = ROOT / "docs"
API_DIR = DOCS / "api"
FIELD_DIR = DOCS / "fields"

SITE_URL = "https://shegongkuapi.github.io/sgk-api-docs"
BASE_HOST = "https://api.example.com"  # 落地时替换成真实 API 域名
SAMPLE_TIMESTAMP = "1767225600"  # 文档示例中替换 Bruno 的 {{$timestamp}}

# 联系与获取 API 的入口（概览页、README、快速开始、关于页共用）
CONTACT = {
    "github": "https://github.com/shegongkuAPI",
    "bots": [
        ("@duolabot", "https://t.me/duolabot?start=1"),
        ("@iduolabot", "https://t.me/iduolabot"),
        ("@shegongkubot", "https://t.me/shegongkubot"),
    ],
    "channel": ("https://t.me/DLAMNews", "t.me/DLAMNews"),
}


def contact_block() -> str:
    """联系方式区块，README 与概览页共用。"""
    return f"""## 获取 API 与联系

接口通过 Telegram 机器人发放，当前不收取费用。

- **[@duolabot (https://t.me/duolabot?start=1)](https://t.me/duolabot?start=1)**：免费领取 API Token 的首选入口
- **[@iduolabot](https://t.me/iduolabot)**：客服团队
- **[@shegongkubot](https://t.me/shegongkubot)**：备用机器人
- **频道**：[t.me/DLAMNews](https://t.me/DLAMNews)：公告与版本更新

额度用尽后无需重新申请，可由客服自助追加。产品主页为 [{CONTACT['github']}]({CONTACT['github']})，文档问题可直接在仓库提交 issue。"""


# ---------------------------------------------------------------- 端点族
FAMILIES = {
    "mobile": {
        "prefix": "手机号",
        "title": "手机号查询",
        "dir": "mobile",
        "use": "已知完整号码反查记录，或按号段、归属地、运营商收窄范围",
    },
    "name": {
        "prefix": "姓名",
        "title": "姓名查询",
        "dir": "name",
        "use": "中文、拼音、中英混合三种写法下的精确与模糊检索",
    },
    "id_card": {
        "prefix": "身份证",
        "title": "身份证号查询",
        "dir": "id-card",
        "use": "完整证号定位单条记录，或按行政区划与出生信息筛选人群",
    },
    "name_id_card": {
        "prefix": "姓名-身份证",
        "title": "姓名-身份证组合查询",
        "dir": "name-id-card",
        "use": "同时提供姓名与证号条件，收窄候选记录范围",
    },
    "name_mobile": {
        "prefix": "姓名-手机号",
        "title": "姓名-手机号组合查询",
        "dir": "name-mobile",
        "use": "姓名与号码片段互查，适用于仅掌握部分号码的情形",
    },
    "other": {
        "prefix": "其他标识",
        "title": "其他标识查询",
        "dir": "other",
        "use": "以 QQ 号、微信 ID、用户名、邮箱、护照、银行卡号、车牌号等标识反查关联记录",
    },
    "verify": {
        "prefix": "多要素核验",
        "title": "多要素一致性核验",
        "dir": "verify",
        "use": "判断姓名、证件号、手机号等要素是否指向同一条记录",
    },
    "normal": {
        "prefix": "通用查询",
        "title": "通用查询",
        "dir": "normal",
        "use": "单参数跨库匹配，用于字段归属不确定时的探测",
    },
    "manage": {
        "prefix": "账户管理",
        "title": "账户管理与服务检测",
        "dir": "account",
        "use": "账户信息、余额与 API 配额查询，字段映射表与地区映射表获取，以及服务连通性检测",
    },
}

# ---------------------------------------------------------------- 字段域
FIELD_DOMAINS = {
    "身份与证件": ["name", "id_card", "id_card_masked", "id_card_invalid", "id_type", "sex", "age",
                "birth_date", "birth_year", "nation", "nationality", "marital_status", "ethnic_group",
                "religion", "blood_type", "height", "constellation", "household_relation",
                "passport_no", "hk_macao_id_no", "hk_macao_permit_no", "tw_id_no",
                "foreigner_permit_no", "residence_permit_no", "other_id_no", "household_member_1",
                "household_member_2", "household_member_3", "household_member_4"],
    "联系方式": ["mobile", "mobile_2", "mobile_other", "phone", "phone_other", "intl_phone",
              "email", "email_other", "fax", "qq_id", "qq", "wechat_id", "username", "nickname",
              "avatar_url", "signature", "community_id", "b_id", "wei_bo_id", "uid16"],
    "地域与地址": ["province", "city", "district", "address", "address1", "street", "postal_code",
               "hometowns", "phone_attribution", "ip", "ip_location", "geo_lat", "geo_lon",
               "cur_city", "cur_town", "cur_village", "permanent_address", "hukou_district",
               "hukou_type", "community_name", "division_code", "country", "bplace", "hhplace",
               "nplace", "home_address", "homeaddress", "std_address", "dwelling_place", "site"],
    "教育与学籍": ["school", "student_id", "major", "education", "enrollment_year", "class_info",
               "xuexi", "study_mode", "exam_content", "program_duration", "department",
               "cert_no", "title_series", "title_name", "review_date", "review_committee",
               "publish_doc_no", "verify_code"],
    "工作与履历": ["company", "company_phone", "company_address", "unit", "industry", "job_type",
               "job_title", "position", "work_years", "work_place", "work_location", "work_start_date",
               "job_location", "annual_salary", "monthly_salary", "salary", "bonus",
               "resume_summary", "personal_experience", "award_experience", "paper",
               "tech_achievement", "professional_title", "research_field", "police_no"],
    "企业工商": ["uscc_code", "reg_no", "reg_authority", "company_type", "est_date",
              "reg_capital", "reg_capital_currency", "paid_in_capital", "biz_status", "biz_model",
              "business_scope", "business_term", "business_start", "business_end", "staff_count",
              "legal_representative", "main_products", "company_intro", "org_name", "unit_type",
              "shareholder", "raw_tag", "industry_code", "parent_company", "approval_date"],
    "金融与银行卡": ["bank_card", "bank_card_type", "bank_card_location", "bank_name", "bank_account",
                "bank_card_repay", "bank_name_repay", "loan_time", "loan_amount", "loan_product",
                "principal", "interest", "balance", "recharge", "pension_balance",
                "amount_other", "pay_password", "password", "salt"],
    "司法与执行": ["court", "case_no", "doc_no", "case_time", "record_type", "final_date",
               "unpaid_amount", "exec_target", "publish_time"],
    "车辆与出行": ["plate_no", "vin", "engine_no", "vehicle_type", "vehicle_color", "use_nature",
               "reg_date", "vehicle_status", "vehicle_brand", "vehicle_series", "vehicle_model",
               "vehicle_config", "vehicle_code", "first_reg_date", "mortagage_state",
               "homebred_or_import", "manufacturer_model", "cp"],
    "酒店与消费": ["first_hotel_name", "first_visit_date", "last_hotel_name", "last_visit_date",
               "times_in", "total_cost", "order_no", "order_time", "order_amount", "order_state",
               "order_date", "pay_time", "ship_time", "tracking_no", "goods", "product_name",
               "product_price", "spec", "quantity", "shop_name", "store_name", "refund_status"],
    "医疗与健康": ["medical_insurance_type", "hospital_1", "hospital_2", "hospital_3", "hospital_4",
               "hospital_5", "health_status", "smoking_status", "test_result", "insured_person_type",
               "insurance_type", "insurance_status", "policy_no", "policy_type", "premium",
               "insured_amount", "benefit_status"],
    "设备与网络": ["imei", "domain", "owner_id", "source_site", "source_channel", "src_id",
               "record_time", "createtime", "created_at", "updated_at", "last_login_time"],
    "时间与溯源": ["unique_id", "user_id", "src_id", "source_site", "record_time", "created_at"],
}

DOMAIN_INDEX: dict[str, str] = {}
for _dom, _keys in FIELD_DOMAINS.items():
    for _k in _keys:
        DOMAIN_INDEX.setdefault(_k, _dom)

# 未归类字段（含 x_ 直通列）过多，按顺序切成 8 组，避免单页表格过长
_UNC_GROUPS = 8
_DOM_OF: dict[str, str] = {}


def build_domain_map(fields: list[dict]) -> dict[str, str]:
    unc = sorted(f["field_id"] for f in fields if f["field_id"] not in DOMAIN_INDEX)
    merged = {f["field_id"]: DOMAIN_INDEX[f["field_id"]]
              for f in fields if f["field_id"] in DOMAIN_INDEX}
    for i, fid in enumerate(unc):
        merged[fid] = f"未归类 / 来源列直通·第 {i % _UNC_GROUPS + 1} 组"
    _DOM_OF.update(merged)
    return merged


def domain_of(fid: str) -> str:
    return _DOM_OF.get(fid, "未归类 / 来源列直通·第 1 组")


def dom_slug(dom: str) -> str:
    return re.sub(r"[^\w\u4e00-\u9fa5]+", "-", dom).strip("-")


# ---------------------------------------------------------------- 标题与术语
TOKEN_MAP = {
    "占位符": "通配符", "地区": "归属地", "生日": "出生日期", "生日范围": "出生日期区间",
    "出生年份": "出生年份", "出生年份+月份": "出生年月", "出生年份+月份+天数": "精确生日",
    "前3位": "前三位", "前3": "前三位", "后2位": "后两位", "后2": "后两位",
    "后4位": "后四位", "后4": "后四位", "开头": "前缀", "结尾": "后缀",
    "前后": "两端", "首尾": "两端", "中间": "包含", "自由": "任意位置",
    "双占位符": "双通配符", "身份证号": "身份证号", "身份证占位符": "证号通配符",
    "手机号占位符": "号码通配符", "身份证地区": "证号归属地",
}

COMBINED_HEAD_RE = re.compile(r"^(精确|模糊)姓名\+(精确|模糊)(手机号|身份证)$")

COMBINED_TAIL_MAP = {
    "占位符": "通配符", "双占位符": "双通配符",
    "模糊自由": "任意位置", "模糊开头": "前缀", "模糊结尾": "后缀",
    "模糊首尾": "两端", "模糊中间": "包含",
    "精确前3": "精确前三位", "精确后2": "精确后两位", "精确后4": "精确后四位",
    "精确地区": "精确归属地", "模糊地区": "模糊归属地", "地区": "归属地",
    "生日": "出生日期", "生日范围": "出生日期区间",
}


def combined_parts(label: str) -> tuple[str, list[str]] | None:
    """'精确姓名+模糊手机号 (占位符-模糊开头)' -> ('精确姓名 + 模糊手机号', ['通配符', '前缀'])。"""
    m = re.match(r"^\s*([^()（）]+?)\s*[（(]\s*([^()（）]+?)\s*[）)]\s*$", label or "")
    if m:
        head, tail = m.group(1).strip(), m.group(2).strip()
    else:
        head, tail = (label or "").strip(), ""
    hm = COMBINED_HEAD_RE.match(head)
    if not hm:
        return None
    cond: list[str] = []
    for t in (x.strip() for x in tail.split("-")):
        if not t:
            continue
        mapped = COMBINED_TAIL_MAP.get(t, t)
        if mapped not in cond:
            cond.append(mapped)
    return f"{hm.group(1)}姓名 + {hm.group(2)}{hm.group(3)}", cond


def _map_tok(t: str) -> str:
    if "+" in t:
        return "+".join(TOKEN_MAP.get(x, x) for x in t.split("+"))
    return TOKEN_MAP.get(t, t)


def split_label(label: str) -> tuple[str, list[str]]:
    """'精确搜索-前3位-后2位' 或 '中文-精确搜索' -> ('精确', ['前三位','后两位'])。"""
    parts = combined_parts(label)
    if parts is not None:
        return "", parts[1]
    toks = [t.strip() for t in (label or "").split("-") if t.strip()]
    stype = ""
    cleaned = []
    for t in toks:
        if t in ("精确搜索", "模糊搜索"):
            stype = "精确" if t == "精确搜索" else "模糊"
        elif t in ("GET", "POST"):
            continue
        elif "搜索" in t:
            continue
        else:
            cleaned.append(t)
    cond = []
    for t in cleaned:
        m = _map_tok(t)
        if m and m not in cond:
            cond.append(m)
    return stype, cond


def _dedupe(cond: list[str], fam: str) -> list[str]:
    prefix = FAMILIES[fam]["prefix"]
    words = set(w for w in re.split(r"[+＋·与/\s-]+", prefix) if w)
    out = []
    for c in cond:
        base = re.sub(r"(号码|号)$", "", c)
        if c in words or base in words or base == prefix:
            continue
        out.append(c)
    return out


def cn_title(label: str, fam: str) -> str:
    """链接与列表里的短标题。"""
    parts = combined_parts(label)
    if parts is not None:
        head, tail = parts
        short = head.replace(" + ", "+")
        return f"{short}（{'+'.join(tail)}）" if tail else short
    stype, cond = split_label(label)
    cond = _dedupe(cond, fam)
    core = "+".join(cond) if cond else "完整值"
    base = f"{core}（{stype}）" if stype else core
    meth = (label or "").rsplit("-", 1)[-1]
    return f"{base}（{meth}）" if meth in ("GET", "POST") else base


def h1_title(label: str, fam: str) -> str:
    """H1：族词 + 条件短语，自然、不含堆砌。"""
    parts = combined_parts(label)
    if parts is not None:
        head, tail = parts
        return f"{head} · {' + '.join(tail)}检索" if tail else f"{head}组合检索"
    stype, cond = split_label(label)
    cond = _dedupe(cond, fam)
    prefix = FAMILIES[fam]["prefix"]
    if prefix in ("多要素核验", "通用查询", "账户管理"):
        return f"{prefix}：{' + '.join(cond)}" if cond else prefix
    sep = " · " if cond else ""
    core = " + ".join(cond)
    return f"{prefix}{sep}{core}{stype}检索"


# ---------------------------------------------------------------- 工具函数
def slugify(url: str) -> str:
    s = url.split("?")[0]
    s = s.replace("{{API_URL}}/api/v1/query/", "").replace("{{API_URL}}/api/v1/", "")
    if s.startswith("{{API_URL}}/"):
        s = s[len("{{API_URL}}/"):]
    s = s.replace("/", "-").replace("_", "-").replace(".", "-")
    s = re.sub(r"[^a-zA-Z0-9\-]", "", s)
    return s.strip("-").lower()


def family_of(url: str) -> str:
    s = url.split("?")[0].replace("{{API_URL}}", "")
    if s.startswith("/api/v1/ping") or s.startswith("/api/v1/query/manage/"):
        return "manage"
    if not s.startswith("/api/v1/query/"):
        return "manage"
    p = s.replace("/api/v1/query/", "").strip("/").split("/")
    return p[0] if p[0] in FAMILIES else "normal"


def slug_of(r: dict) -> str:
    return r.get("slug") or slugify(r["url"])


def parse_body(body: str | None) -> list[dict]:
    if not body:
        return []
    rows = []
    for line in body.splitlines():
        line = line.strip().rstrip(",")
        if not line.startswith('"'):
            continue
        note = ""
        if "//" in line:
            left, note = line.split("//", 1)
            note = note.strip()
        else:
            left = line
        m = re.match(r'"(\w+)"\s*:\s*(.+)$', left.strip().rstrip(","))
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        rows.append({"key": key, "sample": val, "note": note, **_dtype(val, note)})
    return rows


def _dtype(val: str, note: str) -> dict:
    dtype, required, default = "string", "否", "—"
    if val.startswith("["):
        dtype = "array"
    elif re.match(r"^-?\d+(\.\d+)?$", val):
        dtype = "integer"
    elif val in ("true", "false"):
        dtype = "boolean"
    if "必填" in note:
        required = "是"
    m = re.search(r"默认\s*=\s*([^,，\s]+)", note)
    if m:
        default = m.group(1)
    elif "可选" in note:
        default = "见说明"
    return {"dtype": dtype, "required": required, "default": default}


def parse_params(raw) -> list[dict]:
    rows = []
    for p in raw or []:
        key = p.get("name")
        if not key:
            continue
        val = str(p.get("value") if p.get("value") is not None else "")
        desc = str(p.get("description") or "")
        if key == "t" and val == "{{$timestamp}}":
            val = SAMPLE_TIMESTAMP
            desc = desc or "时间戳，由客户端在每次请求时生成"
        note = re.sub(r"[，,]?\s*(必填|可选)", "", desc).strip(" ,，:：")
        note = re.sub(r"[（(]\s*[)）]", "", note).strip() or "—"
        dm = re.search(r"默认\s*[=:：]\s*([^,，\s]+)", desc)
        rows.append({
            "key": key,
            "sample": val,
            "note": note,
            "dtype": _dtype(val, desc)["dtype"],
            "required": "是" if "必填" in desc else "否",
            "default": dm.group(1) if dm else "—",
        })
    return rows


def clean_note(note: str) -> str:
    n = re.sub(r"(必填|可选)", "", note)
    n = re.sub(r"[，,]?\s*默认\s*=\s*\S+", "", n)
    n = re.sub(r"[:：]\s*[,，、;；\s]*", "：", n)
    n = n.replace("：：", "：").replace(";", "；").replace(",", "，")
    n = re.sub(r"[：]\s*$", "", n)
    return n.strip(" ，、；:：") or "—"


def _public_url(full: str) -> str:
    u = full.replace("{{$timestamp}}", SAMPLE_TIMESTAMP)
    return quote(u, safe="/:?&=#%+,;@!$'()*[]~-._")


def _rel_url(r: dict) -> str:
    full = r["url"].replace("{{API_URL}}", "")
    return full[len("/api/v1/query/"):] if full.startswith("/api/v1/query/") else full.lstrip("/")


# ---------------------------------------------------------------- 读取源数据
PLACEHOLDER_LABELS = {"等待提交中", "引擎设计中"}


def load_collection() -> list[dict]:
    import yaml

    data = yaml.safe_load((SRC / "collection.yaml").read_text(encoding="utf-8"))
    reqs: list[dict] = []

    def walk(node, path=()):
        for it in node.get("items", []) or []:
            info = it.get("info", {}) or {}
            name, typ = info.get("name"), info.get("type")
            p = path + (name,) if name else path
            if "http" in it or typ == "http":
                if name not in PLACEHOLDER_LABELS:
                    h = it.get("http", {}) or {}
                    reqs.append({
                        "label": name,
                        "path": list(p),
                        "method": h.get("method", "POST"),
                        "url": h.get("url", ""),
                        "body": (h.get("body") or {}).get("data"),
                        "params": h.get("params") or [],
                    })
            walk(it, p)

    walk(data)
    # 导出文件会把同一个端点在多个文件夹里重复登记，保留路径最深的一份
    dedup: dict[tuple[str, str], dict] = {}
    for r in reqs:
        k = (r["method"], r["url"])
        cur = dedup.get(k)
        if cur is None or len(r["path"]) >= len(cur["path"]):
            dedup[k] = r
    reqs = list(dedup.values())
    counts: dict[str, int] = {}
    for r in reqs:
        b = slugify(r["url"])
        counts[b] = counts.get(b, 0) + 1
    for r in reqs:
        b = slugify(r["url"])
        r["slug"] = f"{b}-{r['method'].lower()}" if counts[b] > 1 else b
    order = {k: i for i, k in enumerate(FAMILIES)}
    reqs.sort(key=lambda r: order.get(family_of(r["url"]), len(order)))
    return reqs


def load_fields() -> list[dict]:
    raw = json.loads((SRC / "field.json").read_text(encoding="utf-8"))["data"]
    seen, out = set(), []
    for f in raw:
        if f["field_id"] in seen:
            continue
        seen.add(f["field_id"])
        out.append(f)
    return out


# ---------------------------------------------------------------- 响应示例
SAMPLE_ITEMS = {
    "mobile": {"mobile": "138****0000", "name": "张*", "sex": "男", "age": "34",
               "phone_attribution": "广东深圳", "carrier": "移动", "source_site": "batch_20240311"},
    "name": {"name": "李*华", "sex": "女", "birth_date": "1990-**-**",
             "province": "江苏", "city": "南京", "id_card_masked": "3201******1234",
             "source_site": "batch_20240102"},
    "id_card": {"id_card_masked": "3201******1234", "name": "王*", "sex": "男",
                "birth_date": "1988-**-**", "province": "江苏", "city": "苏州",
                "school": "**大学", "source_site": "batch_20240220"},
    "name_id_card": {"name": "赵*", "id_card_masked": "5101******5678", "sex": "女",
                     "mobile": "159****2233", "province": "四川", "city": "成都"},
    "name_mobile": {"name": "陈*", "mobile": "186****7788", "phone_attribution": "浙江杭州",
                    "province": "浙江", "city": "杭州"},
    "other": {"qq_id": "100****01", "wechat_id": "wxid_****", "username": "user****",
              "nickname": "小*", "source_site": "batch_20231205"},
    "license_plate": {"plate_no": "沪F****2", "vehicle_type": "小型轿车", "vehicle_color": "白",
                      "vehicle_brand": "大*", "vehicle_status": "正常", "reg_date": "2018-**-**",
                      "source_site": "batch_20240516"},
    "verify": {"matched": True, "name": "刘*", "id_card_masked": "4401******9012",
               "mobile": "135****4455", "confidence": 1.0},
    "normal": {"name": "孙*", "mobile": "137****6677", "province": "山东", "city": "青岛",
               "source_site": "batch_20240418"},
}

RESP_TPL = """\
{{
  "code": 200,
  "msg": "success",
  "data": {{
    "page": 1,
    "size": 10,
    "total": {{ "value": 1287, "exact": true }},
    "took_ms": 86,
    "token_estimate": 2400,
    "token_amount": 1,
    "magnification": 1.0,
    "items": [
      {{
{items}
      }}
    ],
    "pagination": {{
      "current_page": 1,
      "page_size": 10,
      "has_prev": false,
      "has_next": true
    }}
  }}
}}"""


def sample_item(fam: str, url: str = "") -> str:
    obj = SAMPLE_ITEMS["license_plate"] if "license_plate" in url else SAMPLE_ITEMS.get(fam, SAMPLE_ITEMS["normal"])
    lines = []
    for k, v in obj.items():
        val = "true" if v is True else "false" if v is False else (
            f'"{v}"' if isinstance(v, str) else str(v))
        lines.append(f'        "{k}": {val}')
    return ",\n".join(lines)


# ---------------------------------------------------------------- 端点页
def render_endpoint(r: dict, fields: list[dict], siblings: list[dict]) -> tuple[str, str]:
    fam = family_of(r["url"])
    fam_cfg = FAMILIES[fam]
    slug = slug_of(r)
    full = r["url"].replace("{{API_URL}}", "")
    doc_full = _public_url(full)
    url_path = _rel_url(r)
    params = parse_body(r["body"]) or parse_params(r.get("params"))
    label = r["label"] or url_path
    h1 = h1_title(label, fam)
    if fam == "manage" and "Ping" in label:
        h1 = f"{fam_cfg['prefix']}：服务检测（{r['method']}）"
    elif "GET" in label or "POST" in label:
        h1 = f"{h1}（{r['method']}）"

    keys = "、".join(p["key"] for p in params if p["key"] not in ("page", "size", "index")) or "参数"
    stype, cond = split_label(r["label"] or url_path)
    cond = _dedupe(cond, fam)
    target = " + ".join(cond) if cond else "完整条件"

    if fam == "manage":
        if "Ping" in label:
            definition = "本端点用于检测接口连通性，携带 Token 时同时校验鉴权状态。"
        elif "字段映射" in label:
            definition = "本端点返回字段映射表，请求需携带 Token。"
        elif "地区映射" in label:
            definition = "本端点返回地区映射表，请求需携带 Token。"
        else:
            definition = "本端点返回账户相关信息，请求需携带 Token。"
    else:
        definition = (
            f"本端点属于社工库 API 的{fam_cfg['title']}能力，接收 {keys}，按{target}匹配记录，"
            f"返回命中的分页结果。"
        )

    scenes = _scenes(fam, params, url_path)

    rows = ["| 参数 | 类型 | 必填 | 默认 | 说明 |", "| --- | --- | --- | --- | --- |"]
    for p in params:
        rows.append(f"| `{p['key']}` | {p['dtype']} | {p['required']} | {p['default']} | {clean_note(p['note'])} |")

    curl_body = _clean_json(r["body"])
    if r["method"] == "GET":
        curl = (
            f"curl -X GET '{BASE_HOST}{doc_full}' \\\n"
            f"  -H 'Authorization: Bearer $TOKEN'"
        )
        py_req = (
            f'resp = requests.get(\n    "{BASE_HOST}{doc_full}",\n'
            f'    headers={{"Authorization": "Bearer $TOKEN"}},\n    timeout=15,\n)'
        )
    else:
        curl = (
            f"curl -X {r['method']} '{BASE_HOST}{doc_full}' \\\n"
            f"  -H 'Content-Type: application/json' \\\n"
            f"  -H 'Authorization: Bearer $TOKEN' \\\n"
            f"  -d '{curl_body}'"
        )
        python_body = _clean_json(r["body"]).replace("true", "True").replace("false", "False").replace("null", "None")
        py_req = (
            f'resp = requests.post(\n    "{BASE_HOST}{doc_full}",\n'
            f'    headers={{"Authorization": "Bearer $TOKEN"}},\n'
            f'    json={python_body},\n    timeout=15,\n)'
        )
    if fam == "manage":
        py_tail = "print(resp.json())"
    elif "license_plate" in r["url"]:
        py_tail = 'data = resp.json()["data"]\nfor item in data["items"]:\n    print(item.get("plate_no"), item.get("vehicle_type"))'
    elif fam == "other":
        py_tail = 'data = resp.json()["data"]\nfor item in data["items"]:\n    print(item)'
    else:
        py_tail = 'data = resp.json()["data"]\nfor item in data["items"]:\n    print(item["name"], item.get("mobile"))'

    resp = RESP_TPL.format(items=sample_item(fam, r["url"]))

    faq = _faq(fam, h1, params, url_path)

    rel = [s for s in siblings if s["url"] != r["url"]][:5]
    rel_md = "\n".join(
        f"- [{FAMILIES[family_of(s['url'])]['prefix']} · {cn_title(s['label'] or '', family_of(s['url']))}]"
        f"({slug_of(s)}.md)" for s in rel
    )

    param_keys = {p["key"] for p in params}
    if not params:
        params_md = "本端点不需要请求参数。"
    else:
        params_md = chr(10).join(rows)
        if param_keys & {"index", "page", "size"}:
            params_md += (
                "\n\n其中 `index` 用于把检索限定在指定库列表，空数组表示全部库；"
                "`page` 与 `size` 分别控制页码与每页条数，二者相互独立。"
            )
    if fam == "manage":
        ret_md = "| 返回 | JSON |"
        if "字段映射表" in label:
            resp_md = "## 响应\n\n返回 JSON 格式的字段映射表，字段含义见[字段字典](../fields/index.md)。"
        elif "地区映射表" in label:
            resp_md = "## 响应\n\n返回 JSON 格式的地区映射表。"
        else:
            resp_md = "## 响应\n\n返回 JSON，`code` 为状态码，`msg` 为提示信息，`data` 为返回内容。"
    else:
        ret_md = "| 返回 | JSON，`data.items` 记录数组 + `data.pagination` 分页信息 |"
        resp_md = f"""## 响应示例

```json
{resp}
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
| `data.pagination.has_next` | 是否还有下一页 |"""

    body = f"""# {h1}

{definition}

## 接口定义

| 项 | 值 |
| --- | --- |
| 方法 | `{r['method']}` |
| 路径 | `{full.split('?')[0]}` |
| 鉴权 | `Authorization: Bearer $TOKEN` |
{ret_md}

## 适用场景

{scenes}

## 请求示例

```bash
{curl}
```

```python
import requests

{py_req}
{py_tail}
```

## 请求参数

{params_md}

{resp_md}

## 常见问题

{faq}

## 相关端点

{rel_md}
"""
    return slug, body


def _scenes(fam: str, params: list[dict], url_path: str = "") -> str:
    base = {
        "mobile": "手机号既可按键完整号码定位，也可在仅掌握部分号码时组合收窄：给出前三位与尾号，或给出归属地，均可将结果控制在可翻页的范围。",
        "name": "中文姓名存在同音与多写法的问题。本族端点支持中文、拼音、中英混合三种写法，避免因写法不一致而遗漏记录。",
        "id_card": "身份证号前六位为行政区划、中间八位为出生日期，本身即结构化线索。在仅掌握地区与出生信息、无法提供完整证号时，可按这些条件筛选。",
        "name_id_card": "姓名与证号单独使用时，前者命中过多、后者范围过窄。两者组合可收窄候选记录。",
        "name_mobile": "姓名与手机号常成对出现，使用者常只掌握其一。本族端点支持从任一侧出发，用另一侧的片段交叉匹配。",
        "other": "其他查询覆盖平台账号（QQ、微信 ID、用户名、邮箱、护照、银行卡号）与车牌号等标识，适用于以单一标识反查关联记录。",
        "verify": "核验不返回完整记录，只回答多个要素是否指向同一条记录，适用于已掌握多个要素时的确认。",
        "normal": "在字段归属不确定时，通用查询可用单参数跨库匹配。",
        "manage": "账户管理用于查询账户信息、余额与 API 配额，也用于获取字段映射表与地区映射表。服务检测用于确认接口连通性与 Token 状态。",
    }
    extra = []
    keys = {p["key"] for p in params}
    if any("占位符" in (p["note"] or "") for p in params):
        if url_path.rstrip("/").endswith("/custom"):
            extra.append("通配符 `*` 的位置与分段由字段值直接给出，可出现在任意位置并连续出现，不需要 `number_of_placeholders` 计数参数。")
        elif any(k.startswith("name_number_of_placeholders") for k in keys):
            side = "手机号" if fam == "name_mobile" else "身份证号"
            extra.append(
                "通配符的位置由端点路径决定：`prefix`、`suffix`、`center`、`before_and_after` 分别对应前缀、后缀、中间与两端。"
                f"姓名侧的个数由 `name_number_of_placeholders` 指定，{side}侧的个数由 `number_of_placeholders` 指定；"
                "首尾两端改用 `name_number_of_placeholders_prefix`、`name_number_of_placeholders_suffix` 与 "
                "`number_of_placeholders_prefix`、`number_of_placeholders_suffix` 分别计数。"
            )
        else:
            extra.append("通配符的位置由所调用的端点决定：`/placeholder/prefix`、`/placeholder/suffix`、`/placeholder/center`、`/placeholder/before_and_after` 分别对应前缀、后缀、中间与两端；请求体中的 `number_of_placeholders` 只指定占位符的个数。")
    if "index" in keys:
        extra.append("通过 `index` 指定库列表，可将检索限定在指定数据集，减少无效扫描。")
    body = base[fam]
    if extra:
        body += "\n\n" + "\n\n".join(extra)
    return body


def _faq(fam: str, h1: str, params: list[dict], url_path: str) -> str:
    if fam == "manage":
        resp_ans = "返回 JSON，`code` 为状态码，`msg` 为提示信息，`data` 为返回内容。"
        if "字段映射表" in h1:
            resp_ans = "返回 JSON 格式的字段映射表。"
        elif "地区映射表" in h1:
            resp_ans = "返回 JSON 格式的地区映射表。"
        qs = [
            ("这个端点需要什么鉴权？",
             "请求头携带 `Authorization: Bearer $TOKEN`，使用与查询端点相同的 Token。"),
            ("响应是什么结构？",
             resp_ans),
        ]
        return "\n".join(f"### {q}\n\n{a}\n" for q, a in qs)
    required = "、".join(f"`{p['key']}`" for p in params if p["required"] == "是") or "无"
    keys = {p["key"] for p in params}
    qs = [
        ("这个端点需要哪些参数？",
         f"必需参数为 {required}；分页参数 `page`、`size` 与库过滤 `index` 均可选，不传时走默认值。"),
        ("为什么返回条数和 `total` 对不上？",
         "`size` 只控制单页条数，`total.value` 才是全局命中数。当 `total.exact` 为 `false` 时，总数是索引估算出来的，翻页应以 `pagination.has_next` 为准。"),
        ("调用有频率或结果量的限制吗？",
         "单次请求受 `size` 上限约束，返回体量直接决定 `token_amount` 计费。大批量场景建议拆分条件、降低 `size` 后合并，比一味调大单页更稳。"),
    ]
    if fam == "verify":
        qs.append(("核验端点和查询端点有什么区别？",
                   "核验只回答「是否一致」，返回布尔结论与置信信息；查询返回完整记录列表，二者用途不同。"))
    if url_path.rstrip("/").endswith("/custom"):
        qs.append(("通配符的位置与个数分别由什么决定？",
                   "位置与分段由字段值中的 `*` 直接指定，`*` 可以出现在任意位置并连续出现，不需要 `number_of_placeholders`。`*` 覆盖的位数越多，命中范围越宽，耗时与计费随之上升。"))
    elif "placeholder" in url_path and any(k.startswith("name_number_of_placeholders") for k in keys):
        side = "手机号" if fam == "name_mobile" else "身份证号"
        qs.append(("姓名与号码两侧的通配符个数分别由什么决定？",
                   f"位置由端点路径决定：`/placeholder/any/prefix`、`/suffix`、`/center`、`/before_and_after` 分别对应前缀、后缀、中间与两端。姓名侧个数由 `name_number_of_placeholders` 指定，{side}侧个数由 `number_of_placeholders` 指定；首尾两端改用 `name_number_of_placeholders_prefix`、`name_number_of_placeholders_suffix` 与 `number_of_placeholders_prefix`、`number_of_placeholders_suffix` 分别计数。通配符越多，命中范围越宽，耗时与计费随之上升。"))
    elif "placeholder" in url_path:
        qs.append(("通配符的位置与个数分别由什么决定？",
                   "位置由端点路径决定：`/placeholder/prefix`、`/suffix`、`/center`、`/before_and_after` 分别对应前缀、后缀、中间与两端。个数由请求体 `number_of_placeholders` 指定，例如 `3` 表示开头三位为通配符。占位符越多，命中范围越宽，耗时与计费随之上升。"))
    out = []
    for q, a in qs:
        out.append(f"### {q}\n\n{a}\n")
    return "\n".join(out)


def _clean_json(body: str | None) -> str:
    if not body:
        return "{}"
    out = []
    for line in body.splitlines():
        if "//" in line:
            line = line.split("//", 1)[0].rstrip()
        out.append(line)
    txt = "\n".join(out)
    txt = re.sub(r",(\s*[}\]])", r"\1", txt)
    try:
        return json.dumps(json.loads(txt), ensure_ascii=False)
    except Exception:
        return re.sub(r"\s+", " ", txt).strip()


# ---------------------------------------------------------------- 字段字典
def render_field_pages(fields: list[dict]) -> dict[str, str]:
    pages: dict[str, str] = {}
    grouped: dict[str, list[dict]] = {d: [] for d in FIELD_DOMAINS}
    for dom in {domain_of(f["field_id"]) for f in fields if f["field_id"] not in DOMAIN_INDEX}:
        grouped[dom] = []
    for f in fields:
        grouped.setdefault(domain_of(f["field_id"]), []).append(f)

    for dom, items in grouped.items():
        if not items:
            continue
        fname = dom_slug(dom)
        rows = ["| 字段名 | 中文含义 | 说明 |", "| --- | --- | --- |"]
        for f in items:
            desc = (f["description"] or "").replace("|", "\\|")
            rows.append(f"| `{f['field_id']}` | {f['field_name']} | {desc} |")
        pages[fname] = f"""# {dom}字段字典（{len(items)} 个字段）

本页列出接口返回中属于「{dom}」的 {len(items)} 个字段，并列给出字段名（`field_id`）、中文含义与取值说明，便于结果映射、建表与二次开发时对照。

## 字段表

{chr(10).join(rows)}

## 使用方式

- 建表时以 `field_id` 作为列名，可以避开中文列名带来的编码与迁移问题。
- 标有 `DEPRECATED` 的字段只存在于历史索引中，新接入请改用其替代字段。
- `x_` 前缀字段是来源表列名散列后得到的直通字段，语义见「说明」列。

相关页面：[字段字典索引](index.md) · [接口总览](../api-index.md)
"""
    return pages


# ---------------------------------------------------------------- 索引页
def render_index(reqs: list[dict], fields: list[dict]) -> str:
    rows = ["| 族 | 端点数 | 用途 | 入口 |", "| --- | --- | --- | --- |"]
    for fam, cfg in FAMILIES.items():
        subs = [r for r in reqs if family_of(r["url"]) == fam]
        if not subs:
            continue
        rows.append(f"| {cfg['prefix']} | {len(subs)} | {cfg['use']} | [查看](api/{slug_of(subs[0])}.md) |")

    dom_count: dict[str, int] = {}
    for f in fields:
        d = domain_of(f["field_id"])
        dom_count[d] = dom_count.get(d, 0) + 1
    frows = ["| 域 | 字段数 | 入口 |", "| --- | --- | --- |"]
    for dom, n in sorted(dom_count.items(), key=lambda x: -x[1]):
        frows.append(f"| {dom} | {n} | [字段表](fields/{dom_slug(dom)}.md) |")

    return f"""# 文档导航

这里是社工库聚合API 的文档总入口。可查询字段覆盖身份与证件、联系方式、地域与地址、工作与履历、企业工商、司法执行、车辆与出行、酒店与消费、金融与银行卡、教育与学籍、医疗与健康，共 {len(fields)} 个字段、{len(reqs)} 个端点。各端点的条件组合方式见[接口总览](api-index.md)，返回字段含义见[字段字典](fields/index.md)。

{contact_block()}

## 接口族

{chr(10).join(rows)}

## 字段字典

{chr(10).join(frows)}

## 建议的阅读顺序

1. [快速开始](quickstart.md)：拿到 Token、发出第一个请求
2. [接口总览](api-index.md)：全部端点的一览表
3. [更新记录](changelog.md)：最近一次同步新增的端点、性能优化与费率调整
4. [响应结构](response.md)：`code / data / items / pagination` 与错误码
5. [字段字典](fields/index.md)：{len(fields)} 个字段按域索引
6. [常见问题](faq.md)：分页、计费、通配符、报错
7. [安全与隐私](security.md)：社工库是什么、如何避免被社工
"""


def render_api_index(reqs: list[dict]) -> str:
    rows = ["| 端点 | 方法 | 路径 | 说明 |", "| --- | --- | --- | --- |"]
    for r in reqs:
        fam = family_of(r["url"])
        up = r["url"].replace("{{API_URL}}", "").split("?")[0]
        link = "查看" if fam == "manage" else f"{FAMILIES[fam]['prefix']}检索"
        rows.append(f"| {cn_title(r['label'] or '', fam)} | `{r['method']}` | `{up}` | [{link}](api/{slug_of(r)}.md) |")
    fams = [f for f in FAMILIES if any(family_of(r["url"]) == f for r in reqs)]
    return f"""# 接口总览（{len(reqs)} 个端点）

全部 {len(reqs)} 个端点按 `{' / '.join(fams)}` {len(fams)} 个族组织。查询端点使用 `POST /api/v1/query/**`，通用查询与账户管理另有 GET 形式，响应为 JSON 结构。

{chr(10).join(rows)}
"""


# ---------------------------------------------------------------- 静态页
def render_static_pages(reqs: list[dict], fields: list[dict]) -> dict[str, str]:
    n_fields = len(fields)
    n_endpoints = len(reqs)
    return {
        "quickstart.md": f"""# 快速开始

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
curl -X POST "$API_URL/api/v1/query/mobile/term" \\
  -H 'Content-Type: application/json' \\
  -H "Authorization: Bearer $TOKEN" \\
  -d '{{"mobile":"13800000000","page":1,"size":10,"index":[]}}'
```

响应结构如下：

```json
{{
  "code": 200,
  "msg": "success",
  "data": {{
    "page": 1,
    "size": 10,
    "total": {{ "value": 3, "exact": true }},
    "items": [{{ "name": "张*", "mobile": "138****0000" }}],
    "pagination": {{ "current_page": 1, "has_next": false }}
  }}
}}
```

## 4. 三个通用参数

| 参数 | 作用 |
| --- | --- |
| `page` / `size` | 页码与每页条数，默认 1 / 100 |
| `index` | 限定库列表，`[]` 表示全部 |
| `number_of_placeholders` | 固定位置的通配符端点的通配符 `*` 个数，位置由端点路径决定；自由组合端点（`/placeholder/custom`）不需要此参数，`*` 直接写在字段值中 |

下一步：[接口总览](api-index.md) · [字段字典](fields/index.md)
""",
        "response.md": """# 响应结构

所有端点返回同一层外壳 `{{code, msg, data}}`。`data` 里再分三块：`items` 记录数组、`pagination` 分页信息，以及几个与计费、耗时相关的元数据。

## 外壳字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | int | 200 成功；非 200 见错误码 |
| `msg` | string | 状态描述 |
| `data` | object | 业务数据 |

## `data` 字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `page` / `size` | int | 当前页与页大小 |
| `total.value` | int | 命中总数 |
| `total.exact` | bool | 总数是否精确（模糊检索可能为估算） |
| `took_ms` | int | 检索耗时 |
| `token_estimate` | int | 结果令牌预估 |
| `token_amount` | int | 实际计费令牌 |
| `magnification` | number | 计费倍率 |
| `items` | array | 记录数组 |
| `pagination` | object | `current_page / page_size / prev_page / next_page / has_prev / has_next` |

## 分页约定

- `size` 的上限由服务端配置，超出会被截断。
- 判断是否继续翻页，看 `pagination.has_next`，不要用 `total` 去推。模糊检索下 `exact` 可能为 `false`，用它算页数会错。

## 错误码

| code | 含义 | 处理 |
| --- | --- | --- |
| 401 | 凭证缺失或失效 | 检查 `Authorization` |
| 403 | 无权限 / 额度耗尽 | 核对套餐与余额 |
| 422 | 参数校验失败 | 对照端点参数表 |
| 429 | 触发限速 | 退避重试 |
| 500 | 服务端异常 | 重试并记录请求体 |
""",
        "faq.md": """# 常见问题

## API 需要申请吗？

不需要。通过 Telegram 机器人 [@duolabot (https://t.me/duolabot?start=1)](https://t.me/duolabot?start=1) 绑定白名单后即可使用，无审批流程，无排队。

## 如何计费？

当前以公益方式提供，每个账户默认附带 **1000 美元**额度，按实际用量扣减。

## 额度用尽后如何处理？

由客服追加，单次 **10 万美元**，追加后继续免费使用。

## 仅掌握手机号前三位与后四位时可以查询吗？

可以。使用「前三位 + 后四位」端点，传入 `mobile_header` 与 `suffix`，并可叠加 `province`、`city` 收窄范围。

## 仅掌握姓名与大致出生年份时如何查询？

使用「姓名与身份证」族中按出生年份的端点，路径形如 `/api/v1/query/name_id_card/fuzzy/year...`。姓名支持中文、拼音、中英混合三种写法。

## 通配符的位置与个数怎么控制？

位置由所调用端点决定：路径中的 `/placeholder/prefix`、`/suffix`、`/center`、`/before_and_after` 分别对应前缀、后缀、中间与两端。个数由请求体 `number_of_placeholders` 指定，例如 `3` 表示开头三位为通配符。`/placeholder/custom` 与 `/placeholder/any/custom` 不使用计数参数，`*` 直接写在字段值中，位置与分段由写法决定。

## `total` 与实际可翻页数不一致时如何处理？

`total.exact=false` 时总数为索引估算值，翻页以 `pagination.has_next` 为准。

## 核验端点返回什么？

`/api/v1/query/verify/*` 只回答多要素是否指向同一条记录，返回命中结论，不返回完整记录列表。

## `index` 参数的作用是什么？

把检索限定在指定库列表，减少跨库扫描。

## 字段名里的 `x_` 前缀是什么？

来源表列名散列后得到的直通字段，语义写在字段字典的「说明」列。建表时保留原字段名，重命名会断开溯源。

## 单次请求最多返回多少条记录？

由 `size` 控制，并有服务端上限。记录量较大时，建议按条件拆分请求后合并结果，不使用过大的 `size`。

## 结果里的 `source_site` 是什么？

记录来源文件的标识，用于把记录回溯到原始批次。

## 支持哪些编程语言？

任何能够发送 HTTP 请求的语言均可。各端点页提供 cURL 与 Python 示例。
""",
        "glossary.md": f"""# 术语表

本文档中五个核心概念各只有一个标准叫法，正文与标题统一使用。

| 标准叫法 | 同义（不用于标题） | 定义 |
| --- | --- | --- |
| 端点 | 接口、API 地址、接口路径 | 一个 API 路径，多数为 `POST /api/v1/query/**`，对应一次检索动作 |
| 字段字典 | 字段说明、字段表、数据字典 | `field_id` 到中文含义的对照表，共 {n_fields} 个字段 |
| 库 | 数据集、索引、index、数据源 | `index` 参数可指定的检索范围，空数组表示全部 |
| 通配符 | 模糊符、占位符、星号 | 检索值中的 `*`；固定位置端点由路径决定位置、由 `number_of_placeholders` 指定个数，自由组合端点由字段值中的 `*` 直接指定位置与分段 |
| 族 | 分类、模块、group | 按查询条件类型划分的端点集合，共 {len(FAMILIES)} 族 |

""",
        "security.md": """# 安全与隐私：什么是社工库，如何避免被社工

这一页不是接口文档，而是说明「社工库」的构成，并给出可执行的防护建议。相关概念与防护逻辑可以在此基础上展开。

## 网络安全语境下的"社工库"

社工库（Social Engineering Database）指的是把各类渠道泄露出来的个人信息汇总、清洗、结构化之后形成的数据库。其核心在聚合而非入侵：单条泄露记录价值有限，但把姓名、手机号、身份证号、住址、社交账号与消费记录拼接后，即可还原出一个人的完整画像。

数据通常来自几类渠道：早年安全性较差的网站被拖库、内部人员违规导出、公开爬取，以及"精准营销"数据在灰色市场中的多次转手。时间越久数据越陈旧，但身份类字段（姓名、身份证号、户籍）几乎终身不变，这正是其危害所在。

## 如何判断自己是否已经"被入库"

- 收到陌生的精准营销电话或短信，对方能报出收件人姓名与部分号码；
- 在多个平台上用同一个手机号注册，却陆续收到针对性的钓鱼信息；
- 在一些公开的泄露查询渠道里，能查到与自己相关的字段组合。

确认泄露后，优先止损：更换关键账户密码，提高对短信验证码的警惕，留意异常的账号登录。

## 如何避免被社工

社工攻击的关键不在技术，而在信息不对等：攻击者掌握的信息多于接收方预期，并据此取得信任。应对的核心是压缩信息暴露面：

- 不同平台用不同昵称和头像，避免跨站关联；
- 公开信息里尽量不暴露生日、籍贯、真实姓名这些"锚点字段"；
- 对来电、短信、私信中以"报出个人信息"博取信任的行为保持警惕；凡索要验证码、密码、转账的要求，一律拒绝；
- 重要账户开启两步验证，优先用 TOTP 而非短信验证码。

## 防止个人信息泄露的实用清单

- 密码分级：核心账户（邮箱、支付、通讯）用独立强密码，交给密码管理器；
- 邮箱分离：注册、金融、工作分别用不同邮箱，隔离风险；
- 最小化填写：非必要不填真实生日、住址、紧急联系人；
- 定期自查：用「Have I Been Pwned」这类公开服务检查邮箱是否出现在已知泄露中；
- 关注官方渠道：发现数据泄露后，第一时间按官方指引改密、换绑。

## 关于这份文档

数据存放在接口侧。字段字典的作用是说明每一列的含义，便于结果映射。

理解社工库的运作方式，本身也是防御的一部分：知道哪些字段会被拼成画像，才能有意识地减少这些字段的暴露。

相关页面：[关于本产品](about.md) · [字段字典](fields/index.md)
""",
        "about.md": f"""# 关于本产品

{contact_block()}
""",
    }


# ---------------------------------------------------------------- README
def render_readme(reqs: list[dict], fields: list[dict]) -> str:
    fam_rows = ["| 能力 | 端点数 | 说明 | 入口 |", "| --- | --- | --- | --- |"]
    for fam, cfg in FAMILIES.items():
        subs = [r for r in reqs if family_of(r["url"]) == fam]
        if not subs:
            continue
        fam_rows.append(f"| **{cfg['prefix']}** | {len(subs)} | {cfg['use']} | [docs/api/{slug_of(subs[0])}.md](docs/api/{slug_of(subs[0])}.md) |")

    dom_count: dict[str, int] = {}
    for f in fields:
        d = domain_of(f["field_id"])
        dom_count[d] = dom_count.get(d, 0) + 1
    dom_rows = ["| 字段域 | 字段数 | 字典 |", "| --- | --- | --- |"]
    ranked = [(d, n) for d, n in sorted(dom_count.items(), key=lambda x: -x[1]) if not d.startswith("未归类")]
    for dom, n in ranked[:10]:
        dom_rows.append(f"| {dom} | {n} | [fields/{dom_slug(dom)}.md](docs/fields/{dom_slug(dom)}.md) |")

    return f"""<div align="center">
<img src="assets/banner.jpg" alt="Doraemon API" width="720">

# 社工库聚合API v1.6.1

**百亿级数据 · 毫秒级响应 · 多源头核验**

![Platform](https://img.shields.io/badge/platform-Telegram-26A5E4)
![Endpoints](https://img.shields.io/badge/endpoints-{len(reqs)}-blue)
![Fields](https://img.shields.io/badge/fields-{len(fields)}-blueviolet)
![Scale](https://img.shields.io/badge/data-10B%2B-success)
![Latency](https://img.shields.io/badge/latency-ms-brightgreen)
![Pricing](https://img.shields.io/badge/pricing-free-success)

[在线文档](https://shegongkuapi.github.io/sgk-api-docs) · [快速开始](docs/quickstart.md) · [接口总览](docs/api-index.md) · [字段字典](docs/fields/index.md) · [获取 API](docs/about.md)

</div>

---

## 概览

社工库聚合API 为开发者构建简单易用、响应迅速、稳定可靠的中国大陆隐私泄露数据查询服务。全面支持姓名、身份证、手机号、地址、快递、医疗等多种查询方式，提供 {len(reqs)} 个查询端点与 {len(fields)} 个返回字段，实现数据的精准检索与多源核验。

可查询字段覆盖身份证件、联系方式、地域与地址、工作与履历、企业工商、司法执行、车辆与出行、酒店与消费、金融与银行卡、教育与学籍、医疗与健康。条件可单独使用，也可按姓名与身份证、姓名与手机号、姓名与地址等方式组合，结果分页返回并给出命中记录总数。字段含义见[字段字典](docs/fields/index.md)，各端点可用条件见[接口总览](docs/api-index.md)。

## 快速开始

```bash
curl -X POST "https://api.example.com/api/v1/query/mobile/term" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer $TOKEN" \\
  -d '{{"mobile":"13800000000","page":1,"size":10,"index":[]}}'
```

```python
import requests

resp = requests.post(
    "https://api.example.com/api/v1/query/mobile/term",
    headers={{"Authorization": "Bearer $TOKEN"}},
    json={{"mobile": "13800000000", "page": 1, "size": 10, "index": []}},
)
print(resp.json()["data"]["items"])
```

所有端点统一返回 `{{code, msg, data}}`：`data.items` 为记录数组，`data.pagination` 负责翻页，`data.took_ms` 为服务端耗时。详见[响应结构](docs/response.md)。

尚未获取 Token 时，可通过 [@duolabot (https://t.me/duolabot?start=1)](https://t.me/duolabot?start=1) 绑定白名单后直接使用。

## 能力

{chr(10).join(fam_rows)}

全部 {len(reqs)} 个端点及其参数，见[接口总览](docs/api-index.md)。

## 场景

- **要素核验**：判断姓名、证件号、手机号等要素是否对应同一条记录；
- **记录补全**：已知部分字段时，补全地址、联系方式、工作单位等信息；
- **关联查询**：以手机号、姓名或平台账号为入口，定位关联记录；
- **条件筛选**：按地区、出生年份、性别等条件返回符合条件的记录；
- **企业与司法信息查询**：检索工商登记、司法执行等公开类记录；
- **数据比对**：与企业自有数据比对，识别重复或缺失的记录。

## 定价

接口当前以公益方式提供，不收取费用。每个账户默认附带 **1000 美元**额度，按实际用量扣减；额度用尽后可由客服追加，单次追加 **10 万美元**，追加后继续免费使用。

{contact_block()}

## 常见问题

### 是否需要申请 API？

无需申请。通过 Telegram 机器人 [@duolabot (https://t.me/duolabot?start=1)](https://t.me/duolabot?start=1) 绑定白名单后即可使用，无审批流程，无排队等待。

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
| [接口总览](docs/api-index.md) | {len(reqs)} 个端点全表 |
| [更新记录](docs/changelog.md) | 最近一次同步新增的端点、性能优化与费率调整 |
| [字段字典](docs/fields/index.md) | {len(fields)} 个返回字段的含义 |
| [响应结构](docs/response.md) | 外壳、分页、计费、错误码 |
| [常见问题](docs/faq.md) | 接入常见问题汇总 |
| [安全与隐私](docs/security.md) | 社工库的构成与防护方式 |
| [关于本产品](docs/about.md) | 获取 API 与联系方式 |

## 字段字典（{len(fields)} 个字段）

{chr(10).join(dom_rows)}

全部字段见[字段字典索引](docs/fields/index.md)。

## 合规与安全

数据存放在接口侧，本文档仅说明使用方法。理解社工库的构成同样是防护的一部分：[安全与隐私](docs/security.md) 说明了数据的常见来源、如何判断个人信息是否已被收录，以及如何降低个人信息暴露面。

## Star History

<a href="https://www.star-history.com/?repos=shegongkuapi%2Fsgk-api-docs&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=shegongkuapi/sgk-api-docs&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=shegongkuapi/sgk-api-docs&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=shegongkuapi/sgk-api-docs&type=date&legend=top-left" />
 </picture>
</a>

---

<div align="center">
<sub>为开发者构建 · <a href="https://github.com/shegongkuAPI">github.com/shegongkuAPI</a></sub>
</div>
"""


# ---------------------------------------------------------------- llms.txt
def render_llms(reqs: list[dict], fields: list[dict]) -> tuple[str, str]:
    lines = [
        "# 社工库聚合API",
        "",
        f"> 百亿级真实泄露数据查询接口：{len(reqs)} 个端点、{len(fields)} 个字段。查询端点使用 "
        "`POST /api/v1/query/**`，通用查询与账户管理另有 GET 形式；请求与响应结构统一——请求用 "
        "`page`/`size`/`index` 分页与库过滤，响应是 `{code,msg,data}` 外壳，`data.items` 为记录数组，"
        "`data.pagination` 为分页信息。",
        "",
        "字段名统一使用 `field_id`（英文小写下划线），中文含义见字段字典。"
        "含 `x_` 前缀的字段是来源列直通字段，语义在字典的「说明」列。",
        "",
        "## 核心文档",
        "",
        f"- [快速开始](docs/quickstart.md): 申请 Token、设置 API_URL、发出第一个请求",
        f"- [接口总览](docs/api-index.md): 全部端点的方法、路径与说明",
        f"- [更新记录](docs/changelog.md): 最近一次同步新增的端点、性能优化与费率调整",
        f"- [响应结构](docs/response.md): 外壳、分页、计费字段与错误码",
        f"- [常见问题](docs/faq.md): 参数组合、分页、通配符、计费",
        f"- [安全与隐私](docs/security.md): 社工库是什么、如何避免被社工",
        f"- [关于本产品](docs/about.md): 产品背景、技术、数据规模",
        "",
        "## 接口族",
        "",
    ]
    for fam, cfg in FAMILIES.items():
        subs = [r for r in reqs if family_of(r["url"]) == fam]
        if not subs:
            continue
        lines.append(f"### {cfg['title']}（{len(subs)} 个端点）")
        lines.append("")
        for r in subs[:40]:
            up = r["url"].replace("{{API_URL}}", "").split("?")[0]
            lines.append(f"- [{cn_title(r['label'] or '', fam)}](docs/api/{slug_of(r)}.md): `{r['method']} {up}`")
        lines.append("")

    lines += ["## 字段字典", ""]
    dom_count: dict[str, int] = {}
    for f in fields:
        d = domain_of(f["field_id"])
        dom_count[d] = dom_count.get(d, 0) + 1
    for dom, n in sorted(dom_count.items(), key=lambda x: -x[1]):
        lines.append(f"- [{dom}（{n} 字段）](docs/fields/{dom_slug(dom)}.md)")
    lines += ["", "## Optional", "",
              f"- [字段字典索引](docs/fields/index.md): 全部字段域入口",
              f"- [llms-full.txt](llms-full.txt): 全量单文件版，适合一次性抓取", ""]

    full = ["# 社工库 API 全量说明", ""]
    full.append("查询端点：POST /api/v1/query/**，Header: Authorization: Bearer $TOKEN，Content-Type: application/json。")
    full.append("统一响应外壳：{code, msg, data:{page,size,total:{value,exact},took_ms,token_estimate,token_amount,magnification,items[],pagination:{current_page,page_size,prev_page,next_page,has_prev,has_next}}}。")
    full.append("")
    for r in reqs:
        fam = family_of(r["url"])
        params = parse_body(r["body"]) or parse_params(r.get("params"))
        ps = "；".join(f"{p['key']}({p['dtype']},{'必填' if p['required']=='是' else '可选'}) {clean_note(p['note'])}" for p in params)
        full.append(f"## {FAMILIES[fam]['prefix']} · {cn_title(r['label'] or '', fam)}")
        full.append(f"端点：{r['method']} {_public_url(r['url'].replace('{{API_URL}}',''))}")
        full.append(f"参数：{ps}")
        full.append(f"说明：{_scenes(fam, params, _rel_url(r)).splitlines()[0]}")
        full.append("")
    full.append("## 字段字典（field_id = 中文含义）")
    for f in fields:
        full.append(f"- {f['field_id']} = {f['field_name']}（{f['description']}）")
    return "\n".join(lines), "\n".join(full)


# ---------------------------------------------------------------- 更新记录
RELEASE_DATE = "2026-12-27"
RELEASE_COLLECTION = "1.1.5"
RELEASE_UPDATED = "2026-12-27T09:45:45Z"
PREV_ENDPOINTS = 130
PREV_FIELDS = 674

NEW_ENDPOINTS = [
    "/api/v1/query/mobile/fuzzy/placeholder/custom",
    "/api/v1/query/id_card/fuzzy/placeholder/custom",
    "/api/v1/query/name_mobile/fuzzy/placeholder/custom",
    "/api/v1/query/name_mobile/fuzzy/placeholder/any/prefix",
    "/api/v1/query/name_mobile/fuzzy/placeholder/any/suffix",
    "/api/v1/query/name_mobile/fuzzy/placeholder/any/before_and_after",
    "/api/v1/query/name_mobile/fuzzy/placeholder/any/center",
    "/api/v1/query/name_mobile/fuzzy/placeholder/any/custom",
    "/api/v1/query/name_id_card/placeholder/custom",
    "/api/v1/query/name_id_card/placeholder/any/prefix",
    "/api/v1/query/name_id_card/placeholder/any/suffix",
    "/api/v1/query/name_id_card/placeholder/any/before_and_after",
    "/api/v1/query/name_id_card/placeholder/any/center",
    "/api/v1/query/name_id_card/placeholder/any/custom",
    "/api/v1/query/other/term/license_plate",
    "/field.json",
    "/area.mapping.json",
]

PERF_ENDPOINTS = [
    "/api/v1/query/name/fuzzy/prefix/name",
    "/api/v1/query/mobile/fuzzy/placeholder/prefix",
    "/api/v1/query/mobile/fuzzy/placeholder/before_and_after",
    "/api/v1/query/mobile/fuzzy/placeholder/center",
    "/api/v1/query/id_card/fuzzy/placeholder/prefix",
    "/api/v1/query/id_card/fuzzy/placeholder/before_and_after",
    "/api/v1/query/id_card/fuzzy/placeholder/center",
    "/api/v1/query/name_mobile/fuzzy/placeholder/prefix",
    "/api/v1/query/name_mobile/fuzzy/placeholder/before_and_after",
    "/api/v1/query/name_mobile/fuzzy/placeholder/center",
    "/api/v1/query/name_id_card/placeholder/prefix",
    "/api/v1/query/name_id_card/placeholder/before_and_after",
    "/api/v1/query/name_id_card/placeholder/center",
]

RATE_ADJUSTMENTS = [
    ("/api/v1/query/name/fuzzy/prefix/name", "300X", "75X"),
    ("/api/v1/query/mobile/fuzzy/placeholder/prefix", "125X", "25X"),
    ("/api/v1/query/mobile/fuzzy/placeholder/before_and_after", "125X", "25X"),
    ("/api/v1/query/mobile/fuzzy/placeholder/center", "25X", "20X"),
    ("/api/v1/query/id_card/fuzzy/placeholder/prefix", "175X", "55X"),
    ("/api/v1/query/id_card/fuzzy/placeholder/suffix", "125X", "25X"),
    ("/api/v1/query/id_card/fuzzy/placeholder/before_and_after", "150X", "55X"),
    ("/api/v1/query/id_card/fuzzy/placeholder/center", "175X", "55X"),
    ("/api/v1/query/name_mobile/fuzzy/placeholder/prefix", "50X", "25X"),
    ("/api/v1/query/name_mobile/fuzzy/placeholder/before_and_after", "75X", "45X"),
    ("/api/v1/query/name_mobile/fuzzy/placeholder/center", "50X", "25X"),
    ("/api/v1/query/name_id_card/placeholder/prefix", "125", "55X"),
    ("/api/v1/query/name_id_card/placeholder/suffix", "50X", "25X"),
    ("/api/v1/query/name_id_card/placeholder/before_and_after", "75X", "55X"),
    ("/api/v1/query/name_id_card/placeholder/center", "100X", "40X"),
]


def render_changelog(reqs: list[dict], fields: list[dict]) -> str:
    by_path: dict[str, dict] = {}
    for r in reqs:
        by_path.setdefault(r["url"].replace("{{API_URL}}", "").split("?")[0], r)

    def locate(path: str) -> tuple[str, dict]:
        r = by_path.get(path)
        if r is None:
            raise KeyError(f"changelog references missing endpoint: {path}")
        return FAMILIES[family_of(r["url"])]["prefix"], r

    def ep_row(path: str) -> str:
        cap, r = locate(path)
        fam = family_of(r["url"])
        return f"| {cap} | [{cn_title(r['label'] or '', fam)}](api/{slug_of(r)}.md) | `{r['method']}` | `{path}` |"

    lines = [
        "# 更新记录", "",
        f"本页记录接口清单的增量变化。最近一次同步为 {RELEASE_DATE}，对应接口导出文件版本 {RELEASE_COLLECTION}，"
        f"导出时间 {RELEASE_UPDATED}。此前为 {PREV_ENDPOINTS} 个端点、{PREV_FIELDS} 个字段；"
        f"当前为 {len(reqs)} 个端点、{len(fields)} 个字段。", "",
        "## 新增端点", "",
        f"本次新增 {len(NEW_ENDPOINTS)} 个端点，原有端点的路径保持不变。服务检测端点 `GET /api/v1/ping` 与 "
        "`POST /api/v1/ping` 新增查询参数 `t`，取值为客户端生成的当前时间戳。", "",
        "| 能力 | 端点 | 方法 | 路径 |", "| --- | --- | --- | --- |",
    ]
    lines += [ep_row(p) for p in NEW_ENDPOINTS]
    lines += [
        "", "其中 `GET /field.json` 与 `GET /area.mapping.json` 在接口导出文件中位于「账户管理-开发中」分组。", "",
        "## 命名与分组", "",
        "- 姓名-手机号、姓名-身份证两个族的端点名称统一为「精确姓名 + 模糊手机号」或「精确姓名 + 模糊身份证」的写法，括号内列出具体条件，端点路径不变。",
        "- 原「前后」统一写作「首尾」，生成后的页面标题统一使用「两端」。",
        "- 通用查询单参数检索 `GET /api/v1/query/normal/search` 的示例值由手机号改为车牌号，单参数跨库匹配覆盖车牌号。",
        "", "## 性能优化", "",
        "以下端点列入本次接口更新说明的性能优化范围，请求方式、参数与响应结构均未变化。", "",
        "| 能力 | 端点 | 方法 | 路径 |", "| --- | --- | --- | --- |",
    ]
    lines += [ep_row(p) for p in PERF_ENDPOINTS]
    lines += [
        "", "## 费率调整", "",
        "下表按接口更新说明原文整理，计费单位沿用原文写法。", "",
        "| 能力 | 端点 | 调整前 | 调整后 |", "| --- | --- | --- | --- |",
    ]
    for path, before, after in RATE_ADJUSTMENTS:
        cap, r = locate(path)
        fam = family_of(r["url"])
        lines.append(f"| {cap} | [{cn_title(r['label'] or '', fam)}](api/{slug_of(r)}.md) | {before} | {after} |")
    lines += ["", "相关页面：[接口总览](api-index.md) · [快速开始](quickstart.md) · [响应结构](response.md)", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- mkdocs
def render_mkdocs(reqs: list[dict], fields: list[dict]) -> str:
    nav = ["  - 概览: index.md", "  - 快速开始: quickstart.md", "  - 接口总览: api-index.md",
           "  - 更新记录: changelog.md",
           "  - 响应结构: response.md", "  - 常见问题: faq.md", "  - 术语表: glossary.md",
           "  - 安全与隐私: security.md", "  - 关于本产品: about.md"]
    nav.append("  - 字段字典:")
    nav.append("      - 索引: fields/index.md")
    for dom in FIELD_DOMAINS:
        nav.append(f"      - {dom}: fields/{dom_slug(dom)}.md")
    for fam, cfg in FAMILIES.items():
        subs = [r for r in reqs if family_of(r["url"]) == fam]
        if not subs:
            continue
        nav.append(f"  - {cfg['title']}:")
        for r in subs:
            nav.append(f"      - {cn_title(r['label'] or '', fam)}: api/{slug_of(r)}.md")
    return (
        "site_name: 社工库聚合API\n"
        f"site_description: 百亿级真实泄露数据查询接口：{len(reqs)} 个端点、{len(fields)} 个字段，按手机号、姓名、身份证号反查\n"
        f"site_url: {SITE_URL}/\n"
        "theme:\n  name: material\n  custom_dir: overrides\n  language: zh\n  features:\n"
        "    - navigation.sections\n    - navigation.indexes\n    - content.code.copy\n"
        "    - search.highlight\n"
        "markdown_extensions:\n  - admonition\n  - tables\n  - toc:\n      permalink: true\n"
        "plugins:\n  - search:\n      lang: [zh, en]\n"
        "nav:\n" + "\n".join(nav) + "\n"
    )


# ---------------------------------------------------------------- main
def main() -> int:
    reqs = load_collection()
    fields = load_fields()
    if not reqs:
        print("no requests parsed", file=sys.stderr)
        return 1
    build_domain_map(fields)

    API_DIR.mkdir(parents=True, exist_ok=True)
    FIELD_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS / "fields").mkdir(parents=True, exist_ok=True)
    (DOCS / "api" / "index.md").parent.mkdir(parents=True, exist_ok=True)

    # 清理上一轮产物，避免改名后留下孤儿页
    for pat in ("api/*.md", "fields/*.md"):
        for old in DOCS.glob(pat):
            old.unlink()

    by_fam: dict[str, list[dict]] = {}
    for r in reqs:
        by_fam.setdefault(family_of(r["url"]), []).append(r)

    written = 0
    for r in reqs:
        slug, md = render_endpoint(r, fields, by_fam[family_of(r["url"])])
        (API_DIR / f"{slug}.md").write_text(md, encoding="utf-8", newline="\n")
        written += 1

    for name, txt in render_static_pages(reqs, fields).items():
        (DOCS / name).write_text(txt, encoding="utf-8", newline="\n")

    (DOCS / "index.md").write_text(render_index(reqs, fields), encoding="utf-8", newline="\n")
    (DOCS / "api-index.md").write_text(render_api_index(reqs), encoding="utf-8", newline="\n")
    (DOCS / "changelog.md").write_text(render_changelog(reqs, fields), encoding="utf-8", newline="\n")

    fpages = render_field_pages(fields)
    frows = ["# 字段字典索引", "",
             f"全部 {len(fields)} 个字段按使用场景分成 {len(fpages)} 个域，每域一页，列出 `field_id`、中文含义与取值说明。", "",
             "| 域 | 字段数 | 入口 |", "| --- | --- | --- |"]
    all_doms = list(FIELD_DOMAINS) + sorted({domain_of(f["field_id"]) for f in fields if f["field_id"] not in DOMAIN_INDEX})
    for dom, items in sorted(((d, [f for f in fields if domain_of(f["field_id"]) == d]) for d in all_doms), key=lambda x: -len(x[1])):
        if not items:
            continue
        frows.append(f"| {dom} | {len(items)} | [{dom_slug(dom)}.md]({dom_slug(dom)}.md) |")
    frows += ["", "## 字段命名约定", "",
              "- 全小写 + 下划线，语义化英文；`_other` / `_2` 后缀表示同一条记录中的第 2、3 个同名字段。",
              "- `x_` 前缀 = 来源列直通字段（列名散列），语义见各表「说明」列。",
              "- `id_card_masked` 是脱敏形态，`id_card_invalid` 是校验未通过的原始值，二者都不是有效证件号。"]
    (DOCS / "fields" / "index.md").write_text("\n".join(frows), encoding="utf-8", newline="\n")
    for fn, txt in fpages.items():
        (FIELD_DIR / f"{fn}.md").write_text(txt, encoding="utf-8", newline="\n")
        written += 1

    (ROOT / "README.md").write_text(render_readme(reqs, fields), encoding="utf-8", newline="\n")
    llms, llms_full = render_llms(reqs, fields)
    (ROOT / "llms.txt").write_text(llms, encoding="utf-8", newline="\n")
    (ROOT / "llms-full.txt").write_text(llms_full, encoding="utf-8", newline="\n")
    (ROOT / "mkdocs.yml").write_text(render_mkdocs(reqs, fields), encoding="utf-8", newline="\n")

    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        "User-agent: GPTBot\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8", newline="\n")

    # 静态文件同步进 docs/，mkdocs 才会发布到站点根
    for _name in ("llms.txt", "llms-full.txt", "robots.txt"):
        (DOCS / _name).write_text((ROOT / _name).read_text(encoding="utf-8"), encoding="utf-8", newline="\n")

    # 纯文本站点地图：每行一个绝对 URL，与 MkDocs 生成的 sitemap.xml 一一对应
    txt_lines = []
    for md_path in sorted(DOCS.rglob("*.md")):
        rel = md_path.relative_to(DOCS).as_posix()
        if rel == "index.md":
            url_path = ""
        else:
            url_path = rel[:-3] + "/"
        txt_lines.append(f"{SITE_URL}/{quote(url_path, safe='/')}")
    (DOCS / "sitemap.txt").write_text("\n".join(txt_lines) + "\n", encoding="utf-8", newline="\n")

    # Atom 1.0 与 RSS 2.0 订阅源：Google 的站点地图协议同样接受 Feed 格式
    feed_updated = RELEASE_UPDATED
    atom_entries, rss_items = [], []
    for md_path in sorted(DOCS.rglob("*.md")):
        rel = md_path.relative_to(DOCS).as_posix()
        url = f"{SITE_URL}/" if rel == "index.md" else f"{SITE_URL}/{quote(rel[:-3] + '/', safe='/')}"
        title = rel
        for line in md_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        t, u = escape(title), escape(url)
        atom_entries.append(
            f"  <entry>\n    <title>{t}</title>\n    <link href=\"{u}\" />\n    <id>{u}</id>\n    <updated>{feed_updated}</updated>\n  </entry>"
        )
        rss_items.append(
            f"    <item>\n      <title>{t}</title>\n      <link>{u}</link>\n      <guid isPermaLink=\"true\">{u}</guid>\n    </item>"
        )
    atom_xml = (
        "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n"
        "<feed xmlns=\"http://www.w3.org/2005/Atom\">\n"
        "  <title>社工库聚合API</title>\n"
        f"  <link href=\"{SITE_URL}/\" />\n"
        f"  <link rel=\"self\" href=\"{SITE_URL}/atom.xml\" />\n"
        f"  <id>{SITE_URL}/</id>\n"
        f"  <updated>{feed_updated}</updated>\n"
        "  <author>\n    <name>shegongkuAPI</name>\n  </author>\n"
        + "\n".join(atom_entries) + "\n</feed>\n"
    )
    rss_xml = (
        "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n"
        "<rss version=\"2.0\">\n  <channel>\n"
        "    <title>社工库聚合API</title>\n"
        f"    <link>{SITE_URL}/</link>\n"
        "    <description>社工库聚合API 文档</description>\n"
        + "\n".join(rss_items) + "\n  </channel>\n</rss>\n"
    )
    (DOCS / "atom.xml").write_text(atom_xml, encoding="utf-8", newline="\n")
    (DOCS / "rss.xml").write_text(rss_xml, encoding="utf-8", newline="\n")

    print(f"endpoints={len(reqs)} fields={len(fields)} pages_written={written + len(fpages)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
