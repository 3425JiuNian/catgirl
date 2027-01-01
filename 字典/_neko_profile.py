#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""猫娘画像外挂 · CUPP 式问答引导 · 不改 maon.py"""

import json
import os
import re


# ============================================================
# 1. 问答字段定义（参考 CUPP / pydictor 社工字典字段）
# ============================================================

# (代号, 提示语, 是否必填, 默认占位符代号)
PROFILE_QUESTIONS = [
    ('a',   '姓 / 名（空格分隔多个）',         False),
    ('e',   '昵称 / 常用账号名',               False),
    ('b',   '邮箱（空格分隔多个）',            False),
    ('c',   '手机号（空格分隔多个）',          False),
    ('n',   '生日（如 1995-12-15 或 15121995）', False),
    ('w',   '宠物名 / 伴侣名 / 孩子名（空格分隔）', False),
    ('p',   '公司 / 组织名',                   False),
    ('s',   '其他关键词（爱好、球队、口头禅等，空格分隔）', False),
]


def _split_values(raw):
    """按空格/逗号拆分，保留原值顺序。"""
    return [p for p in re.split(r'[\s,，]+', raw.strip()) if p]


# ============================================================
# 2. 从画像生成一组可用的默认表达式
# ============================================================

def build_expressions(collected):
    """根据收集到的字段，生成一组“大概率有效”的表达式。"""
    exprs = []
    has_a = 'a' in collected and collected['a']
    has_e = 'e' in collected and collected['e']
    has_n = 'n' in collected and collected['n']
    has_w = 'w' in collected and collected['w']
    has_p = 'p' in collected and collected['p']
    has_s = 's' in collected and collected['s']

    # 核心：姓名 + 数字 / 符号
    if has_a:
        exprs.append('a+"123"')
        exprs.append('a+"!"')
        exprs.append('a^cap+"123"')
        exprs.append('a^cap+"!"')
        exprs.append('a^upper+"123"')
    # 姓名 + 生日
    if has_a and has_n:
        exprs.append('a+"_"+n')
        exprs.append('a+"@"+n')
    # 昵称/账号 + 数字
    if has_e:
        exprs.append('e+"123"')
        exprs.append('e^cap+"123"')
        exprs.append('e+"!"')
    # 姓名 + 昵称
    if has_a and has_e:
        exprs.append('a+"_"+e')
        exprs.append('a+"."+e')
    # 宠物/关键词 + 数字
    if has_w:
        exprs.append('w+"123"')
        exprs.append('w+"!"')
    if has_p:
        exprs.append('p+"123"')
        exprs.append('p+"!"')
    if has_s:
        exprs.append('s+"123"')
    # 姓名 + 关键词
    if has_a and has_s:
        exprs.append('a+"_"+s')

    # 去重保序
    seen, out = set(), []
    for e in exprs:
        if e not in seen:
            seen.add(e)
            out.append(e)
    return out


# ============================================================
# 3. 挂载到 maon
# ============================================================

