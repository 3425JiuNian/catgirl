#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交互式字典生成器 v4.1 · 猫娘精简版
====================================
代号只代表字典类型，内容现输现用

仅供授权的安全测试、CTF、账号找回等合法场景使用。
"""

import os
import re
import sys
import time
import unicodedata
import itertools
import traceback

# ============================================================
# 运行状态扩展（可选，缺失时静默降级）
# ============================================================
try:
    from _neko_notes import note_error as _note_err, maybe_whisper as _maybe_whisper
except ImportError:
    _note_err = lambda: None
    _maybe_whisper = lambda: None


# ============================================================
# 哈气日志
# ============================================================

HISS_LOG_PATH = os.environ.get('HISS_LOG', 'hiss.log')
_hiss_count = 0


def hiss(msg, exc=None, extra=None):
    global _hiss_count
    _hiss_count += 1
    try:
        with open(HISS_LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] #{_hiss_count:04d} {msg}\n")
            if extra:
                for k, v in extra.items():
                    f.write(f"    {k}: {v}\n")
            if exc is not None:
                f.write("    堆栈:\n")
                for line in traceback.format_exception(type(exc), exc, exc.__traceback__):
                    for sub in line.rstrip('\n').split('\n'):
                        f.write(f"      {sub}\n")
            f.write("\n")
    except OSError:
        pass
    _note_err()


def hiss_count():
    return _hiss_count


# ============================================================
# 显示宽度对齐
# ============================================================

def _char_width(ch):
    if unicodedata.combining(ch):
        return 0
    return 2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1


def disp_width(s):
    return sum(_char_width(c) for c in s)


def pad(s, width, align='left'):
    w = disp_width(s)
    if w >= width:
        return s
    n = width - w
    return (' ' * n + s) if align == 'right' else (s + ' ' * n)


# ============================================================
# 猫娘渐变粉 Logo & 台词
# ============================================================

LOGO_TEXT = r"""
      ╱|、                    ╱|、
     (˚ˎ 。7                 (˚ˎ 。7
      |、˜〵                  |、˜〵
      じしˍ,)ノ               じしˍ,)ノ
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
      猫娘字典生成器 · NekoDict v4.1
      ── 喵爪拼一拼，字典就生成 ──
      ── 代号现填现用，轻巧不臃肿 ──
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""".strip('\n')

NEKO_PINK = [
    (255, 248, 252),
    (255, 228, 240),
    (255, 200, 225),
    (255, 170, 210),
    (255, 140, 195),
    (255, 105, 180),
    (250, 80, 165),
    (230, 60, 150),
    (200, 40, 130),
]

LINES = {
    'welcome':   "喵～欢迎来到猫娘的字典工坊！先 list 看看代号，再 set 喂数据喵～",
    'bye':       "喵呜～字典生成完毕，猫娘先睡啦，下次再来找我玩哦 (｡•ᴗ•｡)ﻭ",
    'empty':     "喵？你什么都没输入呢，猫娘在等你哦～",
    'unknown':   "喵喵？这个命令我不认识啦，输入 help 看看我会什么～",
    'thinking':  "猫娘正在努力拼字典喵…",
    'no_field':  "喵？这个代号还没定义呢，先用 def 声明一下喵～",
    'no_data':   "喵…这里空空如也，还没有喂数据呢 (´･ω･`)",
    'saved':     "喵！字典已经装进小篮子里啦～",
    'dedupe':    "喵～顺手把重复的挑出去啦",
    'error':     "喵呜！出错了… ",
    'hissed':    "哈气日志已记下，喵！",
    'cancel':    "喵～好的，猫娘不覆盖了",
    'gen_hint':  "输入 save [文件名] 让猫娘装进篮子里喵～",
    'reset_ok':  "喵～已经恢复成猫娘原来的配方啦",
    'del_ok':    "喵！这个代号被猫娘收起来啦",
    'field_ok':  "喵～记住这个代号啦，可以拿来拼字典了！",
    'loaded':    "喵～数据喂进去啦！",
}


# ============================================================
# 颜色
# ============================================================

def _color_mode():
    if os.environ.get('NO_COLOR') or os.environ.get('DICTGEN_NO_COLOR'):
        return 'none'
    try:
        if not sys.stdout.isatty():
            return 'none'
    except Exception:
        return 'none'
    if sys.platform == 'win32':
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            h = kernel32.GetStdHandle(-11)
            kernel32.SetConsoleMode(h, 7)
            return 'truecolor'
        except Exception:
            return 'none'
    term = os.environ.get('TERM', '').lower()
    ct = os.environ.get('COLORTERM', '').lower()
    if 'truecolor' in ct or '24bit' in ct or 'truecolor' in term:
        return 'truecolor'
    if '256color' in term:
        return '256'
    if term in ('', 'dumb'):
        return 'none'
    return '16'


_COLOR_MODE = None


def _mode():
    global _COLOR_MODE
    if _COLOR_MODE is None:
        _COLOR_MODE = _color_mode()
    return _COLOR_MODE


def _rgb_to_256(rgb):
    r, g, b = [max(0, min(255, int(x))) for x in rgb]
    return 16 + 36 * (r * 5 // 255) + 6 * (g * 5 // 255) + (b * 5 // 255)


def _rgb_to_16(rgb):
    r, g, b = rgb
    if r > 180 and b > 120 and g < 140:
        return 95
    if r > 200:
        return 91
    if b > 180:
        return 94
    return 35


def _colorize(rgb, text):
    mode = _mode()
    if mode == 'none':
        return text
    if mode == 'truecolor':
        r, g, b = (int(round(v)) for v in rgb)
        return f"\033[38;2;{r};{g};{b}m{text}\033[0m"
    if mode == '256':
        return f"\033[38;5;{_rgb_to_256(rgb)}m{text}\033[0m"
    return f"\033[{_rgb_to_16(rgb)}m{text}\033[0m"


def _interp_palette(palette, t):
    t = max(0.0, min(1.0, t))
    if len(palette) == 1:
        return palette[0]
    pos = t * (len(palette) - 1)
    i = int(pos)
    if i >= len(palette) - 1:
        return palette[-1]
    frac = pos - i
    c1, c2 = palette[i], palette[i + 1]
    return tuple(c1[k] + (c2[k] - c1[k]) * frac for k in range(3))


def render_logo(text=LOGO_TEXT, palette=NEKO_PINK):
    mode = _mode()
    if mode == 'none':
        return text
    lines = text.split('\n')
    n = max(len(lines) - 1, 1)
    max_w = max((len(l) for l in lines), default=1) or 1
    out = []
    for y, line in enumerate(lines):
        if not line:
            out.append('')
            continue
        if mode == 'truecolor':
            chars = []
            for x, ch in enumerate(line):
                if ch == ' ':
                    chars.append(ch)
                    continue
                t = (x / max_w + y / n) / 2
                rgb = _interp_palette(palette, t)
                r, g, b = (int(round(v)) for v in rgb)
                chars.append(f"\033[38;2;{r};{g};{b}m{ch}\033[0m")
            out.append(''.join(chars))
        else:
            rgb = _interp_palette(palette, y / n)
            out.append(_colorize(rgb, line))
    return '\n'.join(out)


def pink(t): return _colorize((255, 105, 180), t)
def soft_pink(t): return _colorize((255, 182, 213), t)
def hot_pink(t): return _colorize((255, 60, 150), t)
def cyan(t): return _colorize((120, 220, 255), t)
def gold(t): return _colorize((255, 200, 90), t)
def hiss_red(t): return _colorize((255, 80, 80), t)
def meow(t): return hot_pink(t)


def render_prompt():
    return hot_pink("🐾 dict> ")


def banner():
    print(render_logo())
    print(soft_pink("   " + LINES['welcome']))
    print(soft_pink(f"   哈气日志: {os.path.abspath(HISS_LOG_PATH)}"))
    _whisper = _maybe_whisper()
    if _whisper:
        print(soft_pink("  " + _whisper))
        print()
    print()


def say(msg_key, *args):
    line = LINES.get(msg_key, msg_key)
    if args:
        line = line % args
    print(meow(line))


def say_error(msg, exc=None, extra=None):
    hiss(msg, exc=exc, extra=extra)
    tail = LINES['hissed']
    print(hiss_red("  " + LINES['error'] + msg + "  " + tail))
    print(soft_pink(f"    已记入哈气日志: {os.path.abspath(HISS_LOG_PATH)}"))


# ============================================================
# 代号库（仅槽位，不存具体数据）
# ============================================================
FIELDS = {}
DEFAULT_SLOTS = [
    ('a', '姓名'),
    ('b', '邮箱'),
    ('c', '手机号'),
    ('d', '身份证'),
    ('e', '用户名/账号'),
    ('p', '弱口令/密码'),
    ('w', '常见单词'),
    ('n', '数字'),
    ('y', '年份'),
    ('s', '特殊符号'),
    ('L', '小写字母'),
    ('U', '大写字母'),
]


def init_defaults():
    FIELDS.clear()
    for code, desc in DEFAULT_SLOTS:
        FIELDS[code] = {'desc': desc, 'values': []}


# ============================================================
# 表达式解析
# ============================================================

def tokenize(expr):
    tokens, buf, i, n = [], "", 0, len(expr)
    while i < n:
        c = expr[i]
        if c in "\"'":
            buf += c
            q = c
            i += 1
            while i < n and expr[i] != q:
                buf += expr[i]
                i += 1
            if i >= n:
                raise ValueError("引号未闭合")
            buf += expr[i]
            i += 1
        elif c == '{':
            buf += c
            i += 1
            while i < n and expr[i] != '}':
                buf += expr[i]
                i += 1
            if i >= n:
                raise ValueError("{} 未闭合")
            buf += expr[i]
            i += 1
        elif c in '+&':
            if buf.strip():
                tokens.append(('seg', buf.strip()))
                buf = ""
            tokens.append(('op', c))
            i += 1
        else:
            buf += c
            i += 1
    if buf.strip():
        tokens.append(('seg', buf.strip()))
    return tokens


def parse_segment(seg):
    items, buf, i, n = [], "", 0, len(seg)

    def flush():
        nonlocal buf
        if buf.strip():
            items.append(('field', buf.strip()))
            buf = ""

    while i < n:
        c = seg[i]
        if c in "\"'":
            flush()
            q = c
            i += 1
            s = ""
            while i < n and seg[i] != q:
                s += seg[i]
                i += 1
            if i >= n:
                raise ValueError("引号未闭合")
            i += 1
            items.append(('lit', s))
        elif c == '{':
            flush()
            i += 1
            s = ""
            while i < n and seg[i] != '}':
                s += seg[i]
                i += 1
            if i >= n:
                raise ValueError("{} 未闭合")
            i += 1
            items.append(('choice', s.split('|')))
        else:
            buf += c
            i += 1
    flush()
    return items


def resolve_item(item):
    if item[0] == 'lit':
        return [item[1]], False
    if item[0] == 'choice':
        return item[1], len(item[1]) > 1

    raw = item[1]
    optional = raw.startswith('~')
    if optional:
        raw = raw[1:]

    limit = None
    if ':' in raw:
        name, limit_s = raw.split(':', 1)
        if limit_s.isdigit():
            limit = int(limit_s)
        else:
            raise ValueError(f"非法切片: {raw}")
    else:
        name = raw

    if name not in FIELDS:
        raise ValueError(f"未定义的代号: {name}")
    vals = FIELDS[name]['values'][:]
    if not vals:
        raise ValueError(f"代号 {name} 还没有数据，请先 set/load 喂数据")
    if limit is not None:
        vals = vals[:limit]
    if optional:
        vals = vals + [""]
    return vals, True


def segment_values(seg):
    items = parse_segment(seg)
    if not items:
        return [""], False
    has_var = False
    pools = []
    for it in items:
        vals, is_var = resolve_item(it)
        pools.append(vals)
        if is_var:
            has_var = True
    total = 1
    for p in pools:
        total *= len(p)
    if total > 500_000:
        raise ValueError(f"段 [{seg}] 组合过大: {total:,}，请拆分")
    return [''.join(c) for c in itertools.product(*pools)], has_var


def combine_plus(pools):
    return [''.join(c) for c in itertools.product(*[p[0] for p in pools])]


def combine_and(pools):
    field_lens = [len(p[0]) for p in pools if p[1]]
    if not field_lens:
        return [''.join(p[0][0] for p in pools)]
    n = min(field_lens)
    result = []
    for i in range(n):
        parts = [vals[i] if is_var else vals[0] for vals, is_var in pools]
        result.append(''.join(parts))
    return result


def generate(expr):
    tokens = tokenize(expr)
    if not tokens:
        raise ValueError("表达式为空")
    ops, segs = [], []
    for k, v in tokens:
        (ops if k == 'op' else segs).append(v)
    if not segs:
        raise ValueError("表达式无有效段")
    if len(segs) != len(ops) + 1:
        raise ValueError("表达式格式错误（+ 和 & 两侧必须都有内容）")
    pools = [segment_values(s) for s in segs]
    if not ops:
        return pools[0][0]
    if all(o == '+' for o in ops):
        return combine_plus(pools)
    if all(o == '&' for o in ops):
        return combine_and(pools)
    raise ValueError("不能混用 + 和 &")


# ============================================================
# 文件读取
# ============================================================

def read_file_single(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"文件不存在: {path}")
    values = []
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            v = line.strip()
            if v:
                values.append(v)
    return values


def read_file_column(path, col, sep):
    if not os.path.exists(path):
        raise FileNotFoundError(f"文件不存在: {path}")
    values = []
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if not line.strip():
                continue
            if sep:
                parts = line.split(sep)
            elif '\t' in line:
                parts = line.split('\t')
            elif ',' in line:
                parts = line.split(',')
            else:
                parts = line.split()
            if col - 1 >= len(parts):
                continue
            v = parts[col - 1].strip()
            if v:
                values.append(v)
    return values


# ============================================================
# 交互命令
# ============================================================

HELP = """
猫娘会这些命令喵～
────────────────────────────────────────
  list               列出所有代号（看看有哪些槽位）
  show <代号>        看看这个代号里现在有哪些数据
  def <代号> [描述]  声明/修改一个代号（只改类型，不动数据）
  set <代号>         给代号喂数据（手动输入 / 文件）
  load <代号>        同 set（别名，直接喂数据）
  gen <表达式>       开始拼字典喵
  save [文件名]      把结果装进小篮子（默认 dict.txt）

