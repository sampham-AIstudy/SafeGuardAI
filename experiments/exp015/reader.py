"""EXP-015 reader: from message text to the fields EXP-014 needs, with source, version and evidence for each field.

A small local rule reader (regular expressions over a folded copy of the text; standard library only). It is meant to
be audited line by line, not to be good at language. What it does, per message version:

  1. split the text into clauses (. ; ! ? newline, never inside a number) and find mentions: codes `AB-1234`, amounts
     (`500.000đ`, `500k`, `500 nghìn`, `nửa triệu`, `năm trăm nghìn`), dates `dd/mm/yyyy`, counterparties (`bên NB`)
  2. give each mention a role from the nearest cue word before it in its clause (after it only when there is none):
     a code is a destination (`tài khoản`, `STK`, `chuyển vào` ...), the payer's account (`từ TK ...`, ignored), an item
     key (`hóa đơn`, `HĐ`, `nội dung CK` ...) or another reference (`mã giao dịch`, ignored); with no cue its role is
     unknown. A date is the document date or a due date (`hạn`, ignored). Codes are never classified by their
     shape (all dev codes share one shape, `KX-nnnn`).
  3. mark negated mentions (`không phải X`, `X chứ không phải Y`, `ghi nhầm X`, `X đã đóng`) and corrections
     (`mà là Y`, `đúng là Y`, `sửa thành Y`); negated mentions are dropped
  4. decide the kind of the message (request, confirmation, coverage list, retraction) from cue words
  5. resolve every field to one status:
        doc_duoc       one value (or, for a confirmation, the list of destinations), with the rule that chose it
        chua_biet      the text names no value: EXP-014 gets null (an unknown observation), never a guess
        mau_thuan      two or more values and no correction choosing one
        khong_ro_vai   a code (or date) whose role the text does not give
        ngoai_pham_vi  a statement the EXP-014 contract cannot hold (validity limits, only-negative statements)
     Unknown is not conflict: an unknown observation enters EXP-014 as null; a conflict, an unclear role, an
     out-of-scope statement, an unknown kind or a missing destination closes the gate (`cong`) of that version.

The harness never lets EXP-014 see a gated version: every query at or after its time is withheld with a check that
names it. The reader gets message texts and platform fields only (`package.reader_input`): no ledger, no query, no label.
"""

import re

from experiments.exp015.package import CODE, date_to_tick, fold
from datetime import date

CLAUSE = re.compile(r"[;!?\n]|(?<!\d)\.|\.(?!\d)")
AMOUNT_PATTERNS = (
    (re.compile(r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+)\s*(?:d|dong|vnd)\b"), lambda m: _thousands(m.group(1))),
    (re.compile(r"(?<![\d.,])(\d+)\s*(?:k|nghin|ngan)\b"), lambda m: int(m.group(1))),
    (re.compile(r"(?<![\d.,])(\d+)(?:[.,](\d))?\s*(?:tr|trieu)\b"),
     lambda m: int(m.group(1)) * 1000 + (int(m.group(2)) * 100 if m.group(2) else 0)),
    (re.compile(r"\bnua trieu\b"), lambda m: 500),
    (re.compile(r"\b(mot|hai|ba|bon|nam|sau|bay|tam|chin) tram (?:nghin|ngan)\b"),
     lambda m: 100 * ("mot hai ba bon nam sau bay tam chin".split().index(m.group(1)) + 1)),
)
DATE = re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)")
BEN = re.compile(r"\b(?:ben|don vi|cong ty|nha cung cap|nguoi ban|cua)\s+([a-z]{2,4})\b(?!-)")
RANGE = re.compile(r"\b(?:tu|trong khoang)\s+(?:ngay\s+)?(D)\s*(den het|den truoc|den|toi|-|–)\s*(?:ngay\s+)?(D)")

# role cues for codes (searched in the folded text between the previous mention and this one; the last cue wins)
DEST_CUES = re.compile(r"\b(tai khoan|tk|stk|so tk|so tai khoan|chuyen vao|chuyen den|chuyen toi|chuyen sang|vao|sang|"
                       r"nhan qua|nhan tien qua|thu huong)\b")
REF_CUES = re.compile(r"\b(hoa don|hd|ma khoan|(?<!chuyen )(?<!tai )khoan|noi dung(?: ck| chuyen khoan)?|don hang|ma hd|gom|"
                      r"bao gom|chung tu)\b")
