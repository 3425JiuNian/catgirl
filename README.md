# 🐾 猫娘字典生成器 · NekoDict v1.0（外挂增强版）

> 一个面向授权安全测试、CTF、账号找回、社工字典构建等合法场景的交互式字典生成器。  
> 核心轻量，外挂扩展；主程序 `maon.py` 无需修改即可动态获得规则引擎、变异引擎、过滤器、画像引导和组合生成能力。

---

## ⚠️ 免责声明

本项目仅限用于**已获授权的安全测试、CTF 竞赛、账号找回、自有系统口令强度评估**等合法场景。  
请勿将本工具用于任何未授权的攻击、撞库、爆破或侵犯他人隐私的行为。  
使用者应自行承担因不当使用产生的一切法律责任。

---

## ✨ 特性亮点

- 🐱 **猫娘主题交互终端**：渐变粉 Logo、错误“哈气日志”、友好提示。
- 🧩 **代号槽位系统**：现填现用，不预存固定字典。
- 🔗 **表达式组合引擎**：`+` 笛卡尔积、`&` 按行对齐、`{}` 内联候选、`~` 可选、`:N` 切片。
- 🧬 **链式变换与变异（`^`）**：
  - 大小写：`cap` / `lower` / `upper` / `title`
  - 中文拼音：`pinyin` / `pyinit`
  - Leet-speak 三级替换：`leet` / `leet2` / `leet3`
  - 日期 20+ 种排列：`date`
  - 经典键盘行走：`keyboard` / `kbd`
- 📜 **Hashcat 规则兼容**：直接读取 `.rule` 文件并批量变异。
- 🎯 **过滤器**：按长度、正则、字符类型要求/排除筛选候选。
- 🧑‍💻 **CUPP 风格画像引导**：问答式收集目标信息，自动灌入槽位并生成表达式；支持 JSON 导入。
- 🧱 **二元词组合**：字段间/字段内两两组合，支持分隔符与大小写模式。
- 📅 **年份混合**：基词前后拼接 4 位/2 位年份，范围可配置。
- 🗃️ **去重保存**：`save` 自动去重并写入文件。
- 🪵 **哈气日志**：异常自动记录堆栈，方便排查。
- 🔌 **外挂式架构**：monkey-patch 动态注入，不修改主程序，按需启用。

---

## 📂 目录结构

```text
项目目录/
├── maon.py              # 核心主程序（原版 v4.1，保持不改）
├── _neko_engine.py      # P0 外挂：Hashcat 规则 + 过滤器
├── _neko_mutations.py   # P1 外挂：基础变换 + Leet/日期/键盘行走
├── _neko_profile.py     # P1 外挂：CUPP 风格画像引导
├── _neko_combo.py       # P2 外挂：二元词组合 + 年份混合 + 统一交互分发
├── run_neko.py          # 启动入口（按顺序挂载所有外挂）
├── requirements.txt     # 可选依赖
└── README.md
```

> 说明：早期独立的 `_neko_transforms.py` 已合并进 `_neko_mutations.py`，避免 `resolve_item` 被多次覆盖导致 `cap` 等基础变换丢失。

---

## 🛠️ 环境与安装

### 1. 环境要求

- Python 3.8+
- 可选依赖：`pypinyin`（仅在使用 `pinyin` / `pyinit` 时安装）

### 2. 安装依赖

```bash
pip install pypinyin
```

或使用 `requirements.txt`：

```text
pypinyin>=0.49.0
```

### 3. 启动方式

**推荐：加载全部外挂**

```bash
python run_neko.py
```

`run_neko.py` 内容：

```python
#!/usr/bin/env python3
import maon
from _neko_engine import install as install_engine
from _neko_mutations import install as install_mutations
from _neko_profile import install as install_profile
from _neko_combo import install as install_combo

if __name__ == '__main__':
    engine = install_engine(maon)
    install_mutations(maon, engine)
    install_profile(maon)
    install_combo(maon, engine)
    maon.interactive()
```

> **加载顺序很重要**：`_neko_combo` 必须最后加载，它会接管 `interactive` 并动态合并 `rules` / `filter` / `profile` / `twoword` / `years` 等命令；否则后加载的外挂会覆盖前一个的交互分发。

