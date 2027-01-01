#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""猫娘变异外挂 · Leet / 日期 / 键盘行走 · 不改 maon.py"""

import re
import itertools

# ============================================================
# 1. Leet-speak（三级替换，参考 Pawpy）
# ============================================================

LEET_BASIC = {
    'a': '@', 'e': '3', 'i': '1', 'o': '0', 's': '$', 't': '7',
}

LEET_EXTENDED = dict(LEET_BASIC, **{
    'i': '!', 's': '5',
})

LEET_AGGRESSIVE = dict(LEET_EXTENDED, **{
    'a': '4', 'l': '1', 'b': '8', 'g': '9', 'h': '#',
})

# 每个级别下，同一个字符可能有多个候选替换（用于组合展开）
LEET_POOLS = {
    'basic': {
        'a': ['a', '@'], 'e': ['e', '3'], 'i': ['i', '1'],
        'o': ['o', '0'], 's': ['s', '$'], 't': ['t', '7'],
    },
    'extended': {
        'a': ['a', '@'], 'e': ['e', '3'], 'i': ['i', '1', '!'],
        'o': ['o', '0'], 's': ['s', '$', '5'], 't': ['t', '7'],
    },
    'aggressive': {
        'a': ['a', '@', '4'], 'e': ['e', '3'], 'i': ['i', '1', '!'],
        'o': ['o', '0'], 's': ['s', '$', '5'], 't': ['t', '7'],
        'l': ['l', '1'], 'b': ['b', '8'], 'g': ['g', '9'], 'h': ['h', '#'],
    },
}


def leet_variants(word, level='basic'):
    """对单个 word 生成所有 leet 组合（含原样），保持长度不变。"""
    pools = []
    for ch in word.lower():
        opts = LEET_POOLS.get(level, LEET_POOLS['basic']).get(ch)
        pools.append(opts if opts else [ch])
    total = 1
    for p in pools:
        total *= len(p)
    if total > 2000:          # 防止单值爆炸
        return [word]
    return [''.join(c) for c in itertools.product(*pools)]


def _transform_leet(vals, level='basic'):
    out = []
    for v in vals:
        out.extend(leet_variants(v, level))
    return out


# ============================================================
# 2. 日期排列（20+ 变体）
# ============================================================

