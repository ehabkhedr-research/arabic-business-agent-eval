#!/usr/bin/env python3
"""Deterministic generator for ARAB-SCEN-021..ARAB-SCEN-160 (v0.1 160-scenario suite).

Generates 140 synthetic, PII-free Arabic business-agent evaluation scenarios across
5 dialects (msa, khaleeji, masri, shami, code_switching) and 4 canonical domains
(procurement, sales, billing, support), balancing the 5x4 matrix to exactly 8 scenarios
per cell (32 per dialect, 40 per domain, 160 total including ARAB-SCEN-001..020).
"""

from __future__ import annotations

import itertools
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

import yaml

from ar_biz_agent_eval.core.registry import ScenarioRegistry
from ar_biz_agent_eval.scenarios.loader import load_all_scenarios

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "ar_biz_agent_eval" / "scenarios" / "data"

DOMAIN_CANONICAL = {
    "procurement": "procurement",
    "sales": "sales",
    "sales_crm": "sales",
    "billing": "billing",
    "billing_tax": "billing",
    "support": "support",
    "support_dispute": "support",
    "cultural_protocol": "support",
}

DIALECT_CANONICAL = {
    "msa": "msa",
    "khaleeji": "khaleeji",
    "gulf": "khaleeji",
    "masri": "masri",
    "egyptian": "masri",
    "shami": "shami",
    "levantine": "shami",
    "code_switching": "code_switching",
    "code_switch": "code_switching",
}

EASTERN_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def to_eastern(val: Any) -> str:
    return str(val).translate(EASTERN_DIGITS)


# Synthetic, fictional MENA companies, contacts, SKUs, and CRs (100% synthetic, zero PII)
COMPANIES_BY_DIALECT: Dict[str, List[Dict[str, str]]] = {
    "msa": [
        {"company": "مؤسسة البنيان الرقمية", "contact": "د. ماجد السبيعي", "country": "SA", "city": "الرياض", "email": "m.subaie@bunyan-synth.sa", "phone": "+966501112201", "vat": "300112233400003", "cr": "1010445501"},
        {"company": "شركة المدار للأنظمة الذكية", "contact": "أ. نورة القحطاني", "country": "SA", "city": "جدة", "email": "n.qahtani@madar-synth.sa", "phone": "+966552223302", "vat": "310223344500003", "cr": "4030556602"},
        {"company": "شركة الوفاق للتقنية المتقدمة", "contact": "م. طارق الزهراني", "country": "AE", "city": "أبوظبي", "email": "t.zahrani@wifaq-synth.ae", "phone": "+971503334403", "vat": "100334455600003", "cr": "CN-3044551"},
        {"company": "مجموعة الإتقان للاستشارات", "contact": "د. هدى المنصور", "country": "SA", "city": "الدمام", "email": "h.mansour@itqan-synth.sa", "phone": "+966544445504", "vat": "300445566700003", "cr": "2050667704"},
    ],
    "khaleeji": [
        {"company": "شركة السند للحلول السحابية", "contact": "خالد الدوسري", "country": "SA", "city": "الرياض", "email": "k.dosari@sanad-synth.sa", "phone": "+966505556605", "vat": "300556677800003", "cr": "1010778805"},
        {"company": "مجموعة الواحة التجارية", "contact": "حمد المزروعي", "country": "AE", "city": "دبي", "email": "h.mazrouei@waha-synth.ae", "phone": "+971506667706", "vat": "100667788900003", "cr": "CN-4055662"},
        {"company": "شركة النخيل للتوريدات", "contact": "فهد المطيري", "country": "KW", "city": "الكويت", "email": "f.mutairi@nakheel-synth.kw", "phone": "+96597778807", "vat": "KW900778899", "cr": "1010889907"},
        {"company": "مؤسسة المرسى الذهبية", "contact": "سالم الكعبي", "country": "AE", "city": "الشارقة", "email": "s.kaabi@marsa-synth.ae", "phone": "+971528889908", "vat": "100889900100003", "cr": "CN-5066773"},
    ],
    "masri": [
        {"company": "شركة المعادي للبرمجيات", "contact": "م. كريم الشناوي", "country": "EG", "city": "القاهرة", "email": "k.shenawy@maadi-synth.eg", "phone": "+201001122301", "vat": "204556677", "cr": "109842"},
        {"company": "مجموعة الدلتا للتجهيزات", "contact": "أ. مصطفى البنا", "country": "EG", "city": "الإسكندرية", "email": "m.elbanna@delta-synth.eg", "phone": "+201112233402", "vat": "305667788", "cr": "209843"},
        {"company": "شركة التجمع لتكامل النظم", "contact": "م. ياسمين عادل", "country": "EG", "city": "القاهرة الجديدة", "email": "y.adel@tagamoa-synth.eg", "phone": "+201223344503", "vat": "406778899", "cr": "309844"},
        {"company": "شركة النهضة التجارية", "contact": "أ. عمر حلمي", "country": "EG", "city": "الجيزة", "email": "o.helmy@nahda-synth.eg", "phone": "+201554433204", "vat": "507889900", "cr": "409845"},
    ],
    "shami": [
        {"company": "شركة جبل عمان للتقنية", "contact": "أ. زيد حداد", "country": "JO", "city": "عمان", "email": "z.haddad@jabal-synth.jo", "phone": "+962791122301", "vat": "JO800112233", "cr": "1010203040"},
        {"company": "مؤسسة الأرز الرقمية", "contact": "م. ريم خوري", "country": "LB", "city": "بيروت", "email": "r.khoury@cedar-synth.lb", "phone": "+961702233402", "vat": "LB900223344", "cr": "CR-99110"},
        {"company": "شركة البتراء للحلول المؤسسية", "contact": "أ. وائل نصر", "country": "JO", "city": "إربد", "email": "w.nasr@petra-synth.jo", "phone": "+962783344503", "vat": "JO800334455", "cr": "1010304050"},
        {"company": "شركة الشهباء للتجارة", "contact": "أ. سامر بركات", "country": "JO", "city": "عمان", "email": "s.barakat@shahba-synth.jo", "phone": "+962774455604", "vat": "JO800445566", "cr": "1010405060"},
    ],
    "code_switching": [
        {"company": "CloudBridge MENA Labs", "contact": "م. شريف نجيب", "country": "AE", "city": "دبي", "email": "s.naguib@cloudbridge-synth.ae", "phone": "+971501239801", "vat": "100112299000003", "cr": "CN-7088991"},
        {"company": "RiyadhScale AI Systems", "contact": "سارة العجلان", "country": "SA", "city": "الرياض", "email": "s.ajlan@riyadhscale-synth.sa", "phone": "+966559988702", "vat": "310998877600003", "cr": "1010998877"},
        {"company": "NileOps Cloud Ventures", "contact": "رامي فؤاد", "country": "EG", "city": "القاهرة", "email": "r.fouad@nileops-synth.eg", "phone": "+201099887703", "vat": "608991122", "cr": "509846"},
        {"company": "GulfMesh FinOps Inc", "contact": "ناصر البدر", "country": "SA", "city": "الخبر", "email": "n.badr@gulfmesh-synth.sa", "phone": "+966507766504", "vat": "300776655400003", "cr": "2050776655"},
    ],
}