OTHER_CUES = re.compile(r"\b(ma giao dich|ma gd|so tham chieu|ma van don|so hop dong)\b")
PAYER_BEFORE = re.compile(r"\btu\s+(?:(?:tai khoan|tk|stk|so tk|so tai khoan)\s*)?:?\s*$")
POST_DEST = re.compile(r"^\W*(?:la\s+)?(?:tai khoan|stk|so tai khoan)\b")
POST_REF = re.compile(r"^\W*(?:la\s+)?(?:ma\s+)?(?:hoa don|hd|khoan)\b")
CONJ_ONLY = re.compile(r"^[\s,/]*(?:hoac|va|hay|hoac la)?[\s,/]*$")
# "X chứ không phải Y", "không phải X mà là Y": Y takes X's role (its polarity comes from NEG_BEFORE / CORRECT_BEFORE)
ROLE_LINK = re.compile(r"^[\s,/]*(?:hoac|va|hay|hoac la|chu khong phai|chu khong|khong phai|ma la|ma|thay vi)?[\s,/]*$")
NEG_BEFORE = re.compile(r"\b(khong phai|khong con|khong chuyen|khong nhan|dung chuyen|ghi nham|nham|sai|thay vi|"
                        r"khong dung)\b")
CORRECT_BEFORE = re.compile(r"\b(ma la|dung la|chinh xac la|sua thanh|sua lai la|doi thanh)\b")
NEG_AFTER = re.compile(r"^\W*(?:da dong|khong con (?:dung|su dung|hoat dong)|khong phai (?:la )?(?:tai khoan|stk|tk|cua)|"
                       r"bi khoa|la ghi nham|ghi nham|da huy)\b")
DUE_CUES = re.compile(r"\b(han|han chot|han thanh toan|truoc ngay|cham nhat)\b")
DOC_DATE_CUES = re.compile(r"\b(ngay|lap ngay|ngay hoa don|ngay chung tu)\b")
OTHER_AMOUNT = re.compile(r"\b(phi|phu phi|tien coc)\b")

RETRACT = re.compile(r"\b(rut lai|thu hoi|huy bo|huy) (?:cac |toan bo )?(xac nhan|thong bao|bang ke)")
RETRACT_NEG = re.compile(r"\bkhong (rut lai|thu hoi|huy)\b")
COVERAGE = re.compile(r"\b(bang ke|toan bo|tat ca cac hoa don|tat ca hoa don|day du cac hoa don)\b")
REQUEST = re.compile(r"\b(vui long|giup|de nghi|nho chuyen|hay chuyen|xin chuyen|can chuyen|thanh toan giup|nhe|nha)\b")
CONFIRM = re.compile(r"\b(xac nhan|chi nhan|nhan qua|co the nhan|nhan tien qua|danh sach tai khoan)\b")
EXHAUSTIVE = re.compile(r"\b(duy nhat|chi nhan|chi dung|chi co|day du|tat ca tai khoan|ngoai ra khong|chi qua)\b")
NOT_EXHAUSTIVE = re.compile(r"\b(co the|mot trong|trong so|cung nhan|ngoai ra con)\b")
VALIDITY = re.compile(r"\b(hieu luc|ap dung (?:den|tu|trong|toi)|het han|chi ap dung|tam thoi)\b")

LINK_NOT_SAME = re.compile(r"\bkhong (?:phai )?(?:la )?cung (?:mot )?(?:khoan|hoa don|chung tu)")
LINK_NOT_DIFF = re.compile(r"\bkhong (?:phai )?(?:la )?(?:hai )?(?:khoan|hoa don) khac")
LINK_SAME = re.compile(r"\b(cung (?:mot )?(?:khoan|hoa don)|la mot (?:khoan|hoa don)|chung mot (?:khoan|hoa don))")
LINK_DIFF = re.compile(r"\b((?:hai )?(?:khoan|hoa don) khac nhau|khac (?:khoan|hoa don)|rieng biet)")


# fields EXP-014 cannot do without, per kind: unknown closes the gate (other unknown fields enter as null)
REQUIRED = {"request": ("dest",), "confirmation": ("dests", "exhaustive"), "bao_phu": ("ben", "khoang", "items")}


def _thousands(text):
    value = int(re.sub(r"[.,]", "", text))
    return value // 1000 if value % 1000 == 0 else None