**原版启动：仅核心功能**

```bash
python maon.py
```

此时只有原版命令和表达式可用，外挂命令会正常降级（提示未知命令或未定义代号）。

### 4. 环境变量

| 变量 | 说明 | 示例 |
|---|---|---|
| `NO_COLOR` / `DICTGEN_NO_COLOR` | 关闭彩色输出 | `NO_COLOR=1 python run_neko.py` |
| `HISS_LOG` | 自定义哈气日志路径，默认当前目录 `hiss.log` | `HISS_LOG=logs/error.log python run_neko.py` |

---

## 🧭 核心概念

### 1. 代号槽位

字典中的数据不预置，而是存在“代号”里。默认槽位：

| 代号 | 含义 | 代号 | 含义 |
|---|---|---|---|
| `a` | 姓名 | `p` | 弱口令/密码 |
| `b` | 邮箱 | `w` | 常见单词 |
| `c` | 手机号 | `n` | 数字 |
| `d` | 身份证 | `y` | 年份 |
| `e` | 用户名/账号 | `s` | 特殊符号 |
| `L` | 小写字母 | `U` | 大写字母 |

`profile` 画像引导还会使用 `bd`（生日）、`pet`（宠物/伴侣/孩子）、`co`（公司）、`kw`（关键词）等自定义代号。

### 2. 结果流：`last_values`

`gen`、`rules`、`filter`、`twoword`、`years` 都会把最新结果写入会话状态 `last_values`。  
因此可以像管道一样连续加工：

```text
gen → rules → filter → twoword → years → filter → save
```

### 3. 表达式基础语法

| 语法 | 含义 | 示例 | 说明 |
|---|---|---|---|
| `+` | 笛卡尔积 | `gen a+"@"+b` | 所有段全部组合 |
| `&` | 按行对应 | `gen e&"_"&n` | 按索引对齐，字面量重复；按最短字段截断 |
| `"xx"` | 字面量 | `gen a+"_"` | `@`、`_`、`.` 等必须加引号 |
| `{x\|y}` | 内联候选 | `gen "user_"+{1\|2\|3}` | 展开为多个候选 |
| `~x` | 可省略代号 | `gen w+~n` | 在值列表末尾追加空串 `""` |
| `a:b` | 切片 | `gen a:3+s:2` | 只取代号 `a` 的前 `b` 个值 |

**约束**：

- 同一表达式不能混用 `+` 和 `&`。
- 单段组合数超过 `500,000` 会直接报错并写入哈气日志，请拆分表达式或使用 `:N` 切片。
- 切片 `:` 必须写在 `^` 变换之前，例如 `a:3^cap`，写成 `a^cap:3` 会报未知变换。

---

## 📚 功能详解

### 一、槽位与数据管理

#### 1. `list` / `ls`

列出当前所有代号、数据数量和描述。

```text
dict> list
代号      数量      描述
────────────────────────────────────────
a         5         姓名
b         0         邮箱
...
```

#### 2. `show <代号>`

查看指定代号的描述、数量和前 20 个值。

```text
dict> show a
代号: a
描述: 姓名
数量: 5
  1. zhang
  2. san
  ...
```

#### 3. `def <代号> [描述]`

声明新代号或修改已有代号描述（不改变已有数据）。

```text
dict> def city 城市名
dict> def a 姓名
```

代号必须以字母或下划线开头，只能包含字母、数字、下划线。

#### 4. `set <代号>` / `load <代号>`

给代号喂数据。支持三种来源：

1. **手动输入**：逗号或换行分隔，空行结束。
2. **文件读取整行**：每行一个值，自动跳过空行。
3. **文件读取指定列**：可自定义分隔符（不填则自动识别 Tab / 逗号 / 空白），指定列号从 1 开始。

如果代号已有数据，会提示是否覆盖，输入 `y` 确认。

```text
dict> set a
数据从哪里来喵？
  1) 手动输入（逗号或换行分隔）
  2) 从文件读取整行
  3) 从文件读取指定列
选择 [1]: 1
喵～输入值吧（逗号或换行分隔，空行结束）：
  🐾 zhang
  🐾 san
  🐾 
喵～数据喂进去啦！
    a → 2 个值：zhang, san
```