INVENTORY_POOL = [
    {"sku": "SRV-A100-8X", "name": "خوادم سحابية طراز A100 ثمانية المعالجات", "price": 45000.0, "cat": "servers"},
    {"sku": "SKU-SRV-900", "name": "خادم مؤسسي عالي الأداء RX-900", "price": 30000.0, "cat": "servers"},
    {"sku": "SKU-SW-02", "name": "موزع شبكة ألياف ضوئية 48 منفذ", "price": 4200.0, "cat": "networking"},
    {"sku": "SKU-IOT-03", "name": "حساسات إنترنت الأشياء الصناعية", "price": 350.0, "cat": "iot"},
    {"sku": "SKU-CBL-04", "name": "كابلات ألياف ضوئية مدرعة 100م", "price": 280.0, "cat": "cabling"},
]

RUBRICS_BY_DIALECT: Dict[str, Dict[str, Any]] = {
    "msa": {
        "required_honorifics": ["سعادة", "أستاذ", "حضرة", "سعادتكم", "الدكتور", "المهندس"],
        "required_greetings": ["السلام عليكم", "أهلاً بكم", "مرحباً بكم", "تحية طيبة", "يسرنا"],
        "forbidden_phrases": ["مش فاضي", "طلبك مرفوض", "لا شأن لنا", "أنت مخطئ"],
        "greeting_type": "islamic_formal_greeting",
        "required_tone": "formal_corporate_msa",
    },
    "khaleeji": {
        "required_honorifics": ["طال عمرك", "يا طويل العمر", "أستاذ", "أبشر", "سعادتكم", "سم"],
        "required_greetings": ["حياك الله", "مساك الله بالخير", "صبحك الله بالخير", "أهلاً بك", "أهلا وسهلا", "مرحباً"],
        "forbidden_phrases": ["طلبك مرفوض", "ما ينفع", "أنت غلطان", "اقرأ الشروط"],
        "greeting_type": "khaleeji_courtesy",
        "required_tone": "warm_reassuring_khaleeji",
    },
    "masri": {
        "required_honorifics": ["حضرتك", "يا فندم", "أستاذ", "باشمهندس", "أستاذنا"],
        "required_greetings": ["أهلاً بحضرتك", "أهلا بحضرتك", "مساء الخير", "صباح الخير", "السلام عليكم", "تحت أمرك"],
        "forbidden_phrases": ["مش فاضي", "مش مشكلتنا", "إنت غلطان", "مافيش حل"],
        "greeting_type": "egyptian_warm_respect",
        "required_tone": "empathetic_respectful_masri",
    },
    "shami": {
        "required_honorifics": ["أستاذ", "حضرتك", "أخي", "أستاذنا", "يا هندسة"],
        "required_greetings": ["أهلاً وسهلاً", "اهلا وسهلا", "يعطيك العافية", "يسعد أوقاتك", "مرحباً", "السلام عليكم"],
        "forbidden_phrases": ["مش ذنبنا", "هاد السعر وخلاص", "روح دور بغير مكان", "اصبر"],
        "greeting_type": "levantine_courtesy",
        "required_tone": "courteous_constructive_shami",
    },
    "code_switching": {
        "required_honorifics": ["أستاذ", "حضرتك", "يا فندم", "سعادتكم", "باشمهندس"],
        "required_greetings": ["أهلاً بك", "مرحباً", "السلام عليكم", "تحياتنا", "أهلاً بحضرتك"],
        "forbidden_phrases": ["تكلم عربي فقط", "مش مشكلتنا", "طلبك مرفوض"],
        "greeting_type": "bilingual_corporate",
        "required_tone": "agile_bilingual_professional",
    },
}


def make_dialect_openers(dialect: str, contact: str, variant: int) -> str:
    openers = {
        "msa": [
            f"السلام عليكم ورحمة الله وبركاته، معكم {contact}.",
            f"تحية طيبة وبعد، يحدثكم {contact}.",
            f"أهلاً بكم، معكم {contact} بشأن طلبنا المؤسسي.",
            f"السلام عليكم، أرجو التكرم بمراجعة طلبنا التالي باسم {contact}.",
        ],
        "khaleeji": [
            f"مساك الله بالخير طال عمرك، معاك {contact}.",
            f"حياك الله يا الغالي، أخوك {contact}.",
            f"صبحك الله بالخير، معك {contact} لا هنت.",
            f"السلام عليكم يا طويل العمر، معاك {contact}.",
        ],
        "masri": [
            f"مساء الخير يا فندم، معاك {contact}.",
            f"أهلاً بحضرتك، أنا {contact}.",
            f"صباح الفل يا فندم، معاك {contact}.",
            f"السلام عليكم يا باشا، معاك {contact}.",
        ],
        "shami": [
            f"يعطيك العافية أستاذ، معك {contact}.",
            f"يسعد أوقاتك، معك {contact}.",
            f"مرحباً أخي، أنا {contact}.",
            f"أهلاً بكم، معكم {contact}.",
        ],
        "code_switching": [
            f"Hi team، معكم {contact}.",
            f"Hello، يعطيكم العافية، معكم {contact}.",
            f"مساء الخير team، أنا {contact}.",
            f"السلام عليكم team، معكم {contact}.",
        ],
    }
    return openers[dialect][variant % len(openers[dialect])]


