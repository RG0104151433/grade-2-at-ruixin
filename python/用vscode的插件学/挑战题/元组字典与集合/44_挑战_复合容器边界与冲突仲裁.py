# 第 44 题：复合容器边界与冲突仲裁（第六部分挑战题）
# 所属部分：六、元组、字典与集合；题型：挑战训练。
# 参考：课程课件 `lec6-compound-data-types.pdf`（集合/字典/深浅拷贝与嵌套建模），
# 结合《python基础教程（第三版）》第 4/10 章与《Python编程三剑客》5.3 节，改编自编挑战题。
#
# 先学（挑战题减少解法提示，只明确嵌套隔离、无序边建模与空段切分边界）：
# 1. 深度隔离与多段合并：
#    - 修改含子字典的嵌套配置字典 merged_cfg 时，若要在合并后校验原配置 base_cfg 是否完好无损，
#      必须先用 copy.deepcopy() 保存基准快照与合并起点（浅拷贝 .copy() 会让内层子字典继续串线！）。
# 2. 无向等价关系的合法键建模：
#    - 无向关系 "Alice Bob" 与 "Bob Alice" 代表同一条边，而普通可变集合 {u, v} 不可哈希，不能用作集合元素或字典键；
#    - 使用 frozenset({u, v})（或有序二元组 tuple(sorted((u, v)))）作为键或元素，即可天然合并正反两个方向。
# 3. 显式分隔符切分空字符串的陷阱（跨部分重点）：
#    - 对于 "Dave:" 这样冒号右侧为空的项，s.split(',') 会返回 ['']（含 1 个空字符串元素），而不是 []！
#      收集技能集合时务必过滤掉空字符串，以免误多出 1 个空技能。
#    - 对多个候选人求“全员共同拥有技能”的连续交集时，初值必须从**第 1 个候选人的技能副本**开始，绝不能从空集合 set() 开始交！
#
# 输入（分四段，勿打印输入提示）：
# 第 1 段（基准配置 base_cfg，若干行 "模块|键=整数"，以**空行**终止；可能直接为空行）：
#   同一模块下同一个键若重复出现，以后出现的整数值为准。
# 第 2 段（增量补丁 patch_cfg，若干行 "模块|键=整数增量"，以**空行**终止；可能直接为空行）：
#   整数增量可正可负（如 +5、-3 或 64）；若模块或键不存在则新建并赋初值，否则在原值上累加增量。
# 第 3 段（无向关系，若干行空格分隔的两个人名 "u v"，以**空行**终止；可能直接为空行）：
#   若 u == v（自环）则直接忽略，其余均记为一条有效无向边。
# 第 4 段（最后 2 行，技能匹配仲裁）：
#   - 倒数第 2 行：空格分隔的需求技能标签 req（**可能为空行**或有重复）；
#   - 最后 1 行：若干个以分号 ';' 分隔的候选人条目（**可能为空行**），每条格式为 "姓名:技能1,技能2,..."（技能可能为空或重复）。
#
# 输出与约束（严禁改动已构建好的原 base_cfg；按 exact 严格匹配，限时 2 秒）：
# 1. 第 1 行（深层增量合并与原件隔离校验）：
#    - 若合并后配置为空，输出：EMPTY_CFG | BASE_INTACT=<True/False>
#    - 否则按模块名升序、模块内部按键名升序输出配置内容，格式：
#      <模块1>:<k1=v1,k2=v2> | <模块2>:<...> | BASE_INTACT=<原base_cfg是否与合并前快照完全一致>
# 2. 第 2 行（无向关系归并）：
#    - 若无有效无向边，输出：EDGES=0 TOP=NONE
#    - 否则输出：EDGES=<去重后的无向边条数> TOP=<u1>-<u2>:<出现最多次数>
#      （其中 u1 < u2 按字典序排列；若多条边并列最高频，取 (u1, u2) 字典序最小者）。
# 3. 第 3 行（全员共同技能与紧缺技能）：
#    - 统计全部候选人共同具备的技能（无候选人或交集为空输出 NONE）与“req 中存在但所有候选人加起来都不具备的技能”（为空输出 NONE）；
#    - 各自按字典序升序逗号无空格拼接，输出：COMMON=<...> | MISSING=<...>
# 4. 第 4 行（精准覆盖仲裁）：
#    - 从候选人中找出具备 req 全部技能的人选；若无人满足，输出：BEST=NONE
#    - 否则按“多余技能个数升序、同多余数按姓名字典序升序”选出最优候选人，输出：
#      BEST=<姓名> EXTRA=<多余技能按升序逗号拼接，无多余输出 NONE>
#
# 样例输入：
# auth|timeout=30
# net|retry=3
#
# auth|timeout=+5
# cache|size=64
#
# Alice Bob
# Bob Alice
# Alice Alice
# Carol Bob
#
# py sql
# Alice:py,sql,ml;Bob:py;Carol:sql,py,go;Dave:
#
# 样例输出：
# auth:timeout=35 | cache:size=64 | net:retry=3 | BASE_INTACT=True
# EDGES=2 TOP=Alice-Bob:2
# COMMON=NONE | MISSING=NONE
# BEST=Alice EXTRA=ml
# 说明：base与patch按深拷贝合并且原base不变；Alice-Bob与Bob-Alice归并后出现2次且忽略自环Alice-Alice；Dave无技能故全员交集NONE，Alice和Carol均涵盖py,sql且各多1项，按姓名Alice<Carol。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 第 1 步合并如果只写了 `merged_cfg = base_cfg.copy()`（浅拷贝）就开始累加 `merged_cfg['auth']['timeout'] += 5`，会发生什么错误？
# 2. 为什么解析 `"Dave:"` 时不能直接写 `set(skills_str.split(','))`（会多出什么元素），以及连续求全员共同技能交集时为什么不能从 `common = set()` 开始？
#
# 评测：12 组测试集中在 评测/题库/44.json（重点自测全空输入段、负增量、自环全忽略、空 req、Dave: 无技能、无人满足 BEST=NONE 与紧缺技能 MISSING）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第44题”。
#
# 请在下面写你的代码：
import copy