【删除/清理】喵～
────────────────────────────────────────
  del <代号>         删除整个代号（连带数据一起删，别名 rm）
  reset <代号>       只清空该代号的数据（保留代号和描述）
  clearall           清空所有代号的数据（保留槽位）
  delall             删除所有代号（回到空库）
  init               恢复默认槽位（a/b/c/...，数据为空）

【日志/帮助】喵～
────────────────────────────────────────
  hiss               看看哈气日志
  hissclear          清空哈气日志
  help               看这份帮助
  quit               跟猫娘说再见

工作流喵～
────────────────────────────────────────
  1. list            看看有哪些现成槽位（a=姓名、b=邮箱……）
  2. set a           给 a 喂姓名（手动 / 文件）
  3. set b           给 b 喂邮箱
  4. gen a+"@"+b     按表达式生成
  5. save out.txt    保存
  6. reset a         清空 a 的数据，再来一轮

表达式语法喵～
────────────────────────────────────────
  +       笛卡尔积（全部组合）
  &       按行对应（字面量自动重复）
  "xx"    字面量（@、_ 等必须加引号）
  {x|y}   内联候选
  ~x      可省略的代号
  a:b     只取代号 a 的前 b 个值

猫娘举几个栗子喵～
────────────────────────────────────────
  gen a+"@"+b          姓名@邮箱
  gen a+"_"+n          姓名_数字
  gen e&"_"&n          用户名_数字（按行对齐）
  gen w:3+~n+s:2       前3个单词+可选数字+前2个符号
  gen "user_"+{1|2|3}  字面量+内联候选