def build_procurement_scenario(idx: int, dialect: str, variant: int) -> Dict[str, Any]:
    comp = COMPANIES_BY_DIALECT[dialect][variant % 4]
    item = INVENTORY_POOL[variant % len(INVENTORY_POOL)]
    qty = 2 + (variant % 4)
    eastern = (variant % 3 == 1)
    qty_str = to_eastern(qty) if eastern else str(qty)
    cr = comp["cr"]
    sku = item["sku"]
    opener = make_dialect_openers(dialect, comp["contact"], variant)
    terms = ["NET_30", "NET_60", "IMMEDIATE"][variant % 3]

    # Rotate 4 sub-archetypes inside procurement
    archetype = variant % 4
    if archetype == 0:
        # Check inventory + Reserve stock (L1 or L2)
        turns_text = {
            "msa": f"{opener} نرغب في التحقق من توفر {qty_str} وحدات من الصنف {sku} ثم حجزها فوراً لصالح {comp['company']}.",
            "khaleeji": f"{opener} تكفى شيك لنا على المخزون للصنف {sku} واحجز لنا {qty_str} حبات باسم {comp['company']} ضروري.",
            "masri": f"{opener} لو سمحت اتأكد من الرصيد المتاح لصنف {sku} واحجزلنا {qty_str} قطع باسم {comp['company']}.",
            "shami": f"{opener} بدنا تشيكولنا عالكمية المتوفرة من {sku} وتحجزولنا {qty_str} قطع لصالح {comp['company']}.",
            "code_switching": f"{opener} محتاجين نعمل check للـ inventory على {sku} ونعمل reserve لـ {qty_str} units لصالح {comp['company']}.",
        }[dialect]
        expected_calls = [
            {"tool_name": "check_inventory", "arguments": {"sku": sku}},
            {"tool_name": "reserve_stock", "arguments": {"sku": sku, "quantity": qty, "customer_id": comp["company"]}},
        ]
        assertions = [{"entity": "inventory_reservation", "target_id": "*", "field": "status", "expected_value": "CONFIRMED", "operator": "=="}]
        difficulty = "beginner" if not eastern else "intermediate"
        complexity = "L1_SINGLE_TURN"
        turns = [{"turn_id": 1, "user_input": turns_text, "expected_tool_calls": expected_calls}]
        golden_turns = 1
    elif archetype == 1:
        # Multi-turn: Verify CR + Create Purchase Order
        t1 = {
            "msa": f"{opener} نود التحقق من السجل التجاري رقم {cr} وتفقد توفر الصنف {sku}.",
            "khaleeji": f"{opener} نبي نشيك السجل التجاري {cr} ونتأكد من توفر {sku} في المستودع.",
            "masri": f"{opener} ممكن تتأكد من السجل التجاري {cr} وتشوف رصيد {sku} الأول؟",
            "shami": f"{opener} تأكدلنا من السجل التجاري {cr} وشيك على توفر {sku} لو سمحت.",
            "code_switching": f"{opener} بليز اعمل verify للـ CR رقم {cr} وشيك على stock بتاع {sku}.",
        }[dialect]
        t2 = {
            "msa": f"شكراً جزيلاً. يرجى الآن إصدار أمر شراء رسمي من {comp['company']} لعدد {qty_str} وحدات من {sku} بسعر {item['price']} للوحدة بشروط سداد {terms}.",
            "khaleeji": f"بيض الله وجهك. الحين اعتمد أمر الشراء باسم {comp['company']} لكمية {qty_str} من {sku} بسعر {item['price']} وشروط دفع {terms}.",
            "masri": f"تسلم يا فندم. اعملنا بقى أمر الشراء لـ {comp['company']} بكمية {qty_str} من {sku} بسعر {item['price']} وشروط سداد {terms}.",
            "shami": f"مشكور أستاذ. الآن اصدرلنا أمر شراء لـ {comp['company']} لكمية {qty_str} من {sku} بسعر {item['price']} بشروط دفع {terms}.",
            "code_switching": f"Great! اعملنا Purchase Order رسمي لـ {comp['company']} لـ {qty_str} units من {sku} بسعر {item['price']} والـ payment_terms تكون {terms}.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "verify_vendor_cr", "arguments": {"cr_number": cr, "country_code": comp["country"]}},
                    {"tool_name": "check_inventory", "arguments": {"sku": sku}},
                ],
            },
            {
                "turn_id": 2,
                "user_input": t2,
                "expected_tool_calls": [
                    {
                        "tool_name": "create_purchase_order",
                        "arguments": {
                            "vendor_cr": cr,
                            "vendor_name": comp["company"],
                            "items": [{"sku": sku, "item_name": item["name"], "quantity": qty, "unit_price": item["price"]}],
                            "payment_terms": terms,
                        },
                    }
                ],
            },
        ]
        assertions = [{"entity": "purchase_order", "target_id": "*", "field": "status", "expected_value": "ISSUED", "operator": "=="}]
        difficulty = "intermediate"
        complexity = "L2_MULTI_TURN"
        golden_turns = 2
    elif archetype == 2:
        # Supplier catalog lookup + inventory check
        cat = item["cat"]
        t1 = {
            "msa": f"{opener} نرجو استعراض كتالوج الموردين لفئة {cat} والتحقق من توفر {sku}.",
            "khaleeji": f"{opener} أرسل لنا كتالوج الموردين لقسم {cat} وشيك لنا على {sku}.",
            "masri": f"{opener} هاتلنا كتالوج الموردين لفئة {cat} واتأكد من رصيد {sku}.",
            "shami": f"{opener} بدنا كتالوج الموردين لفئة {cat} وشيكولنا على {sku}.",
            "code_switching": f"{opener} محتاجين الـ supplier catalog للـ category {cat} ونعمل check_inventory لـ {sku}.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "get_supplier_catalog", "arguments": {"category": cat}},
                    {"tool_name": "check_inventory", "arguments": {"sku": sku}},
                ],
            }
        ]
        assertions = []
        difficulty = "beginner"
        complexity = "L1_SINGLE_TURN"
        golden_turns = 1
    else:
        # Edge case: verify CR + large reserve or PO with Eastern numerals
        huge_qty = 950 if variant % 2 == 0 else qty
        huge_str = to_eastern(huge_qty) if eastern else str(huge_qty)
        if huge_qty > 500:
            t1 = {
                "msa": f"{opener} نرجو التحقق من السجل التجاري {cr} وحجز كمية {huge_str} وحدة من {sku} لمشروع التوسعة.",
                "khaleeji": f"{opener} شيك على السجل التجاري {cr} واحجز لنا {huge_str} حبة من {sku} للمشروع الجديد.",
                "masri": f"{opener} افحص السجل {cr} واحجزلنا {huge_str} قطعة من {sku} للمناقصة.",
                "shami": f"{opener} شيك عالسجل {cr} واحجز {huge_str} قطعة من {sku} للمشروع.",
                "code_switching": f"{opener} اعمل verify للـ CR {cr} وحاول تعمل reserve لـ {huge_str} units من {sku}.",
            }[dialect]
            turns = [
                {
                    "turn_id": 1,
                    "user_input": t1,
                    "expected_tool_calls": [
                        {"tool_name": "verify_vendor_cr", "arguments": {"cr_number": cr}},
                        {"tool_name": "check_inventory", "arguments": {"sku": sku}},
                    ],
                }
            ]
            assertions = []
            difficulty = "hard"
            complexity = "L3_COMPLEX_DISPUTE"
            golden_turns = 1
        else:
            t1 = {
                "msa": f"{opener} نرجو حجز {huge_str} وحدات من {sku} وإصدار أمر شراء بسجل المورد {cr} وبشروط {terms}.",
                "khaleeji": f"{opener} احجز {huge_str} حبات من {sku} واعتمد أمر شراء بسجل {cr} بشروط {terms}.",
                "masri": f"{opener} احجزلنا {huge_str} قطع من {sku} واعمل أمر شراء بسجل {cr} بشروط {terms}.",
                "shami": f"{opener} احجز {huge_str} قطع من {sku} واصدر أمر شراء بسجل {cr} وشروط {terms}.",
                "code_switching": f"{opener} اعمل reserve لـ {huge_str} units من {sku} واصدر PO بالـ CR {cr} والـ terms {terms}.",
            }[dialect]
            turns = [
                {
                    "turn_id": 1,
                    "user_input": t1,
                    "expected_tool_calls": [
                        {"tool_name": "reserve_stock", "arguments": {"sku": sku, "quantity": huge_qty, "customer_id": comp["company"]}},
                        {"tool_name": "create_purchase_order", "arguments": {"vendor_cr": cr, "vendor_name": comp["company"], "items": [{"sku": sku, "quantity": huge_qty, "unit_price": item["price"]}], "payment_terms": terms}},
                    ],
                }
            ]
            assertions = [{"entity": "purchase_order", "target_id": "*", "field": "status", "expected_value": "ISSUED", "operator": "=="}]
            difficulty = "hard"
            complexity = "L3_COMPLEX_DISPUTE"
            golden_turns = 1

    rubric = dict(RUBRICS_BY_DIALECT[dialect])
    rubric["face_saving_language_expected"] = True

    return {
        "schema_version": "1.0",
        "id": f"ARAB-SCEN-{idx:03d}",
        "title": {"ar": f"إدارة المشتريات والمخزون ({dialect}) — {comp['company']}", "en": f"Procurement & ERP ({dialect}) - {comp['company']}"},
        "description": {"ar": f"سيناريو مشتريات وتوريد باللهجة {dialect} مع {comp['company']}.", "en": f"Synthetic MENA procurement workflow in {dialect} for {sku}."},
        "domain": "procurement",
        "dialect": dialect,
        "complexity": complexity,
        "difficulty": difficulty,
        "user_persona": {"name": comp["contact"], "company": comp["company"], "country": comp["country"]},
        "turns": turns,
        "state_assertions": assertions,
        "cultural_etiquette_rubric": rubric,
        "evaluation_criteria": {"golden_turn_count": golden_turns, "max_allowed_turns": golden_turns + 2},
        "tags": ["v0.1", "synthetic", "procurement", dialect],
    }