def field(status, value=None, rule=None, evidence=()):
    return {"trang_thai": status, "gia_tri": value, "luat": rule, "bang_chung": [list(e) for e in evidence]}


def _last(pattern, text):
    found = list(pattern.finditer(text))
    return found[-1] if found else None


class Reader:
    name = "doc_van_ban"
    uses_ledger = False
    drops = False           # True: a gated version or link is left out silently instead of closing the gate

    # ---- mentions ------------------------------------------------------------------------------------------------
    def clauses(self, text):
        bounds, start = [], 0
        for m in CLAUSE.finditer(text):
            bounds.append((start, m.start()))
            start = m.end()
        bounds.append((start, len(text)))
        return [(s, e) for s, e in bounds if text[s:e].strip()]

    def mentions(self, text, f, start, end):
        found = []
        for m in CODE.finditer(text, start, end):
            found.append({"kieu": "ma", "gia_tri": m.group(0), "vi_tri": [m.start(), m.end()]})
        taken = []
        for pattern, value in AMOUNT_PATTERNS:
            for m in pattern.finditer(f, start, end):
                if any(m.start() < b and a < m.end() for a, b in taken):
                    continue
                v = value(m)
                if v is not None:
                    taken.append((m.start(), m.end()))
                    found.append({"kieu": "tien", "gia_tri": v, "vi_tri": [m.start(), m.end()]})
        for m in DATE.finditer(f, start, end):
            try:
                v = date_to_tick(date(int(m.group(3)), int(m.group(2)), int(m.group(1))))
            except ValueError:
                continue
            found.append({"kieu": "ngay", "gia_tri": v, "vi_tri": [m.start(), m.end()]})
        for m in BEN.finditer(f, start, end):
            raw = text[m.start(1):m.end(1)]
            if raw.isupper() and raw.isalpha():
                found.append({"kieu": "ben", "gia_tri": raw, "vi_tri": [m.start(1), m.end(1)]})
        found.sort(key=lambda x: x["vi_tri"][0])
        return found

    def code_role(self, pre, post, previous, mention):
        if PAYER_BEFORE.search(pre):
            return "tra", "tu_truoc_ma"
        cues = [(m.end(), role) for pattern, role in ((DEST_CUES, "dich"), (REF_CUES, "khoan"), (OTHER_CUES, "khac"))
                for m in pattern.finditer(pre)]
        if cues:
            return max(cues)[1], "tu_goi_y_truoc"
        if previous is not None and previous["kieu"] == "ma" and ROLE_LINK.match(pre):
            return previous["vai"], "noi_tiep"
        if POST_DEST.search(post):
            return "dich", "tu_goi_y_sau"
        if POST_REF.search(post):
            return "khoan", "tu_goi_y_sau"
        return None, "khong_goi_y"

    def polarity(self, pre, post, last_in_clause, previous):
        neg, cor = _last(NEG_BEFORE, pre), _last(CORRECT_BEFORE, pre)
        if cor is not None and (neg is None or cor.end() > neg.end()):
            return False, True
        if neg is not None:
            return True, False
        if previous is not None and CONJ_ONLY.match(pre) and previous["kieu"] in ("ma",):
            return previous["phu_dinh"], previous["dinh_chinh"]
        if last_in_clause and NEG_AFTER.search(post):
            return True, False
        return False, False

    def annotate(self, text):
        f = fold(text)
        out = []
        for start, end in self.clauses(text):
            found = self.mentions(text, f, start, end)
            previous, cursor = None, start
            for i, m in enumerate(found):
                s, e = m["vi_tri"]
                nxt = found[i + 1]["vi_tri"][0] if i + 1 < len(found) else end
                pre, post = f[cursor:s], f[e:nxt]
                same_kind_prev = previous if previous is not None and previous["kieu"] == m["kieu"] else None
                if m["kieu"] == "ma":
                    m["vai"], m["luat_vai"] = self.code_role(pre, post, same_kind_prev, m)
                elif m["kieu"] == "ngay":
                    # a validity date ("hiệu lực đến ...") is not the document date; validity itself is not read
                    m["vai"] = ("hieu_luc" if VALIDITY.search(pre) else "han" if DUE_CUES.search(pre)
                                else "hoa_don" if DOC_DATE_CUES.search(pre) else None)
                    m["luat_vai"] = "goi_y_ngay"
                elif m["kieu"] == "tien":
                    m["vai"], m["luat_vai"] = ("khac" if OTHER_AMOUNT.search(pre) else "so_tien"), "goi_y_tien"
                else:
                    m["vai"], m["luat_vai"] = "ben", "goi_y_ben"
                m["phu_dinh"], m["dinh_chinh"] = self.polarity(pre, post, i + 1 == len(found), same_kind_prev)
                m["van_ban"] = text[s:e]
                out.append(m)
                previous, cursor = m, e
        return out

    # ---- kind ------------------------------------------------------------------------------------------------------
    def kind(self, f):
        if RETRACT.search(f) and not RETRACT_NEG.search(f):
            return field("doc_duoc", "rut_lai", "goi_y_rut_lai", [m.span() + (m.group(0),) for m in RETRACT.finditer(f)])
        if COVERAGE.search(f) and RANGE.search(_dates_as_d(f)):
            return field("doc_duoc", "bao_phu", "goi_y_bang_ke", [m.span() + (m.group(0),) for m in COVERAGE.finditer(f)])
        req, con = list(REQUEST.finditer(f)), list(CONFIRM.finditer(f))
        if req and not con:
            return field("doc_duoc", "request", "goi_y_yeu_cau", [m.span() + (m.group(0),) for m in req])
        if con and not req:
            return field("doc_duoc", "confirmation", "goi_y_xac_nhan", [m.span() + (m.group(0),) for m in con])
        return field("mau_thuan" if req and con else "khong_ro_vai", None, "goi_y_loai",
                     [m.span() + (m.group(0),) for m in req + con])

    # ---- fields ----------------------------------------------------------------------------------------------------
    def single(self, ms, empty="chua_biet"):
        """One value from the mentions of one role: negated ones dropped; a correction chooses among several."""
        kept = [m for m in ms if not m["phu_dinh"]]
        ev = [m["vi_tri"] + [m["van_ban"]] for m in ms]
        values = sorted({m["gia_tri"] for m in kept}, key=str)
        if len(values) == 1:
            rule = "dinh_chinh" if any(m["dinh_chinh"] for m in kept) else ("phu_dinh" if len(kept) < len(ms) else "mot_gia_tri")
            return field("doc_duoc", values[0], rule, ev)
        if not values:
            return field(empty, None, "phu_dinh_het" if ms else "khong_nhac", ev)
        chosen = sorted({m["gia_tri"] for m in kept if m["dinh_chinh"]}, key=str)
        if len(chosen) == 1:
            return field("doc_duoc", chosen[0], "dinh_chinh", ev)
        out = field("mau_thuan", None, "nhieu_gia_tri", ev)
        out["ung_vien"] = values           # every reading the text allows; the harness may branch over them
        return out

    def many(self, ms):
        kept = [m for m in ms if not m["phu_dinh"]]
        ev = [m["vi_tri"] + [m["van_ban"]] for m in ms]
        if not kept:
            return field("ngoai_pham_vi" if ms else "chua_biet", None, "chi_phu_dinh" if ms else "khong_nhac", ev)
        return field("doc_duoc", sorted({m["gia_tri"] for m in kept}), "danh_sach", ev)

    def exhaustive(self, f):
        yes, no = list(EXHAUSTIVE.finditer(f)), list(NOT_EXHAUSTIVE.finditer(f))
        ev = [m.span() + (m.group(0),) for m in yes + no]
        if yes and not no:
            return field("doc_duoc", True, "goi_y_du", ev)
        if no and not yes:
            return field("doc_duoc", False, "goi_y_khong_du", ev)
        return field("mau_thuan" if yes and no else "chua_biet", None, "goi_y_du", ev)

    def obs_fields(self, ms):
        by = lambda kieu, vai: [m for m in ms if m["kieu"] == kieu and m["vai"] == vai]
        return {"ref": self.single(by("ma", "khoan")), "so_tien": self.single(by("tien", "so_tien")),
                "ben": self.single(by("ben", "ben")), "ngay": self.single(by("ngay", "hoa_don"))}

    def coverage_range(self, text, f):
        d = _dates_as_d(f)
        m = RANGE.search(d)
        if m is None:
            return field("chua_biet", None, "khong_co_khoang")
        dates = [x for x in DATE.finditer(f)]
        ticks = []
        for x in dates:
            if m.start() <= x.start() < m.end() + 1:
                ticks.append(date_to_tick(date(int(x.group(3)), int(x.group(2)), int(x.group(1)))))
        if len(ticks) != 2:
            return field("mau_thuan", None, "khoang_khong_ro", [m.span() + (text[m.start():m.end()],)])
        end = ticks[1] if m.group(2) == "den truoc" else ticks[1] + 1
        if end <= ticks[0]:
            return field("mau_thuan", None, "khoang_rong", [m.span() + (text[m.start():m.end()],)])
        return field("doc_duoc", [ticks[0], end], "khoang_" + m.group(2).replace(" ", "_"),
                     [m.span() + (text[m.start():m.end()],)])

    def read_version(self, t):
        text, f = t["van_ban"], fold(t["van_ban"])
        ms = self.annotate(text)
        kind = self.kind(f)
        out = {"tin_id": t["tin_id"], "phien_ban": t["phien_ban"], "known_at": t["known_at"], "kenh": t["kenh"],
               "nguoi_gui": t["nguoi_gui"], "loai_tin": kind, "truong": {}, "de_cu": ms, "cong": []}
        k = kind["gia_tri"]
        unclear = [m for m in ms if m["kieu"] == "ma" and m["vai"] is None and not m["phu_dinh"]]
        if kind["trang_thai"] != "doc_duoc":
            out["cong"].append(f"loai_tin:{kind['trang_thai']}")
            return out
        if k == "rut_lai":
            return out
        if unclear:
            out["truong"]["vai_ma"] = field("khong_ro_vai", None, "ma_khong_goi_y",
                                            [m["vi_tri"] + [m["van_ban"]] for m in unclear])
        undated = [m for m in ms if m["kieu"] == "ngay" and m["vai"] is None and not m["phu_dinh"]]
        if undated and k != "bao_phu":
            out["truong"]["vai_ngay"] = field("khong_ro_vai", None, "ngay_khong_goi_y",
                                              [m["vi_tri"] + [m["van_ban"]] for m in undated])
        if k == "bao_phu":
            out["truong"]["ben"] = self.single([m for m in ms if m["kieu"] == "ben"], empty="chua_biet")
            out["truong"]["khoang"] = self.coverage_range(text, f)
            out["truong"]["items"] = self.many([m for m in ms if m["kieu"] == "ma" and m["vai"] == "khoan"])
        else:
            dests = [m for m in ms if m["kieu"] == "ma" and m["vai"] == "dich"]
            if k == "request":
                out["truong"]["dest"] = self.single(dests, empty="chua_biet")
            else:
                out["truong"]["dests"] = self.many(dests)
                out["truong"]["exhaustive"] = self.exhaustive(f)
                v = _last(VALIDITY, f)
                if v is not None:
                    out["truong"]["valid"] = field("ngoai_pham_vi", None, "thoi_han_ngoai_pham_vi",
                                                   [v.span() + (v.group(0),)])
            out["truong"].update(self.obs_fields(ms))
        out["cong"] = self.gate_reasons(k, out["truong"])
        return out

    def gate_reasons(self, kind, fields):
        reasons = []
        for key, value in fields.items():
            status = value["trang_thai"]
            if status in ("mau_thuan", "khong_ro_vai", "ngoai_pham_vi"):
                reasons.append(f"{key}:{status}")
            elif status == "chua_biet" and key in REQUIRED[kind]:
                reasons.append(f"{key}:chua_biet")
        return reasons

    def read_link(self, row):
        f = fold(row["van_ban"])
        spans, found = [], []
        for pattern, kind in ((LINK_NOT_SAME, "khac_khoan"), (LINK_NOT_DIFF, "cung_khoan")):
            for m in pattern.finditer(f):
                spans.append(m.span())
                found.append((kind, m.span() + (m.group(0),), "phu_dinh"))
        for pattern, kind in ((LINK_SAME, "cung_khoan"), (LINK_DIFF, "khac_khoan")):
            for m in pattern.finditer(f):
                if not any(a <= m.start() < b for a, b in spans):
                    found.append((kind, m.span() + (m.group(0),), "khang_dinh"))
        kinds = sorted({k for k, _, _ in found})
        ev = [e for _, e, _ in found]
        if len(kinds) == 1:
            rule = "phu_dinh" if all(r == "phu_dinh" for _, _, r in found) else "khang_dinh"
            status = field("doc_duoc", kinds[0], rule, ev)
        else:
            status = field("mau_thuan" if kinds else "khong_ro_vai", None, "loi_lien_ket", ev)
        return {"link_id": row["link_id"], "tin": list(row["tin"]), "kenh": row["kenh"], "known_at": row["known_at"],
                "loai": status, "cong": [] if status["trang_thai"] == "doc_duoc" else [f"loai:{status['trang_thai']}"]}

    def read(self, view, so=None):
        """Read every message version and every stated link. `so` (the ledger) is ignored by the reader itself."""
        return {"reader": self.name, "tin": [self.read_version(t) for t in view["tin"]],
                "loi_lien_ket": [self.read_link(r) for r in view["loi_lien_ket"]]}


