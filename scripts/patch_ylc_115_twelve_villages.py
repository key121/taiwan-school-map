"""補雲林 115 學年度學區表中 12 個同名、但可由表格分區定位的村里。

依據：raw/10009/ylc_115_zoning_20260128.pdf，國中第 1–5 頁、國小第 7–19 頁。
國小表以 1=斗六、2=古坑、4=斗南、7=虎尾、16=北港、18=四湖、
19=口湖的編號分區辨識鄉鎮；國中以校名及同列的鄉鎮專名交叉辨識。
本腳本只補這 12 里，已存在的規則不改。若來源版本改變須重新人工核對。
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZONES = ROOT / "beta/data/c/10009/zones.json"
VILLAGES = ROOT / "data/c/10009/villages.json"
REGISTRY = ROOT / "beta/data/registry.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def seg(start, end, schools, source):
    return {"a": start, "b": end, "s": schools, "t": [source]}


v = {f["properties"]["t"] + "|" + f["properties"]["v"]: f["properties"]["L"]
     for f in load(VILLAGES)["features"] if f["properties"].get("v")}
z = load(ZONES)
r = load(REGISTRY)
schools = {s["id"] for s in load(ROOT / "data/c/10009/schools.json")}

# 來源文字保留學校及村里名，供查詢結果回看。公舘里在表中寫作「公館里」。
rules = {
    "斗六市|中和里": ([(1, 20, ["094601e"], "國小表 1-1 鎮西國小：中和里")], [(1, 20, ["094516j"], "國中表 2 雲林國中：中和里")]),
    "古坑鄉|新庄村": ([(1, 17, ["094624e"], "國小表 2-12 新光國小：新庄村")], [(1, 17, ["094527j"], "國中表 7 東和國中：新庄村")]),
    "古坑鄉|湳仔村": ([(1, 10, ["094612e"], "國小表 2-1 古坑國中小國小部：湳仔村")], [(1, 10, ["094512j"], "國中表 4 古坑國中小國中部：湳仔村")]),
    "古坑鄉|麻園村": ([(1, 10, ["094614e"], "國小表 2-3 永光國小：麻園村")], [(1, 10, ["094512j"], "國中表 4 古坑國中小國中部：麻園村")]),
    "斗南鎮|東仁里": ([(1, 17, ["094631e"], "國小表 4-1 斗南國小：東仁里")], [(1, 17, ["094301j"], "國中表 9 斗南高中國中部：東仁里")]),
    "斗南鎮|大同里": ([(1, 22, ["094631e"], "國小表 4-1 斗南國小：大同里")], [(1, 22, ["094301j", "094502j"], "國中表 9、10：大同里為斗南高中國中部、東明國中自由學區")]),
    "虎尾鎮|東仁里": ([(1, 31, ["094648e"], "國小表 7-1 虎尾國小：東仁里")], [(1, 31, ["094517j", "094543j"], "國中表 17、18：東仁里為虎尾國中、東仁國中自由學區")]),
    "北港鎮|中和里": ([(1, 10, ["094707e"], "國小表 16-1 南陽國小：中和里")], [(1, 10, ["094520j"], "國中表 25 北港國中：中和里")]),
    "北港鎮|公舘里": ([(1, 12, ["094708e"], "國小表 16-2 北辰國小：公館里（圖資作公舘里）")], [(1, 12, ["094520j"], "國中表 25 北港國中：公館里（圖資作公舘里）")]),
    "北港鎮|大同里": ([(1, 11, ["094707e"], "國小表 16-1 南陽國小：大同里 1–11 鄰"), (12, 17, ["094708e"], "國小表 16-2 北辰國小：大同里 12–17 鄰")], [(1, 11, ["094520j"], "國中表 25 北港國中：大同里 1–11 鄰"), (12, 17, ["094521j"], "國中表 26 建國國中：大同里 12–17 鄰")]),
    "四湖鄉|新庄村": ([(1, 4, ["094725e"], "國小表 18-2 東光國小：新庄村 1–4 鄰"), (5, 8, ["094724e"], "國小表 18-1 四湖國小：新庄村 5–8 鄰")], [(1, 8, ["094505j"], "國中表 28 四湖國中：新庄村")]),
    "口湖鄉|崙東村": ([(1, 18, ["094738e"], "國小表 19-4 下崙國小：崙東村")], [(1, 18, ["094523j"], "國中表 30 口湖國中：崙東村")]),
}

assert len(rules) == 12
assert set(rules) == set(z["meta"]["check"]["unlisted_same_name_no_town"])
assert all(key in v and key not in z["v"] for key in rules)
for key, (el, jr) in rules.items():
    count = v[key]
    for parts in (el, jr):
        covered = []
        for a, b, ids, _ in parts:
            assert all(s in schools for s in ids), (key, ids)
            covered.extend(range(a, b + 1))
        assert sorted(covered) == list(range(1, count + 1)), (key, count, covered)
    z["v"][key] = {"e": [seg(*x) for x in el], "j": [seg(*x) for x in jr]}

meta = z["meta"]
meta["notes"] = [n for n in meta["notes"] if "等12里" not in n]
meta["notes"].append("2026-12-17 依同一份 115 學年度表的學校分區及相鄰村里，再辨識並補入 12 個同名村里；公舘里對照表中文字公館里。14 里國小原有缺口未更動。")
meta["check"]["previously_unlisted_same_name_no_town"] = meta["check"].pop("unlisted_same_name_no_town")
meta["check"]["village_keys"] = "zones.json 392 鍵 = villages.json 392 鍵；原先 12 個同名村里已逐筆補入"
meta["check"]["checked"] = "2026-12-17"
meta["check"]["scope"] += "；2026-12-17 補同名村里 12 里並驗證國小、國中鄰別皆全覆蓋"

county = next(c for c in r["counties"] if c["code"] == "10009")
assert county["zoneVillages"] == 380
county["zoneVillages"] = 392
county["updated"] = "2026-12-17"
county["warning"] = "西螺鎮中和里、二崙鄉崙東村、古坑鄉樟湖村等14里國小未能確定；其他原有條件式或部分鄰別缺口仍在。請依官方公告或洽雲林縣政府教育處。"

assert set(z["v"]) == set(v)
save(ZONES, z)
save(REGISTRY, r)
print("雲林 12 里已補；392/392 里有學區資料。原有 14 里國小缺口仍保留。")