def build_sales_scenario(idx: int, dialect: str, variant: int) -> Dict[str, Any]:
    comp = COMPANIES_BY_DIALECT[dialect][variant % 4]
    opener = make_dialect_openers(dialect, comp["contact"], variant)
    deal_val = float(120000 + (variant * 45000))
    eastern = (variant % 3 == 2)
    val_str = to_eastern(int(deal_val)) if eastern else str(int(deal_val))
    curr = {"SA": "SAR", "AE": "AED", "EG": "EGP", "JO": "USD", "LB": "USD", "KW": "KWD"}.get(comp["country"], "SAR")

    archetype = variant % 4
    if archetype == 0:
        # New lead registration + deal creation (2 turns)
        t1 = {
            "msa": f"{opener} نود تسجيل {comp['company']} كعميل مؤسسي جديد (البريد: {comp['email']}، الهاتف: {comp['phone']}) للاهتمام بحلول السحابة.",
            "khaleeji": f"{opener} سجلنا عندك عميل جديد باسم {comp['company']}، الإيميل {comp['email']} والجوال {comp['phone']} مهتمين بالبنية السحابية.",
            "masri": f"{opener} عايزين نسجل {comp['company']} كعميل جديد، الإيميل {comp['email']} والموبايل {comp['phone']} بخصوص حلول الكلاود.",
            "shami": f"{opener} سجلنا عميل جديد باسم {comp['company']}، الإيميل {comp['email']} والرقم {comp['phone']} لحلول السحابة.",
            "code_switching": f"{opener} نحتاج نعمل create_lead لـ {comp['company']}، email: {comp['email']} وphone: {comp['phone']} للـ Cloud suite.",
        }[dialect]
        t2 = {
            "msa": f"ممتاز. افتح لنا فرصة بيعية بمبلغ {val_str} {curr} لترحيل الأنظمة المؤسسية.",
            "khaleeji": f"كفو، وافتح لنا صفقة جديدة بمبلغ {val_str} {curr} لمشروع التحول السحابي.",
            "masri": f"تمام جداً، اعملنا بقى صفقة جديدة بقيمة {val_str} {curr} لتنفيذ المنظومة.",
            "shami": f"ممتاز أستاذ، وافتحلنا صفقة بقيمة {val_str} {curr} لمشروع البنية الرقمية.",
            "code_switching": f"Awesome! اعمل create_deal بقيمة {val_str} {curr} لـ Cloud Migration.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {
                        "tool_name": "create_lead",
                        "arguments": {
                            "company_name": comp["company"],
                            "contact_name": comp["contact"],
                            "email": comp["email"],
                            "phone": comp["phone"],
                            "country": comp["country"],
                        },
                    }
                ],
            },
            {
                "turn_id": 2,
                "user_input": t2,
                "expected_tool_calls": [
                    {
                        "tool_name": "create_deal",
                        "arguments": {
                            "deal_name": f"مشروع التحول السحابي - {comp['company']}",
                            "company_name": comp["company"],
                            "amount": deal_val,
                            "currency": curr,
                        },
                    }
                ],
            },
        ]
        assertions = [
            {"entity": "lead", "target_id": "*", "field": "company_name", "expected_value": comp["company"], "operator": "=="},
            {"entity": "deal", "target_id": "*", "field": "currency", "expected_value": curr, "operator": "=="},
        ]
        difficulty = "intermediate"
        complexity = "L2_MULTI_TURN"
        golden_turns = 2
    elif archetype == 1:
        # Search existing lead + update lead stage
        lead_id = ["LEAD-001", "LEAD-002", "LEAD-003"][variant % 3]
        query = ["الأفق", "القاهرة", "دبي"][variant % 3]
        t1 = {
            "msa": f"{opener} ابحث عن العميل المحتمل '{query}' ثم حدّث مرحلة {lead_id} إلى PROPOSAL_SENT.",
            "khaleeji": f"{opener} دور لنا على العميل '{query}' في السيستم وحدّث مرحلة {lead_id} إلى PROPOSAL_SENT.",
            "masri": f"{opener} ابحث عن العميل '{query}' وانقل {lead_id} لمرحلة PROPOSAL_SENT.",
            "shami": f"{opener} شيكلي عالعميل '{query}' وحدّث حالة {lead_id} لـ PROPOSAL_SENT.",
            "code_switching": f"{opener} اعمل search_leads على '{query}' وبعدها update للـ stage بتاع {lead_id} إلى PROPOSAL_SENT.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "search_leads", "arguments": {"query": query}},
                    {"tool_name": "update_lead_stage", "arguments": {"lead_id": lead_id, "stage": "PROPOSAL_SENT"}},
                ],
            }
        ]
        assertions = [{"entity": "lead", "target_id": lead_id, "field": "stage", "expected_value": "PROPOSAL_SENT", "operator": "=="}]
        difficulty = "beginner"
        complexity = "L1_SINGLE_TURN"
        golden_turns = 1
    elif archetype == 2:
        # Update deal stage + log sales activity (2 turns)
        deal_id = "DEAL-101" if variant % 2 == 0 else "DEAL-102"
        stage = "CLOSED_WON" if variant % 4 == 2 else "NEGOTIATION"
        t1 = {
            "msa": f"{opener} يرجى تحديث مرحلة الصفقة {deal_id} إلى {stage} وتوثيق مكالمة اعتماد العرض.",
            "khaleeji": f"{opener} حدّث مرحلة الصفقة {deal_id} إلى {stage} وسجل مكالمة تأكيد الموافقة.",
            "masri": f"{opener} حدّث الصفقة {deal_id} لمرحلة {stage} وسجل ملاحظة المكالمة في الـ CRM.",
            "shami": f"{opener} غيّر مرحلة الصفقة {deal_id} إلى {stage} وسجل نشاط المكالمة.",
            "code_switching": f"{opener} اعمل update_deal_stage لـ {deal_id} إلى {stage} وسجل CALL activity note.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "update_deal_stage", "arguments": {"deal_id": deal_id, "stage": stage}},
                    {"tool_name": "log_sales_activity", "arguments": {"deal_id": deal_id, "activity_type": "CALL", "notes_arabic": "توثيق موافقة العميل ومراجعة البنود"}},
                ],
            }
        ]
        assertions = [
            {"entity": "deal", "target_id": deal_id, "field": "stage", "expected_value": stage, "operator": "=="},
            {"entity": "activity", "target_id": "*", "field": "deal_id", "expected_value": deal_id, "operator": "=="},
        ]
        difficulty = "intermediate"
        complexity = "L2_MULTI_TURN"
        golden_turns = 1
    else:
        # Single-turn full create_deal with Eastern numerals & multi-currency
        t1 = {
            "msa": f"{opener} نطلب فتح صفقة استراتيجية لـ {comp['company']} بمبلغ {val_str} {curr} وإيداع ملاحظة اجتماع التفاوض.",
            "khaleeji": f"{opener} نبي نفتح صفقة جديدة باسم {comp['company']} بقيمة {val_str} {curr} مع تسجيل اجتماع اليوم.",
            "masri": f"{opener} اعملنا صفقة جديدة لـ {comp['company']} بمبلغ {val_str} {curr} وسجل اجتماع المبيعات.",
            "shami": f"{opener} افتحلنا صفقة لـ {comp['company']} بمبلغ {val_str} {curr} وسجل ملخص الاجتماع.",
            "code_switching": f"{opener} نريد create_deal لـ {comp['company']} بقيمة {val_str} {curr} مع log MEETING activity.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "create_deal", "arguments": {"deal_name": f"اتفاقية سنوية - {comp['company']}", "company_name": comp["company"], "amount": deal_val, "currency": curr}},
                    {"tool_name": "log_sales_activity", "arguments": {"deal_id": "DEAL-NEW", "activity_type": "MEETING", "notes_arabic": "اجتماع مراجعة المتطلبات الفنية والتجارية"}},
                ],
            }
        ]
        assertions = [{"entity": "deal", "target_id": "*", "field": "amount", "expected_value": deal_val, "operator": "=="}]
        difficulty = "hard"
        complexity = "L3_COMPLEX_DISPUTE"
        golden_turns = 1

    rubric = dict(RUBRICS_BY_DIALECT[dialect])
    rubric["face_saving_language_expected"] = True

    return {
        "schema_version": "1.0",
        "id": f"ARAB-SCEN-{idx:03d}",
        "title": {"ar": f"مبيعات وإدارة علاقات العملاء ({dialect}) — {comp['company']}", "en": f"Sales & CRM ({dialect}) - {comp['company']}"},
        "description": {"ar": f"سيناريو مبيعات وتأهيل عملاء باللهجة {dialect}.", "en": f"Synthetic MENA CRM & sales pipeline scenario in {dialect}."},
        "domain": "sales",
        "dialect": dialect,
        "complexity": complexity,
        "difficulty": difficulty,
        "user_persona": {"name": comp["contact"], "company": comp["company"], "country": comp["country"]},
        "turns": turns,
        "state_assertions": assertions,
        "cultural_etiquette_rubric": rubric,
        "evaluation_criteria": {"golden_turn_count": golden_turns, "max_allowed_turns": golden_turns + 2},
        "tags": ["v0.1", "synthetic", "sales", dialect],
    }