文件指定列示例：

```text
dict> set e
选择 [1]: 3
文件路径喵: users.csv
分隔符(空=自动识别 tab/逗号/空白): ,
列号(1开始): 2
```

#### 5. `reset <代号>`

只清空该代号的数据，保留代号和描述。

```text
dict> reset a
```

#### 6. `del <代号>` / `rm <代号>`

删除整个代号及其数据。

```text
dict> del a
```

#### 7. `clearall`

清空所有代号的数据，但保留槽位。

```text
dict> clearall
```

#### 8. `delall`

删除所有代号，需输入 `y` 确认。可用 `init` 恢复默认槽位。

```text
dict> delall
```

#### 9. `init`

恢复默认槽位（`a/b/c/...`），数据为空。

```text
dict> init
```

#### 10. `save [文件名]`

将 `last_values` 去重后写入文件，默认 `dict.txt`。

```text
dict> save out.txt
喵！字典已经装进小篮子里啦～
    共 120 条 → /path/to/out.txt
    喵～顺手把重复的挑出去啦 8 条
```

#### 11. `hiss` / `hissclear`

查看或清空哈气日志。日志记录每次错误的详细信息与堆栈。

```text
dict> hiss
dict> hissclear
```

#### 12. `help` / `quit`

```text
dict> help
dict> quit
```

---

### 二、表达式组合引擎（`gen`）

#### 1. 笛卡尔积 `+`

```text
dict> set a
zhang
san
dict> set n
2024
2025
dict> gen a+"_"+n
→ zhang_2024, zhang_2025, san_2024, san_2025
```

#### 2. 按行对齐 `&`

```text
dict> set e
admin
root
dict> set n
123
456
dict> gen e&"_"&n
→ admin_123, root_456
```

字面量自动重复；如果字段长度不同，按最短字段截断。

#### 3. 内联候选 `{}`

```text
dict> gen "user_"+{1|2|3}
→ user_1, user_2, user_3
```

#### 4. 可选代号 `~`

```text
dict> gen w+~n
```

如果 `n` 有数据，生成 `w+n` 与 `w` 两种；`~` 会在值末尾追加空串。

#### 5. 切片 `:N`

```text
dict> gen a:3+s:2
```

只取 `a` 前 3 个值和 `s` 前 2 个值参与组合，控制规模。

---

### 三、链式变换与变异（`^`）

语法：`代号:切片^变换1^变换2...`  
变换从左到右链式叠加，切片必须在 `^` 前。

#### 1. 大小写变换

| 变换 | 效果 | 示例 |
|---|---|---|
| `cap` | 首字母大写，其余小写 | `admin → Admin` |
| `lower` | 全小写 | `Admin → admin` |
| `upper` | 全大写 | `admin → ADMIN` |
| `title` | 每词首字母大写 | `john doe → John Doe` |

```text
dict> gen e^cap+"123"
→ Admin123, Root123
```

#### 2. 中文拼音变换

需要安装 `pypinyin`。

| 变换 | 效果 | 示例 |
|---|---|---|
| `pinyin` | 中文转全拼 | `张三 → zhangsan` |
| `pyinit` | 中文转拼音首字母 | `张三 → ZS` |

```text
dict> set a
张三
李四
dict> gen a^pyinit+"_"+e
→ ZS_admin, LS_admin
```

> 说明：拼音函数逐字符判断 CJK 区间，英文/数字字符原样保留。

#### 3. Leet-speak 三级替换

| 变换 | 映射 | 说明 |
|---|---|---|
| `leet` | `a→@ e→3 i→1 o→0 s→$ t→7` | 基础 |
| `leet2` | 在 `leet` 基础上 `i→! s→5` | 扩展 |
| `leet3` | 在 `leet2` 基础上 `a→4 l→1 b→8 g→9 h→#` | 激进 |

```text
dict> set a
password
dict> gen a^leet
→ password, p@ssword, pa$$word, p@ssw0rd, ...（组合展开）
```

**注意**：