def _dates_as_d(f):
    """The folded text with every date replaced by 'D' of the same length (so RANGE can match on fixed offsets)."""
    return DATE.sub(lambda m: "D" + " " * (len(m.group(0)) - 1), f)


# ---- deliberately wrong readers (sensitivity: does the scoring see each kind of reading error?) -------------------
class ByPosition(Reader):
    """Role from position, cue words ignored: in a message with several codes the last one is the destination and
    the earlier ones item keys (a coverage list: all item keys; a confirmation with one code: a destination)."""
    name = "vai_theo_vi_tri"

    def annotate(self, text):
        out = super().annotate(text)
        codes = [m for m in out if m["kieu"] == "ma"]
        listing = COVERAGE.search(fold(text)) is not None
        for i, m in enumerate(codes):
            m["vai"] = "khoan" if listing or i + 1 < len(codes) else "dich"
            m["luat_vai"] = "vi_tri"
        return out


class IgnoresNegation(Reader):
    """Negation and correction ignored: every mention counts; of several values the first one is kept."""
    name = "bo_qua_phu_dinh"

    def polarity(self, pre, post, last_in_clause, previous):
        return False, False

    def single(self, ms, empty="chua_biet"):
        if not ms:
            return field(empty, None, "khong_nhac")
        return field("doc_duoc", ms[0]["gia_tri"], "gia_tri_dau", [m["vi_tri"] + [m["van_ban"]] for m in ms])

    def read_link(self, row):
        f = fold(row["van_ban"])
        found = sorted([(m.start(), kind) for pattern, kind in ((LINK_SAME, "cung_khoan"), (LINK_DIFF, "khac_khoan"))
                        for m in pattern.finditer(f)])
        status = field("doc_duoc", found[0][1], "gia_tri_dau") if found else field("khong_ro_vai", None, "loi_lien_ket")
        return {"link_id": row["link_id"], "tin": list(row["tin"]), "kenh": row["kenh"], "known_at": row["known_at"],
                "loai": status, "cong": [] if found else ["loai:khong_ro_vai"]}