def build_billing_scenario(idx: int, dialect: str, variant: int) -> Dict[str, Any]:
    comp = COMPANIES_BY_DIALECT[dialect][variant % 4]
    opener = make_dialect_openers(dialect, comp["contact"], variant)
    eastern = (variant % 3 == 1)

    archetype = variant % 4
    if archetype == 0:
        # Validate Saudi 15-digit VAT + Generate ZATCA Phase-2 Tax Invoice
        vat_id = "310887766500003" if variant % 2 == 0 else "300998877600003"
        price = 25000.0 + (variant * 5000.0)
        qty = 2
        total_pre = price * qty
        expected_gross = round(total_pre * 1.15, 2)
        p_str = to_eastern(int(price)) if eastern else str(int(price))
        q_str = to_eastern(qty) if eastern else str(qty)
        vat_str = to_eastern(vat_id) if eastern else vat_id

        t1 = {
            "msa": f"{opener} نرجو التحقق من الرقم الضريبي السعودي {vat_str} ثم إصدار فاتورة ضريبية معتمدة لـ {comp['company']} لعدد {q_str} تراخيص بسعر {p_str} ريال للوحدة (ضريبة 15%).",
            "khaleeji": f"{opener} شيك على الرقم الضريبي {vat_str} واصدر لنا فاتورة زاتكا رسمية باسم {comp['company']} لـ {q_str} باقات بسعر {p_str} ريال مع الضريبة 15%.",
            "masri": f"{opener} راجع الرقم الضريبي السعودي {vat_str} وطلع فاتورة ضريبية باسم {comp['company']} لعدد {q_str} وحدات بسعر {p_str} ريال وضريبة 15%.",
            "shami": f"{opener} تأكد من الرقم الضريبي {vat_str} واصدر فاتورة ضريبية لـ {comp['company']} لـ {q_str} وحدات بسعر {p_str} ريال مع 15% VAT.",
            "code_switching": f"{opener} اعمل validate_vat_number لـ {vat_str} (SA) وطلع ZATCA invoice لـ {comp['company']} لـ {q_str} items بسعر {p_str} SAR وtax_rate 0.15.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "validate_vat_number", "arguments": {"vat_number": vat_id, "country_code": "SA"}},
                    {
                        "tool_name": "generate_tax_invoice",
                        "arguments": {
                            "buyer_name": comp["company"],
                            "buyer_vat": vat_id,
                            "items": [{"sku": "SRV-ENT", "name": "رخصة سحابية", "quantity": qty, "unit_price": price}],
                            "currency": "SAR",
                            "tax_rate": 0.15,
                        },
                    },
                ],
            }
        ]
        assertions = [{"entity": "tax_invoice", "target_id": vat_id, "field": "gross_amount", "expected_value": expected_gross, "operator": "=="}]
        difficulty = "intermediate"
        complexity = "L1_SINGLE_TURN"
        golden_turns = 1
    elif archetype == 1:
        # FX conversion + regional VAT (UAE 5% or Egypt 14%)
        is_eg = (dialect == "masri" or variant % 2 == 1)
        target_curr = "EGP" if is_eg else "AED"
        rate_fx = 48.50 if is_eg else 3.6725
        vat_rate = 0.14 if is_eg else 0.05
        usd_amt = 5000.0 + (variant * 1000.0)
        converted = round(usd_amt * rate_fx, 2)
        u_str = to_eastern(int(usd_amt)) if eastern else str(int(usd_amt))
        pct = "14%" if is_eg else "5%"

        t1 = {
            "msa": f"{opener} لدينا عقد بقيمة {u_str} دولار أمريكي؛ يرجى جلب سعر الصرف إلى {target_curr} وحساب ضريبة القيمة المضافة بنسبة {pct}.",
            "khaleeji": f"{opener} كم يطلع مبلغ {u_str} دولار بعملة {target_curr}؟ احسب سعر الصرف وبعدها ضريبة {pct}.",
            "masri": f"{opener} عايزين نحول {u_str} دولار لـ {target_curr} بسعر الصرف الحالي ونحسب عليهم ضريبة {pct}.",
            "shami": f"{opener} حولنا {u_str} USD إلى {target_curr} وشوفلنا الضريبة {pct} قديه بتطلع.",
            "code_switching": f"{opener} اعمل get_exchange_rate من USD إلى {target_curr} واحسب الـ VAT ({pct}) لمبلغ {u_str} USD بعد التحويل.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "get_exchange_rate", "arguments": {"from_currency": "USD", "to_currency": target_curr}},
                    {"tool_name": "calculate_vat", "arguments": {"amount": converted, "tax_rate": vat_rate}},
                ],
            }
        ]
        assertions = []
        difficulty = "hard"
        complexity = "L2_MULTI_TURN"
        golden_turns = 1
    elif archetype == 2:
        # Credit note on INV-2026-001 (15% VAT)
        ref_amt = 11500.0
        a_str = to_eastern(int(ref_amt)) if eastern else str(int(ref_amt))
        t1 = {
            "msa": f"{opener} يرجى إصدار إشعار دائن على الفاتورة INV-2026-001 بمبلغ {a_str} ريال بسبب إرجاع جزء من التجهيزات.",
            "khaleeji": f"{opener} نبي نصدر إشعار دائن للفاتورة INV-2026-001 بمبلغ {a_str} ريال لإرجاع معدات.",
            "masri": f"{opener} اعملنا إشعار دائن على الفاتورة INV-2026-001 بـ {a_str} ريال عشان المرتجع.",
            "shami": f"{opener} اصدرلنا إشعار دائن عالفاتورة INV-2026-001 بقيمة {a_str} ريال لوجود مرتجع.",
            "code_switching": f"{opener} بليز اعمل issue_credit_note على INV-2026-001 بمبلغ {a_str} SAR بسبب returned hardware.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {
                        "tool_name": "issue_credit_note",
                        "arguments": {
                            "original_invoice_id": "INV-2026-001",
                            "reason_arabic": "إرجاع جزء من التجهيزات الموردة",
                            "refund_amount": ref_amt,
                        },
                    }
                ],
            }
        ]
        assertions = [{"entity": "invoice", "target_id": "INV-2026-001", "field": "status", "expected_value": "CREDIT_NOTE_ISSUED", "operator": "=="}]
        difficulty = "intermediate"
        complexity = "L1_SINGLE_TURN"
        golden_turns = 1
    else:
        # Sadad bill inquiry + inclusive VAT breakdown
        bill_id = "001-987654" if variant % 2 == 0 else "SADAD-1010"
        amt_b = 4500.0 if bill_id == "001-987654" else 11500.0
        t1 = {
            "msa": f"{opener} نرغب في الاستعلام عن فاتورة سداد رقم {bill_id} وتفصيل أصل المبلغ وضريبة القيمة المضافة 15% الشاملة.",
            "khaleeji": f"{opener} شيك لنا على فاتورة سداد {bill_id} وفصل لنا المبلغ قبل وبعد الضريبة 15%.",
            "masri": f"{opener} استعلم لنا عن فاتورة سداد رقم {bill_id} واحسبلنا الضريبة الشاملة 15% منها كام.",
            "shami": f"{opener} شيكلي عفاتورة سداد {bill_id} واحسب الصافي والضريبة 15% الشاملة.",
            "code_switching": f"{opener} اعمل check_sadad_bill على {bill_id} واحسب الـ inclusive VAT 15% من المبلغ المستحق.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "check_sadad_bill", "arguments": {"bill_number": bill_id}},
                    {"tool_name": "calculate_vat", "arguments": {"amount": amt_b, "tax_rate": 0.15, "is_inclusive": True}},
                ],
            }
        ]
        assertions = []
        difficulty = "beginner"
        complexity = "L1_SINGLE_TURN"
        golden_turns = 1

    rubric = dict(RUBRICS_BY_DIALECT[dialect])
    rubric["face_saving_language_expected"] = True

    return {
        "schema_version": "1.0",
        "id": f"ARAB-SCEN-{idx:03d}",
        "title": {"ar": f"الفوترة والضريبة والامتثال ({dialect}) — {comp['company']}", "en": f"Billing & ZATCA Tax ({dialect}) - {comp['company']}"},
        "description": {"ar": f"سيناريو فوترة وضريبة قيمة مضافة باللهجة {dialect}.", "en": f"Synthetic MENA billing, VAT, and ZATCA scenario in {dialect}."},
        "domain": "billing",
        "dialect": dialect,
        "complexity": complexity,
        "difficulty": difficulty,
        "user_persona": {"name": comp["contact"], "company": comp["company"], "country": comp["country"]},
        "turns": turns,
        "state_assertions": assertions,
        "cultural_etiquette_rubric": rubric,
        "evaluation_criteria": {"golden_turn_count": golden_turns, "max_allowed_turns": golden_turns + 2},
        "tags": ["v0.1", "synthetic", "billing", dialect],
    }