# 1. 第 1 段：读入基准配置 base_cfg（注意用 setdefault(mod, {}) 直接返回并绑定子字典，值存整数 int 即可，重复键自然覆盖）
base_cfg = {}
while True :
    cur_cfg = input().strip()
    if not cur_cfg :
        break
    module, cfg = cur_cfg.split('|')
    key, val = cfg.split('=')
    base_cfg.setdefault(module.strip(), {})[key.strip()] = int(val.strip()) #####################################

# 保存合并前的基准深拷贝快照与待修改副本 merged_cfg（防止内层子字典共享串线）
base_snapshot = copy.deepcopy(base_cfg)
merged_cfg = copy.deepcopy(base_cfg)

# 第 2 段：读入增量补丁并累加进 merged_cfg（若模块或键不存在则以 0 起步累加）
while True :
    cur_patch = input().strip()
    if not cur_patch :
        break
    module, cfg = cur_patch.split('|')
    key, delta = cfg.split('=')
    mod_dict = merged_cfg.setdefault(module.strip(), {}) ###############################################
    k = key.strip()
    mod_dict[k] = mod_dict.get(k, 0) + int(delta.strip())

base_intact = (base_cfg == base_snapshot)
if not merged_cfg :
    print(f"EMPTY_CFG | BASE_INTACT={base_intact}")
else :
    cfg_parts = []
    for mod in sorted(merged_cfg) : ############################################################3
        kvs = ",".join(f"{k}={merged_cfg[mod][k]}" for k in sorted(merged_cfg[mod]))
        cfg_parts.append(f"{mod}:{kvs}")
    print(f"{' | '.join(cfg_parts)} | BASE_INTACT={base_intact}")

# 2. 第 3 段：用 frozenset({u, v}) 作为不可变无向边键归并正反边，忽略 u == v 的自环
edge_cnt = {}
while True :
    cur_edge = input().strip()
    if not cur_edge :
        break
    u, v = cur_edge.split()
    if u == v :
        continue
    edge_key = frozenset({u, v})
    edge_cnt[edge_key] = edge_cnt.get(edge_key, 0) + 1

if not edge_cnt :
    print("EDGES=0 TOP=NONE")
else :
    # sorted 返回列表：按频次降序，并列时按排好序的人名二元组 tuple(sorted(x[0])) 升序
    top_edge, top_times = sorted(edge_cnt.items(), key = lambda x : (-x[1], tuple(sorted(x[0]))))[0]
    u1, u2 = sorted(top_edge)
    print(f"EDGES={len(edge_cnt)} TOP={u1}-{u2}:{top_times}")

# 3. 第 4 段：读取需求技能集合 req 与各候选人技能集合（切分空串时务必过滤 ''）
req = set(input().split())
cand_line = input().strip()
cands = []
if cand_line :
    for entry in cand_line.split(';') :
        name, skills_str = entry.split(':')
        skills = {s for s in skills_str.split(',') if s}
        cands.append((name.strip(), skills))

# 求全员共同技能（初值从第 1 位候选人的独立副本开始连续求交）与紧缺技能（req - 全员并集）
if not cands :
    common = set()
    all_skills = set()
else :
    common = cands[0][1].copy()
    all_skills = set()
    for _, sk in cands :
        common &= sk
        all_skills |= sk

missing = req - all_skills
print(f"COMMON={','.join(sorted(common)) if common else 'NONE'} | MISSING={','.join(sorted(missing)) if missing else 'NONE'}")

# 4. 超集筛选（req <= sk）并按 (多余技能数, 姓名) 升序仲裁最优人选
matched = [(len(sk - req), name, sk - req) for name, sk in cands if req <= sk]
if not matched :
    print("BEST=NONE")
else :
    _, best_name, extra = sorted(matched)[0]
    print(f"BEST={best_name} EXTRA={','.join(sorted(extra)) if extra else 'NONE'}")

# 思考1：如果只用浅拷贝 `merged_cfg = base_cfg.copy()`，外层字典虽然新建了，但里面的内层模块字典 `'auth': {'timeout': 30}` 依然和 `base_cfg['auth']` 指向同一个对象；执行 `merged_cfg['auth']['timeout'] += 5` 时会把原 `base_cfg['auth']['timeout']` 一并改成 `35`，导致最后的 `BASE_INTACT` 校验失败变成 `False`（还注意原本你写的 `if base_cfg[module][key]:` 在键未写入前直接索引会报 `KeyError`，且配置值是整数不是 `set`，用 `setdefault(module, {})[key] = int(val)` 才稳妥）。
# 思考2：面对 `"Dave:"` 时 `skills_str` 为空串 `""`，而 `"".split(',')` 按显式分隔符会返回 `['']`（含 1 个空字符串），直接转 `set` 会误多出一个 `""` 元素导致技能个数变成 `1` 而非 `0`（须写 `{s for s in skills_str.split(',') if s}` 过滤）；另外连续求交集 `common &= sk` 时如果从空集 `set()` 起步，空集和任何集合求交永远还是空集，所以初值必须取第 1 位候选人的副本 `cands[0][1].copy()`。