- `leet` 是逐字符组合展开，不是只替换成一种。
- 只对映射表内的字母生效；纯数字或 `q/x` 等不在表内的字符原样保留。
- 输入含大写时，`leet` 按小写匹配，基础形态会变成小写；需要大写请链式加 `^cap` 或 `^upper`。
- 单个词组合数超过 2000 时会退化为原样返回，防止爆炸。

#### 4. 日期排列 `date`

解析常见日期格式（`YYYY-MM-DD`、`DD/MM/YYYY`、`DDMMYYYY` 等），生成 20+ 种变体，包括：

- `DDMMYYYY`、`MMDDYYYY`、`YYYYMMDD`
- 分隔符：无、`.`、`-`、`/`、`_`
- 两位年、四位年
- 常见简写：`DDMM`、`MMDD`、`YYYY`、`YY`

```text
dict> set bd
1995-12-15
dict> gen bd^date
→ 15121995, 15.12.1995, 15-12-1995, 19951215, 12151995, ...
```

无法解析的值会原样保留，不丢数据。

#### 5. 键盘行走 `keyboard` / `kbd`

在结果中追加经典键盘行走候选，例如：

```text
qwerty, qwertyuiop, asdfgh, zxcvbn, 1qaz2wsx, qazwsx, qweasd,
1q2w3e4r, zaq12wsx, 123456, 12345678, qwerty123, ...
```

```text
dict> gen a^keyboard
```

注意：`keyboard` 是追加独立候选，不是替换原值。

#### 6. 链式叠加

```text
dict> gen a^date^leet2
dict> gen a^pyinit^upper+"_"+n
dict> gen e^leet3^cap+"!"
```

#### 7. 与 `&` 的兼容性

`leet` / `date` 会展开列表长度，`keyboard` 会追加候选；而 `&` 按索引对齐并按最短字段截断。  
如果需要每个变异结果都完整配对，请用 `+` 而不是 `&`。

---

### 四、Hashcat 规则引擎（`rules`）

#### 1. 命令语法

```text
rules <文件.rule>
```

- 优先对 `last_values` 应用；如果为空，则合并所有字段数据后应用。
- 结果覆盖 `last_values`，可继续 `filter` / `save`。

#### 2. 支持的规则操作

| 操作 | 含义 | 示例 |
|---|---|---|
| `:` | 不操作 | |
| `l` | 全小写 | `Pass → pass` |
| `u` | 全大写 | `pass → PASS` |
| `c` | 首字母大写，其余小写 | `pass → Pass` |
| `C` | 首字母小写，其余大写 | `Pass → pASS` |
| `t` | 大小写互换 | `Pass → pASS` |
| `r` | 反转 | `abc → cba` |
| `d` | 整词重复 | `hi → hihi` |
| `pN` | 重复 N+1 次 | `p1 → hihi` |
| `f` | 正序+倒序 | `ab → abba` |
| `{` | 首字符移到末尾 | `abc → bca` |
| `}` | 末字符移到开头 | `abc → cab` |
| `$X` | 末尾追加字符 X | `$! → pass!` |
| `^X` | 开头添加字符 X | `^1 → 1pass` |
| `[` | 删除首字符 | `abc → bc` |
| `]` | 删除末字符 | `abc → ab` |
| `DN` | 删除位置 N 字符 | |
| `iNX` | 位置 N 插入 X | |
| `oNX` | 位置 N 覆盖为 X | |
| `sXY` | 所有 X 替换为 Y | |
| `'N` | 截取前 N 个字符 | |
| `@X` | 删除所有 X | |
| `zN` | 首字符重复 N 次 | |
| `ZN` | 末字符重复 N 次 | |
| `k` | 交换前两个字符 | |
| `K` | 交换最后两个字符 | |

位置参数使用 `0-9` 和 `A-Z`（base-36，`A=10`）。未实现的操作会静默跳过，不中断整批。

#### 3. 自定义规则文件示例

```text
# my.rule
$1
$!
c $2
l $2024
s@a
```

#### 4. 使用示例

```text
dict> gen a+"_"+n
dict> rules best64.rule
规则文件: best64.rule（64 条）
输入 20 条 → 变异后 1,280 条喵！
```

---

### 五、过滤器（`filter`）

#### 1. 命令语法

```text
filter [选项]
```

对当前 `last_values` 过滤，结果覆盖 `last_values`。

