#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""猫娘变换外挂 · 不改 maon.py"""

TRANSFORMS = {}

def _cap(v):    return v[:1].upper() + v[1:] if v else v
def _lower(v):  return v.lower()
def _upper(v):  return v.upper()
def _title(v):  return v.title()

def _cjk(ch):   return '\u4e00' <= ch <= '\u9fff'

def _pinyin(v):
    from pypinyin import lazy_pinyin          # 延迟导入，缺失时清晰报错
    return ''.join(lazy_pinyin(ch)[0] if _cjk(ch) else ch for ch in v)

def _pyinit(v):
    from pypinyin import lazy_pinyin
    return ''.join(lazy_pinyin(ch)[0][0] if _cjk(ch) else ch for ch in v)

TRANSFORMS.update({
    'cap': _cap, 'lower': _lower, 'upper': _upper,
    'title': _title, 'pinyin': _pinyin, 'pyinit': _pyinit,
})


def install(maon):
    orig_resolve = maon.resolve_item

    def resolve(item):
        if item[0] != 'field':
            return orig_resolve(item)
        raw = item[1]
        if '^' not in raw:
            return orig_resolve(item)

        head, *trans = raw.split('^')
        vals, is_var = orig_resolve(('field', head))   # ~ 和 : 交给原函数

        for t in trans:
            fn = TRANSFORMS.get(t)
            if fn is None:
                raise ValueError(
                    f"未知变换: {t}（可用: {', '.join(TRANSFORMS)}；"
                    f"切片须写在 ^ 前，如 a:3^cap）"
                )
            try:
                vals = [fn(v) for v in vals]
            except ImportError as e:
                raise ValueError(str(e))

        return vals, is_var

    maon.resolve_item = resolve

    maon.HELP += """
【变换】喵～（^ 链式，写在代号后）
────────────────────────────────────────
  a^cap      首字母大写     a^upper   全部大写
  a^lower    全部小写       a^title   每词首字母大写
  a^pinyin   中文转全拼     a^pyinit  中文转拼音首字母
  链式: a^pyinit^upper        切片: a:3^cap（先切后变）
  拼音需要: pip install pypinyin
"""
    return maon