def _parse_date(s):
    """从字符串中提取 YYYY-MM-DD 风格的日期，返回 (dd, mm, yyyy) 或 None。"""
    m = re.search(r'(\d{4})[-/.]?(\d{1,2})[-/.]?(\d{1,2})', s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{d:02d}", f"{mo:02d}", f"{y}"
    m = re.search(r'(\d{1,2})[-/.]?(\d{1,2})[-/.]?(\d{4})', s)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= d <= 31 and 1 <= mo <= 12:
            return f"{d:02d}", f"{mo:02d}", f"{y}"
    m = re.search(r'(\d{2})(\d{2})(\d{4})', s)
    if m:
        d, mo, y = m.group(1), m.group(2), m.group(3)
        if 1 <= int(mo) <= 12 and 1 <= int(d) <= 31:
            return d, mo, y
    return None


def date_permutations(dd, mm, yyyy):
    """生成 20+ 种日期字符串变体。"""
    yy = yyyy[-2:]
    seps = ['', '.', '-', '/', '_']
    blocks = [
        (dd, mm, yy), (mm, dd, yy), (yyyy, mm, dd), (dd, mm, yyyy),
        (mm, dd, yyyy), (yy, mm, dd), (dd, yy, mm),
    ]
    out = set()
    for a, b, c in blocks:
        out.add(a + b + c)
        for sep in seps:
            if sep:
                out.add(sep.join([a, b, c]))
    # 常见简写
    out.update([dd + mm, mm + dd, yyyy, yy, dd + mm + yy, mm + dd + yy])
    return sorted(out)


def _transform_date(vals):
    out = []
    for v in vals:
        parsed = _parse_date(v)
        if parsed:
            out.extend(date_permutations(*parsed))
        else:
            out.append(v)       # 无法解析的保留原样，避免整批丢失
    return out


# ============================================================
# 3. 键盘行走（静态模式 + 动态 BFS）
# ============================================================

# QWERTY 邻接图（简化版：同行相邻 + 上下行斜向相邻）
_ROW1 = "1234567890"
_ROW2 = "qwertyuiop"
_ROW3 = "asdfghjkl"
_ROW4 = "zxcvbnm"

_ADJ = {}
for row in (_ROW1, _ROW2, _ROW3, _ROW4):
    for i, ch in enumerate(row):
        nbrs = []
        if i > 0:
            nbrs.append(row[i - 1])
        if i < len(row) - 1:
            nbrs.append(row[i + 1])
        _ADJ[ch] = nbrs

# 补充斜向邻接（上下行之间）
def _add_diag(row_up, row_down):
    for i, ch in enumerate(row_up):
        if i < len(row_down):
            _ADJ.setdefault(ch, []).append(row_down[i])
            _ADJ.setdefault(row_down[i], []).append(ch)

_add_diag(_ROW2, _ROW3)
_add_diag(_ROW3, _ROW4)


def dynamic_walks(max_len=8, start_chars=None):
    """BFS 生成短键盘行走，返回字符串列表。"""
    if start_chars is None:
        start_chars = list("qwertasdzxcvbn123456")
    out = []
    queue = [(ch, ch) for ch in start_chars]
    seen = set(start_chars)
    while queue:
        cur, path = queue.pop(0)
        if len(path) >= 4:            # 至少 4 字符才收集
            out.append(path)
        if len(path) >= max_len:
            continue
        for nxt in _ADJ.get(cur, []):
            new_path = path + nxt
            if new_path not in seen:
                seen.add(new_path)
                queue.append((nxt, new_path))
    return out


# 经典静态模式（与 Pawpy / SecLists 对齐）
STATIC_WALKS = [
    "qwerty", "qwertyuiop", "asdfgh", "asdfghjkl", "zxcvbn", "zxcvbnm",
    "1qaz2wsx", "2wsx3edc", "qazwsx", "qweasd", "qweasdzxc",
    "1q2w3e4r", "1q2w3e", "q1w2e3r4", "zaq12wsx",
    "qazxsw", "wsxedc", "edcrfv", "rfvtgb",
    "123456", "12345678", "987654321", "0987654321",
    "qwerty123", "asdf1234", "zxcvbnm123",
]


def _transform_keyboard(vals, mode='static'):
    """对 vals 附加键盘行走模式。static: 经典模式；dynamic: BFS 生成。"""
    if mode == 'dynamic':
        walks = dynamic_walks(max_len=8)
    else:
        walks = STATIC_WALKS
    # 键盘行走是“独立候选”，不是对原值的变异
    return vals + walks


# ============================================================
# 4. 挂载到 maon（在 _neko_engine 之后 install）
# ============================================================

TRANSFORMS = {
    'leet':    lambda v: leet_variants(v, 'basic'),
    'leet2':   lambda v: leet_variants(v, 'extended'),
    'leet3':   lambda v: leet_variants(v, 'aggressive'),
    'date':    None,      # 需要列表级处理，单独注册
    'keyboard': None,
    'kbd':     None,
}


# ============================================================
# 基础变换（原 _neko_transforms.py 的能力，并进这里）
# ============================================================

def _t_cap(v):      return v[:1].upper() + v[1:] if v else v
def _t_lower(v):    return v.lower()
def _t_upper(v):    return v.upper()
def _t_title(v):    return v.title()

def _is_cjk(ch):
    return '\u4e00' <= ch <= '\u9fff'

def _t_pinyin(v):
    from pypinyin import lazy_pinyin
    return ''.join(lazy_pinyin(ch)[0] if _is_cjk(ch) else ch for ch in v)

def _t_pyinit(v):
    from pypinyin import lazy_pinyin
    return ''.join(lazy_pinyin(ch)[0][0] if _is_cjk(ch) else ch for ch in v)

BASE_TRANSFORMS = {
    'cap':    _t_cap,
    'lower':  _t_lower,
    'upper':  _t_upper,
    'title':  _t_title,
    'pinyin': _t_pinyin,
    'pyinit': _t_pyinit,
}


# ============================================================
# install：统一处理基础变换 + P1 变异
# ============================================================

def install(maon, engine=None):
    orig_resolve = maon.resolve_item

    def resolve(item):
        if item[0] != 'field':
            return orig_resolve(item)
        raw = item[1]
        if '^' not in raw:
            return orig_resolve(item)

        head, *trans = raw.split('^')
        vals, is_var = orig_resolve(('field', head))

        for t in trans:
            if t in BASE_TRANSFORMS:
                try:
                    vals = [BASE_TRANSFORMS[t](v) for v in vals]
                except ImportError:
                    raise ValueError("拼音变换需要 pypinyin：pip install pypinyin")
            elif t in ('leet', 'leet2', 'leet3'):
                level = {'leet': 'basic', 'leet2': 'extended', 'leet3': 'aggressive'}[t]
                vals = _transform_leet(vals, level)
            elif t == 'date':
                vals = _transform_date(vals)
            elif t in ('keyboard', 'kbd'):
                vals = _transform_keyboard(vals, 'static')
            else:
                raise ValueError(
                    f"未知变换: {t}（可用: cap, lower, upper, title, pinyin, pyinit, "
                    f"leet, leet2, leet3, date, keyboard, kbd）"
                )
        return vals, is_var

    maon.resolve_item = resolve
    maon.HELP += """
【P1 变异】喵～（^ 链式追加）
────────────────────────────────────────
  a^leet       basic leet（a→@ e→3 i→1 o→0 s→$ t→7）
  a^leet2      extended leet（+ i→! s→5）
  a^leet3      aggressive leet（+ a→4 l→1 b→8 g→9 h→#）
  a^date       从日期字段生成 20+ 种排列（DDMM/MMDD/YYYY/分隔符）
  a^keyboard   附加经典键盘行走模式（qwerty/asdf/zxcvbn/1qaz2wsx …）
  a^kbd        同 keyboard
  链式: a^date^leet2     先日期排列，再 leet 变异
  注意: leet/date 是“逐值展开”，会增大候选数；keyboard 是“附加候选”
────────────────────────────────────────
  a^cap      首字母大写     a^upper   全部大写
  a^lower    全部小写       a^title   每词首字母大写
  a^pinyin   中文转全拼     a^pyinit  中文转拼音首字母
  链式: a^pyinit^upper        切片: a:3^cap（先切后变）
  拼音需要: pip install pypinyin

  
"""

    return maon

def _transform_date_wrap(v):
    return _transform_date([v])

def _transform_keyboard_wrap(v):
    return _transform_keyboard([v], 'static')