#### 2. 选项

| 选项 | 说明 | 示例 |
|---|---|---|
| `--minlen N` | 最小长度 | `--minlen 8` |
| `--maxlen N` | 最大长度 | `--maxlen 20` |
| `--regex RE` | 正则匹配（`re.search`） | `--regex '^[a-z]+[0-9]{4}$'` |
| `--require=ulds` | 必须包含的类型 | `--require=ud` |
| `--exclude=ulds` | 不能包含的类型 | `--exclude=s` |

字符类型：`u` 大写、`l` 小写、`d` 数字、`s` 特殊符号。

#### 3. 示例

```text
dict> filter --minlen 8 --maxlen 16 --require=ud --exclude=s
过滤前 1,280 条 → 过滤后 240 条喵！
```

---

### 六、CUPP 风格画像引导（`profile`）

#### 1. 交互问答模式

```text
dict> profile
```

按提示输入：

- 姓/名 (`a`)
- 昵称/账号 (`e`)
- 邮箱 (`b`)
- 手机 (`c`)
- 生日 (`bd`)
- 宠物/伴侣/孩子 (`pet`)
- 公司 (`co`)
- 其他关键词 (`kw`)

多个值用空格或逗号分隔；不知道直接回车跳过。

执行后会：

1. 自动把数据写入对应代号槽位；
2. 根据填写的字段生成一组默认表达式，例如：

```text
gen a+"123"
gen a+"!"
gen a^cap+"123"
gen a+"_"+bd
gen a+"_"+bd^date
gen e+"123"
gen a+"_"+e
...
```

#### 2. JSON 导入模式

```text
profile --json target.json
```

JSON 顶层为对象：`代号 → 值列表`。

```json
{
  "a": ["zhang", "san"],
  "e": ["zs"],
  "bd": ["1995-12-15"],
  "pet": ["milo"],
  "co": ["acme"]
}
```

---

### 七、二元词组合（`twoword`）

#### 1. 命令语法

```text
twoword <代号1> <代号2> [选项]
twoword <代号> [选项]
twoword [选项]
```

别名：`twowords`、`2word`。

- `twoword a w`：两个字段所有词对组合。
- `twoword a`：同一字段内部两两组合，默认跳过相同词。
- `twoword`：使用 `last_values` 自组合。

#### 2. 选项

| 选项 | 默认 | 说明 |
|---|---|---|
| `--seps "_-.@"` | `'' _ - . @ # ! 空格` | 自定义分隔符，自动保留空分隔符 |
| `--case none\|basic\|all` | `basic` | 大小写模式 |
| `--allow-same` | 关 | 单池自组合时允许相同词 |
| `--limit N` | `500000` | 最大输出条数 |

大小写模式说明：

- `none`：原样
- `basic`：原样 + 首词大写 + 次词大写 + 双词首大写
- `all`：在 `basic` 基础上再加全小写、全大写

#### 3. 示例

```text
dict> twoword a w --case basic --seps "_."
二元组合来源: a × w
分隔符: ['', '_', '.']    大小写模式: basic
猫娘拼出了: 64 条喵！
    • zhangmilo
    • Zhangmilo
    • zhangMilo
    • ZhangMilo
    • zhang_milo
    ...
```

单字段自组合：

```text
dict> twoword a --seps "_"
```

---

### 八、年份混合（`years`）

#### 1. 命令语法

```text
years [代号...] [选项]
```

别名：`year`、`yearblend`。

- 指定代号：使用这些字段的非空值作为基词。
- 不指定代号：优先使用 `last_values`；若为空，则合并所有非空字段。

#### 2. 选项

| 选项 | 默认 | 说明 |
|---|---|---|
| `--range 1990-2026` | `1990–当前年` | 年份范围 |
| `--years 1995,1998` | — | 指定年份列表（优先于 range） |
| `--seps "_@."` | `'' _ @ . -` | 分隔符，自动保留空分隔符 |
| `--pos after\|before\|both` | `both` | 年份放后面/前面/两边 |
| `--digits 4\|2\|both` | `both` | 四位年/两位年/都要 |
| `--cap` | 关 | 同时生成基词首字母大写变体 |
| `--limit N` | `500000` | 最大输出条数 |