def install(maon):
    def cmd_profile(state, rest):
        """profile [--json <文件>]：问答收集，或从 JSON 导入。"""
        # 支持 JSON 导入（Pawpy 风格）
        if rest and rest.startswith('--json'):
            parts = rest.split()
            if len(parts) < 2:
                print(maon.meow("喵？用法: profile --json <文件.json>"))
                return
            path = parts[1]
            if not os.path.exists(path):
                maon.say_error(f"JSON 文件不存在: {path}", extra={'cmd': 'profile', 'path': path})
                return
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except Exception as e:
                maon.say_error(f"读取 JSON 失败: {e}", exc=e, extra={'cmd': 'profile', 'path': path})
                return
            if not isinstance(data, dict):
                maon.say_error("JSON 顶层必须是一个对象（代号 → 值列表）",
                               extra={'cmd': 'profile', 'path': path})
                return
            collected = {}
            for code, vals in data.items():
                if isinstance(vals, str):
                    vals = [vals]
                if not isinstance(vals, list):
                    continue
                collected[code] = [str(v) for v in vals if str(v).strip()]
            _apply_profile(maon, state, collected, source=f"JSON({os.path.basename(path)})")
            return

        # 交互式问答
        print(maon.meow("喵～猫娘来问几个问题，不知道的直接回车跳过就好（空白不填）"))
        print(maon.soft_pink("   每个问题可用空格或逗号分隔多个值"))
        collected = {}
        for code, prompt, _required in PROFILE_QUESTIONS:
            try:
                raw = input(maon.meow(f"  {prompt}: ")).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not raw:
                continue
            vals = _split_values(raw)
            if vals:
                collected[code] = vals

        if not collected:
            maon.say('empty')
            return

        _apply_profile(maon, state, collected, source='交互问答')

    def _apply_profile(maon, state, collected, source):
        # 写入 FIELDS
        for code, vals in collected.items():
            if code not in maon.FIELDS:
                maon.FIELDS[code] = {'desc': f'画像·{code}', 'values': []}
            maon.FIELDS[code]['values'] = vals

        # 生成默认表达式
        exprs = build_expressions(collected)
        state['profile_exprs'] = exprs

        print(maon.pink(f"画像来源: {source}"))
        print(maon.pink("已灌入代号: "))
        for code in sorted(collected):
            vals = collected[code]
            preview = ', '.join(vals[:5]) + (' ...' if len(vals) > 5 else '')
            print(f"    {maon.cyan(code)} → {len(vals)} 个值：{preview}")

        if exprs:
            print(maon.pink("猫娘给你准备了一组默认表达式喵（可直接 gen）: "))
            for i, e in enumerate(exprs, 1):
                print(f"    {maon.gold(f'{i}.')} gen {e}")
        else:
            print(maon.soft_pink("   字段太少，没生成默认表达式；试试多填几个字段喵"))
        print(maon.soft_pink("   提示：可以继续 set/def 补充数据，或直接 gen 上面的表达式"))

    maon.cmd_profile = cmd_profile

    # ---- 扩展 interactive：把 profile 加入命令分发 ----
    orig_interactive = maon.interactive

    def interactive():
        maon.init_defaults()
        maon.banner()
        state = {'last_values': None, 'last_expr': None, 'profile_exprs': []}
        extra_cmds = {
            'profile': maon.cmd_profile,
        }

        while True:
            try:
                line = input(maon.render_prompt()).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not line:
                maon.say('empty')
                continue

            cmd, _, rest = line.partition(' ')
            cmd_l = cmd.lower()
            rest = rest.strip()

            if cmd_l in ('quit', 'exit', 'q'):
                break
            if cmd_l in extra_cmds:
                extra_cmds[cmd_l](state, rest)
                continue

            known = (
                'help', 'h', '?', 'list', 'ls', 'show', 'def', 'set', 'load',
                'reset', 'del', 'rm', 'clearall', 'delall', 'init',
                'gen', 'save', 'hiss', 'hissclear',
            )
            if cmd_l not in known and re.search(r'[+&]|"', line):
                maon.cmd_gen(state, line)
                continue

            if cmd_l in ('help', 'h', '?'):
                print(maon.HELP)
            elif cmd_l in ('list', 'ls'):
                maon.cmd_list()
            elif cmd_l == 'show':
                maon.cmd_show(rest)
            elif cmd_l == 'def':
                maon.cmd_def(rest)
            elif cmd_l in ('set', 'load'):
                maon.cmd_load(rest)
            elif cmd_l == 'reset':
                maon.cmd_reset(rest)
            elif cmd_l in ('del', 'rm'):
                maon.cmd_del(rest)
            elif cmd_l == 'clearall':
                maon.cmd_clearall()
            elif cmd_l == 'delall':
                maon.cmd_delall()
            elif cmd_l == 'init':
                maon.cmd_init()
            elif cmd_l == 'gen':
                maon.cmd_gen(state, rest)
            elif cmd_l == 'save':
                maon.cmd_save(state, rest)
            elif cmd_l == 'hiss':
                maon.cmd_hiss()
            elif cmd_l == 'hissclear':
                maon.cmd_hissclear()
            else:
                maon.say_error(f"未知命令: {cmd!r}", extra={'cmd': 'unknown', 'input': line})
                maon.say('unknown')

        if maon.hiss_count() > 0:
            print(maon.soft_pink(f"   本次共哈气了 {maon.hiss_count()} 次，已记入 {os.path.abspath(maon.HISS_LOG_PATH)}"))
        print(maon.meow(maon.LINES['bye']))

    maon.interactive = interactive

    # ---- 追加 HELP ----
    maon.HELP += """
【画像引导】喵～（CUPP 式问答，P1 外挂）
────────────────────────────────────────
  profile                  交互问答，自动填充代号并给出默认表达式
  profile --json <文件>    从 JSON 导入画像（代号 → 值列表）

  问答字段：姓名(a) / 昵称(e) / 邮箱(b) / 手机(c) / 生日(n)
           宠物/伴侣/孩子(w) / 公司(p) / 关键词(s)
  空回答直接回车跳过，多个值用空格或逗号分隔。

  典型流程喵～
  ────────────────────────────────────────
  profile → 按提示回答 → 按提示复制 gen 表达式 → save
"""
    return maon