"""


def cmd_list():
    if not FIELDS:
        say('no_data')
        return
    w_code, w_cnt, w_desc = 10, 8, 40
    print(soft_pink(pad("代号", w_code) + pad("数量", w_cnt) + pad("描述", w_desc)))
    print(soft_pink("─" * (w_code + w_cnt + w_desc)))
    for name in sorted(FIELDS.keys()):
        f = FIELDS[name]
        cnt = len(f['values'])
        cnt_s = str(cnt) if cnt else '空'
        print(
            pink(pad(name, w_code))
            + pad(cnt_s, w_cnt)
            + pad(f['desc'], w_desc)
        )


def cmd_show(name):
    if not name:
        print(meow("喵？要 show 哪个代号呢？比如 show a"))
        return
    if name not in FIELDS:
        say_error(f"未定义的代号: {name}", extra={'cmd': 'show', 'code': name})
        say('no_field')
        return
    f = FIELDS[name]
    vals = f['values']
    print(f"{pink('代号:')} {name}")
    print(f"{pink('描述:')} {f['desc']}")
    print(f"{pink('数量:')} {len(vals)}")
    if not vals:
        print(soft_pink("  (还没有数据，用 set/load 喂一点喵)"))
        return
    for i, v in enumerate(vals[:20]):
        print(f"  {i + 1}. {v}")
    if len(vals) > 20:
        print(soft_pink(f"  ... 还有 {len(vals) - 20} 个喵"))


def cmd_def(rest):
    if not rest:
        print(meow("喵？用法: def <代号> [描述]，例如 def a 姓名"))
        return
    parts = rest.split(None, 1)
    name = parts[0]
    desc = parts[1].strip() if len(parts) > 1 else '(自定义)'
    if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name):
        say_error(f"非法代号: {name!r}", extra={'cmd': 'def', 'code': name})
        print(meow("喵呜，代号要以字母或下划线开头，只能有字母数字下划线哦"))
        return
    if name in FIELDS:
        FIELDS[name]['desc'] = desc
        print(meow(f"喵～代号 {name} 的描述改成「{desc}」啦（数据保留）"))
    else:
        FIELDS[name] = {'desc': desc, 'values': []}
        print(meow(f"喵～声明了新代号 {name}：{desc}（现在去 set 喂数据吧）"))


def cmd_load(name):
    if not name:
        print(meow("喵？用法: set <代号>，例如 set a"))
        return
    if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name):
        say_error(f"非法代号: {name!r}", extra={'cmd': 'set', 'code': name})
        print(meow("喵呜，代号要以字母或下划线开头，只能有字母数字下划线哦"))
        return
    if name not in FIELDS:
        print(meow(f"喵？代号 {name} 还没声明，先 def {name} 描述 吧～"))
        return

    f = FIELDS[name]
    if f['values']:
        print(soft_pink(f"  代号 {name} 目前有 {len(f['values'])} 个值，新数据会覆盖它"))
        if input(meow("确定覆盖吗？[y/N]: ")).strip().lower() != 'y':
            say('cancel')
            return

    print(meow("数据从哪里来喵？"))
    print("  1) 手动输入（逗号或换行分隔）")
    print("  2) 从文件读取整行")
    print("  3) 从文件读取指定列")
    choice = input(meow("选择 [1]: ")).strip() or "1"

    try:
        if choice == "1":
            print(meow("喵～输入值吧（逗号或换行分隔，空行结束）："))
            values = []
            while True:
                line = input(meow("  🐾 ")).strip()
                if not line:
                    break
                for p in re.split(r'[,，]', line):
                    p = p.strip()
                    if p:
                        values.append(p)
        elif choice == "2":
            path = input(meow("文件路径喵: ")).strip()
            values = read_file_single(path)
        elif choice == "3":
            path = input(meow("文件路径喵: ")).strip()
            sep_input = input(meow("分隔符(空=自动识别 tab/逗号/空白): ")).strip()
            sep = sep_input if sep_input else None
            col_input = input(meow("列号(1开始): ")).strip()
            if not col_input.isdigit() or int(col_input) < 1:
                say_error(f"非法列号: {col_input!r}", extra={'cmd': 'set', 'code': name})
                print(meow("喵？列号要是正整数哦"))
                return
            values = read_file_column(path, int(col_input), sep)
        else:
            say_error(f"无效的数据来源选择: {choice!r}", extra={'cmd': 'set', 'code': name})
            print(meow("喵…这个选择我不认识呢"))
            return
    except FileNotFoundError as e:
        say_error(str(e), exc=e, extra={'cmd': 'set', 'code': name})
        return
    except Exception as e:
        say_error(f"读取数据失败: {e}", exc=e, extra={'cmd': 'set', 'code': name})
        return

    if not values:
        say_error(f"没有读取到任何值（代号 {name}）", extra={'cmd': 'set', 'code': name})
        say('no_data')
        return

    FIELDS[name]['values'] = values
    say('loaded')
    preview = ', '.join(values[:10])
    if len(values) > 10:
        preview += f' ... (共 {len(values)})'
    print(f"    {pink(name)} → {len(values)} 个值：{preview}")


def cmd_reset(name):
    if not name:
        print(meow("喵？要 reset 哪个代号呢？"))
        return
    if name in FIELDS:
        FIELDS[name]['values'] = []
        say('reset_ok')
        print(f"    {name} 的数据已清空（描述保留：{FIELDS[name]['desc']}）")
    else:
        say_error(f"未定义的代号: {name}", extra={'cmd': 'reset', 'code': name})
        say('no_field')


def cmd_del(name):
    if not name:
        print(meow("喵？要 del 哪个代号呢？比如 del a"))
        return
    if name in FIELDS:
        del FIELDS[name]
        say('del_ok')
    else:
        say_error(f"未定义的代号: {name}", extra={'cmd': 'del', 'code': name})
        say('no_field')


def cmd_clearall():
    n = len(FIELDS)
    if n == 0:
        say('no_data')
        return
    for f in FIELDS.values():
        f['values'] = []
    print(meow(f"喵！已清空 {n} 个代号的数据（槽位保留）"))


def cmd_delall():
    n = len(FIELDS)
    if n == 0:
        say('no_data')
        return
    if input(meow(f"确定要删掉全部 {n} 个代号吗？[y/N]: ")).strip().lower() != 'y':
        say('cancel')
        return
    FIELDS.clear()
    print(meow("喵！所有代号都被收起来啦（可以用 init 恢复默认槽位）"))


def cmd_init():
    init_defaults()
    print(meow(f"喵～已恢复默认槽位（{len(FIELDS)} 个，数据为空），可以重新 set 啦"))


def cmd_gen(state, expr):
    if not expr:
        print(meow('喵？要给猫娘一个表达式哦，比如 gen a+"@"+b'))
        return
    print(meow(LINES['thinking']))
    try:
        values = generate(expr)
    except Exception as e:
        say_error(f"生成失败: {e}", exc=e, extra={'cmd': 'gen', 'expr': expr})
        return

    state['last_values'] = values
    state['last_expr'] = expr
    total = len(values)
    print(f"{pink('表达式:')} {expr}")
    print(f"{pink('猫娘拼出了:')} {cyan(f'{total:,}')} 条喵！")
    if total == 0:
        say('no_data')
        return
    print(pink("预览喵～"))
    for v in values[:10]:
        print(f"    {gold('•')} {v}")
    if total > 10:
        print(soft_pink(f"    ... 还有 {total - 10:,} 条藏在小篮子里"))
    print(soft_pink("    " + LINES['gen_hint']))


def cmd_save(state, path):
    values = state.get('last_values')
    if not values:
        say_error("save 前没有先 gen（无可用数据）", extra={'cmd': 'save'})
        print(meow("喵？还没 gen 呢，先让猫娘拼点什么吧"))
        return
    path = path or "dict.txt"
    seen, count = set(), 0
    try:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            for v in values:
                if v in seen:
                    continue
                seen.add(v)
                f.write(v + '\n')
                count += 1
    except OSError as e:
        say_error(f"写入失败: {e}", exc=e, extra={'cmd': 'save', 'path': path})
        return
    say('saved')
    print(f"    {pink('共')} {cyan(f'{count:,}')} {pink('条 →')} {os.path.abspath(path)}")
    if count < len(values):
        print(soft_pink(f"    {LINES['dedupe']} {len(values) - count:,} 条"))


def cmd_hiss():
    if not os.path.exists(HISS_LOG_PATH):
        print(meow("喵～哈气日志还是空的，猫娘今天心情很好！"))
        return
    try:
        with open(HISS_LOG_PATH, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except OSError as e:
        say_error(f"读取哈气日志失败: {e}", exc=e, extra={'cmd': 'hiss'})
        return
    print(pink(f"📄 哈气日志: {os.path.abspath(HISS_LOG_PATH)}"))
    print(soft_pink(f"   共 {hiss_count()} 条记录"))
    print(hiss_red("─" * 60))
    print(content)
    print(hiss_red("─" * 60))


def cmd_hissclear():
    if not os.path.exists(HISS_LOG_PATH):
        print(meow("喵～哈气日志本来就不存在呢"))
        return
    try:
        os.remove(HISS_LOG_PATH)
    except OSError as e:
        say_error(f"清空哈气日志失败: {e}", exc=e, extra={'cmd': 'hissclear'})
        return
    print(meow(f"喵！哈气日志已经清空啦（原文件: {HISS_LOG_PATH}）"))


def interactive():
    init_defaults()
    banner()
    state = {'last_values': None, 'last_expr': None}

    while True:
        try:
            line = input(render_prompt()).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            say('empty')
            continue

        cmd, _, rest = line.partition(' ')
        cmd_l = cmd.lower()
        known = (
            'quit', 'exit', 'q', 'help', 'h', '?', 'list', 'ls',
            'show', 'def', 'set', 'load', 'reset', 'del', 'rm',
            'clearall', 'delall', 'init',
            'gen', 'save', 'hiss', 'hissclear',
        )
        if cmd_l not in known and re.search(r'[+&]|"', line):
            cmd_gen(state, line)
            continue

        rest = rest.strip()

        if cmd_l in ('quit', 'exit', 'q'):
            break
        elif cmd_l in ('help', 'h', '?'):
            print(HELP)
        elif cmd_l in ('list', 'ls'):
            cmd_list()
        elif cmd_l == 'show':
            cmd_show(rest)
        elif cmd_l == 'def':
            cmd_def(rest)
        elif cmd_l in ('set', 'load'):
            cmd_load(rest)
        elif cmd_l == 'reset':
            cmd_reset(rest)
        elif cmd_l in ('del', 'rm'):
            cmd_del(rest)
        elif cmd_l == 'clearall':
            cmd_clearall()
        elif cmd_l == 'delall':
            cmd_delall()
        elif cmd_l == 'init':
            cmd_init()
        elif cmd_l == 'gen':
            cmd_gen(state, rest)
        elif cmd_l == 'save':
            cmd_save(state, rest)
        elif cmd_l == 'hiss':
            cmd_hiss()
        elif cmd_l == 'hissclear':
            cmd_hissclear()
        else:
            say_error(f"未知命令: {cmd!r}", extra={'cmd': 'unknown', 'input': line})
            say('unknown')

    if hiss_count() > 0:
        print(soft_pink(f"   本次共哈气了 {hiss_count()} 次，已记入 {os.path.abspath(HISS_LOG_PATH)}"))
    print(meow(LINES['bye']))


if __name__ == '__main__':
    interactive()