# ============================================================
# 3. install(maon)：挂载命令到 maon 模块
# ============================================================

def install(maon):
    # ---- 保存原始引用 ----
    orig_cmd_gen = maon.cmd_gen
    orig_cmd_save = maon.cmd_save

    # ---- rules 命令 ----
    def cmd_rules(state, rest):
        if not rest:
            print(maon.meow("喵？用法: rules <文件.rule>，例如 rules best64.rule"))
            return
        try:
            rules = load_rules(rest)
        except Exception as e:
            maon.say_error(f"读取规则失败: {e}", exc=e, extra={'cmd': 'rules', 'path': rest})
            return
        if not rules:
            print(maon.meow("喵…规则文件是空的"))
            return

        base = state.get('last_values')
        if not base:
            # 没有 gen 结果时，对当前所有字段数据做变异
            base = []
            for f in maon.FIELDS.values():
                base.extend(f['values'])
        if not base:
            maon.say('no_data')
            return

        new_vals = apply_rules(base, rules)
        state['last_values'] = new_vals
        state['last_expr'] = f"rules({os.path.basename(rest)}, {len(rules)}条)"
        print(maon.pink(f"规则文件: {rest}（{len(rules)} 条）"))
        print(maon.pink(f"输入 {len(base):,} 条 → 变异后 ") + maon.cyan(f"{len(new_vals):,} 条喵！"))
        for v in new_vals[:10]:
            print(f"    {maon.gold('•')} {v}")
        if len(new_vals) > 10:
            print(maon.soft_pink(f"    ... 还有 {len(new_vals) - 10:,} 条"))
        print(maon.soft_pink("    输入 save [文件名] 保存，或继续 gen/rules 叠加喵"))

    # ---- filter 命令 ----
    def cmd_filter(state, rest):
        tokens = rest.split() if rest else []
        spec = FilterSpec()
        unknown = spec.from_args(tokens)
        if unknown:
            maon.say_error(f"未知过滤参数: {' '.join(unknown)}",
                           extra={'cmd': 'filter', 'args': unknown})
            return

        values = state.get('last_values')
        if not values:
            maon.say_error("filter 前没有 gen/rules 结果", extra={'cmd': 'filter'})
            print(maon.meow("喵？先 gen 或 rules 让猫娘拼出东西，再 filter"))
            return

        filtered = spec.apply(values)
        state['last_values'] = filtered
        print(maon.pink(f"过滤前 {len(values):,} 条 → 过滤后 ") + maon.cyan(f"{len(filtered):,} 条喵！"))
        if not filtered:
            maon.say('no_data')
            return
        for v in filtered[:10]:
            print(f"    {maon.gold('•')} {v}")
        if len(filtered) > 10:
            print(maon.soft_pink(f"    ... 还有 {len(filtered) - 10:,} 条"))
        print(maon.soft_pink("    输入 save [文件名] 保存喵"))

    # ---- save 前置自动 filter（可选）----
    # 如果用户先 gen 再 filter 再 save，filter 已经改了 last_values，
    # 所以 save 不需要改。这里只保留原 save。

    # ---- 挂载到 maon ----
    maon.cmd_rules = cmd_rules
    maon.cmd_filter = cmd_filter

    # ---- 扩展命令分发：把 rules / filter 加入 known ----
    orig_interactive = maon.interactive

    def interactive():
        # 临时把新命令加入 known 集合的办法：直接包一层 input 循环太重。
        # 改为在 maon 的 interactive 里，known 是局部变量，无法从外部改。
        # 所以这里用最简单的方式：monkey-patch cmd_gen 之后，
        # 通过替换 maon.interactive 的 known 判断逻辑来实现。
        # 实际上 known 集合在 interactive 函数体内硬编码，外部无法注入。
        # 解法：给 maon 打一个 patch，让未知命令先查我们注册的命令。
        return _patched_interactive()

    def _patched_interactive():
        maon.init_defaults()
        maon.banner()
        state = {'last_values': None, 'last_expr': None}
        extra_cmds = {'rules': maon.cmd_rules, 'filter': maon.cmd_filter}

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
            # 先查外挂命令
            if cmd_l in extra_cmds:
                extra_cmds[cmd_l](state, rest)
                continue

            # 其余全部交给原 interactive 的分发逻辑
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
            print(maon.soft_pink(f"   本次共哈气了 {maon.hiss_count()} 次，已记入 {maon.os.path.abspath(maon.HISS_LOG_PATH)}"))
        print(maon.meow(maon.LINES['bye']))

    maon.interactive = interactive

    # ---- 追加 HELP ----
    maon.HELP += """
【Hashcat 规则】喵～（P0 外挂）
────────────────────────────────────────
  rules <文件.rule>    读取 .rule 文件并应用到当前字典
                       支持 l u c C t r d p f { } $ ^ [ ] D i o s ' @ z Z k K
                       位置参数用 0-9 / A-Z（base-36），未实现的规则静默跳过

【过滤器】喵～（P0 外挂）
────────────────────────────────────────
  filter [选项]        对当前 gen/rules 结果做过滤
    --minlen N         最小长度
    --maxlen N         最大长度
    --regex REGEX      正则匹配（search 语义）
    --require=ulds     必须包含的类型：u大写 l小写 d数字 s特殊
    --exclude=ulds     不能包含的类型

典型流程喵～
────────────────────────────────────────
  gen a+"@"+b          → rules best64.rule → filter --minlen 8 --require=ud → save
"""
    return maon