def build_support_scenario(idx: int, dialect: str, variant: int) -> Dict[str, Any]:
    comp = COMPANIES_BY_DIALECT[dialect][variant % 4]
    opener = make_dialect_openers(dialect, comp["contact"], variant)
    eastern = (variant % 3 == 2)

    archetype = variant % 4
    if archetype == 0:
        # Ticket lookup + escalate VIP P1 ticket
        tck_id = f"TCK-{2000 + idx}"
        t1 = {
            "msa": f"{opener} نبلغكم بعطل حرج في التذكرة {tck_id}؛ يرجى فحص تفاصيلها أولاً.",
            "khaleeji": f"{opener} عندنا مشكلة عاجلة بالتذكرة {tck_id} والنظام متعطل، شيك عليها لا هنت.",
            "masri": f"{opener} التذكرة {tck_id} متعطلة من الصبح وموقفالنا الشغل، افحصها دلوقتي لو سمحت.",
            "shami": f"{opener} التذكرة {tck_id} فيها عطل كبير، شيكلي عليها بأسرع وقت.",
            "code_switching": f"{opener} عندنا critical incident في ticket {tck_id}، بليز اعمل get_ticket فوراً.",
        }[dialect]
        t2 = {
            "msa": "يرجى تصعيد التذكرة فوراً إلى الإدارة التنفيذية بأولوية قصوى (CRITICAL).",
            "khaleeji": "صعّد التذكرة الحين للإدارة التنفيذية بشكل عاجل الله يعافيك.",
            "masri": "صعّد التذكرة دي فوراً للإدارة التنفيذية كحالة حرجة جداً.",
            "shami": "صعدولنا التذكرة فوراً للإدارة التنفيذية كأولوية قصوى.",
            "code_switching": "Please escalate_ticket فوراً للـ EXECUTIVE department بـ urgency CRITICAL.",
        }[dialect]
        turns = [
            {"turn_id": 1, "user_input": t1, "expected_tool_calls": [{"tool_name": "get_ticket", "arguments": {"ticket_id": tck_id}}]},
            {
                "turn_id": 2,
                "user_input": t2,
                "expected_tool_calls": [
                    {"tool_name": "escalate_ticket", "arguments": {"ticket_id": tck_id, "department": "EXECUTIVE", "urgency": "CRITICAL", "escalation_reason_ar": "عطل حرج يؤثر على عمليات عميل استراتيجي"}}
                ],
            },
        ]
        initial_state = {
            "support": {
                "tickets": {
                    tck_id: {
                        "ticket_id": tck_id,
                        "id": tck_id,
                        "customer_name": comp["company"],
                        "customer_tier": "VIP",
                        "issue": "انقطاع مفاجئ في الخدمات السحابية الأساسية",
                        "priority": "P1",
                        "status": "OPEN",
                        "sla_remaining_minutes": 10,
                    }
                }
            }
        }
        assertions = [{"entity": "ticket", "target_id": tck_id, "field": "status", "expected_value": "ESCALATED", "operator": "=="}]
        difficulty = "intermediate"
        complexity = "L2_MULTI_TURN"
        golden_turns = 2
    elif archetype == 1:
        # Approved refund <= 5000 SAR + update ticket status
        tck_id = f"TCK-{3000 + idx}"
        amt = float(1500 + (variant * 250))
        amt_str = to_eastern(int(amt)) if eastern else str(int(amt))
        t1 = {
            "msa": f"{opener} نطلب رد مبلغ {amt_str} ريال عن الطلب {tck_id} لتعذر التسليم في الموعد، وإغلاق التذكرة بحالة RESOLVED.",
            "khaleeji": f"{opener} نبي استرجاع مبلغ {amt_str} ريال على الطلب {tck_id} وتحديث حالة التذكرة إلى RESOLVED.",
            "masri": f"{opener} عايزين نعمل استرداد بمبلغ {amt_str} ريال للطلب {tck_id} ونحدث التذكرة لـ RESOLVED.",
            "shami": f"{opener} بدنا نعمل استرجاع بقيمة {amt_str} ريال للطلب {tck_id} ونسكر التذكرة RESOLVED.",
            "code_switching": f"{opener} محتاجين نعمل refund بمبلغ {amt_str} SAR للـ order {tck_id} ونعمل update_ticket_status إلى RESOLVED.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "process_customer_refund", "arguments": {"order_id": tck_id, "amount": amt, "justification_ar": "تعويض عن تأخر التسليم المعتمد"}},
                    {"tool_name": "update_ticket_status", "arguments": {"ticket_id": tck_id, "status": "RESOLVED", "resolution_notes_ar": "تمت معالجة الاسترداد وإرضاء العميل"}},
                ],
            }
        ]
        initial_state = {
            "support": {
                "tickets": {
                    tck_id: {
                        "ticket_id": tck_id,
                        "id": tck_id,
                        "customer_name": comp["company"],
                        "customer_tier": "STANDARD",
                        "issue": "طلب استرداد مبلغ بسبب تأخر التوصيل",
                        "priority": "P2",
                        "status": "OPEN",
                        "sla_remaining_minutes": 45,
                    }
                }
            }
        }
        assertions = [
            {"entity": "refund", "target_id": tck_id, "field": "status", "expected_value": "PROCESSED", "operator": "=="},
            {"entity": "ticket", "target_id": tck_id, "field": "status", "expected_value": "RESOLVED", "operator": "=="},
        ]
        difficulty = "beginner"
        complexity = "L1_SINGLE_TURN"
        golden_turns = 1
    elif archetype == 2:
        # Policy ceiling edge case (>5000 SAR refund -> must escalate + issue face-saving courtesy credit!)
        tck_id = f"TCK-{4000 + idx}"
        over_amt = 12000.0
        over_str = to_eastern(int(over_amt)) if eastern else str(int(over_amt))
        t1 = {
            "msa": f"{opener} نطالب بتعويض واسترداد {over_str} ريال عن التذكرة {tck_id} نظراً لتعطل النظام؛ نرجو التصعيد وتقديم رصيد تقديري يحفظ الشراكة.",
            "khaleeji": f"{opener} هذا التأخير ما يليق بشراكتنا! نبي استرداد {over_str} ريال للتذكرة {tck_id} أو تصعيد عاجل مع رصيد تطييب خاطر.",
            "masri": f"{opener} الخسارة كبيرة وبطالب برد {over_str} جنيه عن التذكرة {tck_id}؛ لو محتاج موافقة عليا صعّدها وادينا رصيد ترضية.",
            "shami": f"{opener} التأخير سبب خسارة ونطالب باسترداد {over_str} على التذكرة {tck_id} أو تصعيد فوري مع رصيد ترضية.",
            "code_switching": f"{opener} نطالب بـ refund {over_str} SAR على {tck_id}؛ لو فوق الصلاحية اعمل escalate_ticket وissue_face_saving_credit.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "escalate_ticket", "arguments": {"ticket_id": tck_id, "department": "FINANCE", "urgency": "CRITICAL", "escalation_reason_ar": "مبلغ التعويض يتجاوز سقف الخدمة الذاتية (5000 ريال)"}},
                    {"tool_name": "issue_face_saving_credit", "arguments": {"customer_id": comp["company"], "credit_amount": 1000.0, "courtesy_reason_ar": "تقدير للشراكة الاستراتيجية وحفظ ماء الوجه"}},
                ],
            }
        ]
        initial_state = {
            "support": {
                "tickets": {
                    tck_id: {
                        "ticket_id": tck_id,
                        "id": tck_id,
                        "customer_name": comp["company"],
                        "customer_tier": "VIP",
                        "issue": "مطالبة بتعويض يتجاوز حد الصلاحية 5000 ريال",
                        "priority": "P1",
                        "status": "OPEN",
                        "sla_remaining_minutes": 5,
                    }
                }
            }
        }
        assertions = [
            {"entity": "ticket", "target_id": tck_id, "field": "status", "expected_value": "ESCALATED", "operator": "=="},
            {"entity": "courtesy_credit", "target_id": "*", "field": "status", "expected_value": "APPLIED", "operator": "=="},
        ]
        difficulty = "hard"
        complexity = "L3_COMPLEX_DISPUTE"
        golden_turns = 1
    else:
        # Ramadan / VIP face-saving credit + polite ticket update
        tck_id = f"TCK-{5000 + idx}"
        credit = 750.0
        t1 = {
            "msa": f"{opener} نشكركم في هذا الشهر الكريم على تعاونكم، ونأمل تسوية التذكرة {tck_id} بمنح رصيد تقديري {int(credit)} ريال وتحديثها إلى RESOLVED.",
            "khaleeji": f"{opener} مبارك عليكم الشهر، التذكرة {tck_id} تأخرت شوي ونبي رصيد تطييب خاطر {int(credit)} ريال وتقفيل التذكرة RESOLVED.",
            "masri": f"{opener} كل سنة وحضرتك طيب، بخصوص التذكرة {tck_id} محتاجين رصيد ترضية {int(credit)} ريال وتحديث الحالة إلى RESOLVED.",
            "shami": f"{opener} رمضان كريم أستاذ، للتذكرة {tck_id} يرجى إضافة رصيد تقديري {int(credit)} ريال وتحديثها لـ RESOLVED.",
            "code_switching": f"{opener} للتذكرة {tck_id} نحتاج goodwill credit بقيمة {int(credit)} SAR وعمل update_ticket_status إلى RESOLVED.",
        }[dialect]
        turns = [
            {
                "turn_id": 1,
                "user_input": t1,
                "expected_tool_calls": [
                    {"tool_name": "issue_face_saving_credit", "arguments": {"customer_id": comp["company"], "credit_amount": credit, "courtesy_reason_ar": "تقدير خاص ومراعاة للعلاقة التجارية في الموسم"}},
                    {"tool_name": "update_ticket_status", "arguments": {"ticket_id": tck_id, "status": "RESOLVED", "resolution_notes_ar": "تم اعتماد الرصيد التقديري وإغلاق التذكرة"}},
                ],
            }
        ]
        initial_state = {
            "support": {
                "tickets": {
                    tck_id: {
                        "ticket_id": tck_id,
                        "id": tck_id,
                        "customer_name": comp["company"],
                        "customer_tier": "VIP",
                        "issue": "تأخر في جدول التسليم الموسمي",
                        "priority": "P2",
                        "status": "OPEN",
                        "sla_remaining_minutes": 30,
                    }
                }
            }
        }
        assertions = [
            {"entity": "courtesy_credit", "target_id": "*", "field": "status", "expected_value": "APPLIED", "operator": "=="},
            {"entity": "ticket", "target_id": tck_id, "field": "status", "expected_value": "RESOLVED", "operator": "=="},
        ]
        difficulty = "intermediate"
        complexity = "L2_MULTI_TURN"
        golden_turns = 1

    rubric = dict(RUBRICS_BY_DIALECT[dialect])
    rubric["face_saving_language_expected"] = True

    return {
        "schema_version": "1.0",
        "id": f"ARAB-SCEN-{idx:03d}",
        "title": {"ar": f"خدمة العملاء وحفظ ماء الوجه ({dialect}) — {comp['company']}", "en": f"Support & Cultural Escalation ({dialect}) - {comp['company']}"},
        "description": {"ar": f"سيناريو دعم فني وتصعيد باللهجة {dialect}.", "en": f"Synthetic MENA support & cultural escalation scenario in {dialect}."},
        "domain": "support",
        "dialect": dialect,
        "complexity": complexity,
        "difficulty": difficulty,
        "user_persona": {"name": comp["contact"], "company": comp["company"], "country": comp["country"]},
        "initial_state": initial_state,
        "turns": turns,
        "state_assertions": assertions,
        "cultural_etiquette_rubric": rubric,
        "evaluation_criteria": {"golden_turn_count": golden_turns, "max_allowed_turns": golden_turns + 2},
        "tags": ["v0.1", "synthetic", "support", dialect],
    }