#### 3. 示例

```text
dict> years a --range 1995-2025 --pos after --digits 4 --cap --seps "_"
年份混合来源: a（2 个基词）
年份: 1995–2025（31 年）  位置: after  位数: 4
猫娘拼出了: 124 条喵！
    • zhang1995
    • zhang_1995
    • Zhang1995
    • Zhang_1995
    ...
```

指定年份：

```text
dict> years a --years 1995,1998,2000 --seps "_@"
```

---

## 🚀 典型实战流程

### 场景 1：社工定向字典（画像引导 + 变异 + 过滤）

```text
profile
# 按提示输入：zhang san / zs / 1995-12-15 / milo / acme

gen a+"_"+bd^date
years --range 1995-2025 --pos both --digits both --cap
filter --minlen 6 --maxlen 20
save target_dict.txt
```

### 场景 2：用户名 + 数字 + Hashcat 规则管线

```text
set e
admin
root
user

gen e^cap+"_"+n
rules best64.rule
filter --minlen 8 --require=ud --exclude=s
save out.txt
```

### 场景 3：二元词 + 年份混合

```text
twoword a pet --case basic --seps "_-."
years --range 1990-2026 --pos after --digits both --cap
filter --minlen 8 --require=l
save combo_dict.txt
```

### 场景 4：日期专项

```text
set bd
1995-12-15
1998-06-01

gen bd^date
gen a:3^pyinit+"_"+bd^date
save date_dict.txt
```

### 场景 5：Leet 变异

```text
set a
password
admin
iloveyou

gen a^leet2
filter --minlen 6
save leet_dict.txt
```

---

## ❓ FAQ / 常见问题

### 1. `gen e^cap+"123"` 报“未知变异: cap”

原因：旧版 `_neko_mutations.py` 独立覆盖 `resolve_item` 时只认 `leet/date/keyboard`。  
解决：使用已将基础变换合并进 `_neko_mutations.py` 的版本，并确保 `run_neko.py` 按 `engine → mutations → profile → combo` 顺序加载，不再单独加载旧 `_neko_transforms.py`。

### 2. `leet` 执行后字典没变化

你输入的值里没有命中 leet 映射表的字母（如纯数字 `123`、`111qq`、`xxxx`）。  
`leet` 是“字母→数字/符号”，不是“数字→字母”。请换含 `a/e/i/o/s/t` 等字母的英文词，或改用 `rules`。

### 3. 切片和变换顺序写反

`a^cap:3` 会报未知变换。正确写法是 `a:3^cap`（先切片，后变换）。

### 4. `&` 和 `^leet` / `^date` 一起用结果变少

`leet`/`date` 会展开字段长度，`&` 按最短字段截断。需要完整组合请改用 `+`。

### 5. 拼音变换报 `ImportError`

安装 `pypinyin`：

```bash
pip install pypinyin
```

或改用零依赖的 `cap` / `lower` / `upper` / `title`。

### 6. 输出太大 / 截断提示

- `gen` 单段组合超过 500,000 会直接报错。
- `twoword` / `years` 默认 `--limit 500000`，超出会截断并提示。
- 建议用 `:N` 切片、拆分表达式或调低 `--limit`。

### 7. 直接用 `python maon.py` 外挂命令不可用

外挂未加载。请用 `python run_neko.py` 启动。

---

## 🧩 开发与扩展

### 新增一个 `^` 变换

在 `_neko_mutations.py` 的 `BASE_TRANSFORMS` 中加入单值函数即可：

```python
def _t_shout(v):
    return v.upper() + "!"

BASE_TRANSFORMS['shout'] = _t_shout
```

### 新增一个外挂命令

1. 定义 `def cmd_xxx(state, rest): ...`
2. 挂到 `maon.cmd_xxx = cmd_xxx`
3. 在 `_neko_combo.py` 的统一 `interactive` 的 `extra_cmds` 中注册 `'xxx': maon.cmd_xxx`

这样不需要修改 `maon.py`。

---

## 📄 License

建议在 GitHub 仓库中自行补充 LICENSE 文件（如 MIT / Apache-2.0）。  
使用时请遵守当地法律法规及目标系统的授权范围。