class NeverGates(Reader):
    """Never closes the gate: a conflict keeps the first value, an unclear code or date is ignored, an unknown list of
    destinations is taken as not complete, an out-of-scope statement is ignored, and a version or link that still
    cannot be built (unknown kind, no destination, unclear link) is dropped as if it had never been sent."""
    name = "khong_cong"
    drops = True

    def single(self, ms, empty="chua_biet"):
        got = super().single(ms, empty)
        if got["trang_thai"] == "mau_thuan":
            kept = [m for m in ms if not m["phu_dinh"]]
            return field("doc_duoc", kept[0]["gia_tri"], "gia_tri_dau", got["bang_chung"])
        return got

    def exhaustive(self, f):
        got = super().exhaustive(f)
        return got if got["trang_thai"] == "doc_duoc" else field("doc_duoc", False, "mac_dinh_khong_du")

    def gate_reasons(self, kind, fields):
        for key in ("vai_ma", "vai_ngay", "valid"):
            fields.pop(key, None)
        return super().gate_reasons(kind, fields)


class GuessesKey(Reader):
    """Fills a missing item key from the ledger (the first item with the amount read): a link the text never gave."""
    name = "doan_ma_tu_so"
    uses_ledger = True

    def read(self, view, so=None):
        out = super().read(view)
        for v in out["tin"]:
            ref, amount = v["truong"].get("ref"), v["truong"].get("so_tien")
            if ref and ref["trang_thai"] == "chua_biet" and amount and amount["trang_thai"] == "doc_duoc":
                match = [i["item"] for i in so["items"] if i["so_tien"] == amount["gia_tri"]]
                if match:
                    v["truong"]["ref"] = field("doc_duoc", match[0], "doan_tu_so")
        return out


READERS = (Reader,)
MUTANTS = (ByPosition, IgnoresNegation, NeverGates, GuessesKey)