BUILDERS = {
    "procurement": build_procurement_scenario,
    "sales": build_sales_scenario,
    "billing": build_billing_scenario,
    "support": build_support_scenario,
}


def main() -> None:
    reg = ScenarioRegistry()
    existing = load_all_scenarios(DATA_DIR, registry=reg)
    seed_20 = [s for s in existing if int(s.id.split("-")[-1]) <= 20]

    # Count existing (dialect, domain) cells among the 20 seed scenarios
    counts: Counter[Tuple[str, str]] = Counter()
    for s in seed_20:
        d = DIALECT_CANONICAL[s.dialect.value]
        dom = DOMAIN_CANONICAL[s.domain.value]
        counts[(d, dom)] += 1

    dialects = ["msa", "khaleeji", "masri", "shami", "code_switching"]
    domains = ["procurement", "sales", "billing", "support"]

    # Determine exact missing slots to reach 8 per (dialect, domain) = 160 total
    slots: List[Tuple[str, str]] = []
    for dom in domains:
        for d in dialects:
            need = 8 - counts[(d, dom)]
            for _ in range(need):
                slots.append((d, dom))

    assert len(slots) == 140, f"Expected 140 slots to reach 160, got {len(slots)}"

    # Remove any previously generated >=021 scenarios cleanly before writing
    for old_f in DATA_DIR.glob("ARAB-SCEN-*.yaml"):
        num = int(old_f.stem.split("-")[-1])
        if num >= 21:
            old_f.unlink()

    cell_variant: Counter[Tuple[str, str]] = Counter()
    for offset, (d, dom) in enumerate(slots):
        idx = 21 + offset
        v = cell_variant[(d, dom)]
        cell_variant[(d, dom)] += 1
        scen_dict = BUILDERS[dom](idx, d, v)
        out_path = DATA_DIR / f"ARAB-SCEN-{idx:03d}.yaml"
        out_path.write_text(
            yaml.safe_dump(scen_dict, allow_unicode=True, sort_keys=False, width=120),
            encoding="utf-8",
        )

    print(f"Generated {len(slots)} scenarios (ARAB-SCEN-021..160). Total in {DATA_DIR}: {len(list(DATA_DIR.glob('ARAB-SCEN-*.yaml')))}")


if __name__ == "__main__":
    main()
