# 第 37 题：一维记录解析与密码报表（第五部分阶段综合）
# 所属部分：五、字符串与序列处理；题型：阶段综合（考场函数模板补全 + 主流程串联）。
# 参考：课程课件 `lec3`、`lec6-compound-data-types.pdf`（一维分隔数据解析、格式化对齐表格、`jieba` 概念），
# 结合《Python语言程序设计基础（第3版）》（嵩天等）第 3/6/8 章，
# 对标《往年题/23级 pretest.pdf》第 12 题《文本分析与凯撒加密》与《往年题/python.docx》5.4～5.5，改编综合题。
#
# 先学（本节整合第一至五部分字符串与序列剩余知识点，均标明参数、返回类型与含义）：
# 1. 凯撒移位密码原理（对标 23 级 pretest 第 12 题）：
#    - 将单词每个字符的 ord() 码（返回 int）累加再对 26 取余（sum % 26），可得循环移位量 shift。
#    - 单个英文字母循环右移 shift 位（支持正负及大于 26 的移位）：
#      * 先求相对起点：大写字母基准为 ord('A')，小写字母基准为 ord('a')；
#      * 新编码 = (ord(ch) - base + shift) % 26 + base，再用 chr(...) 转回单个字符 str；
#      * 注意对非字母字符（数字、空格、标点等）原样保留。
# 2. 字符串对齐、大小写与分割拓展方法（⚠️ 以下方法均不改原串，全部返回新字符串 str 或对应列表/元组）：
#    - 大小写拓展（无参数，返回新 str）：
#      * s.capitalize() -> str：只把整串第 1 个字符变大写、其余全变小写（区别于 .title() 每个单词首字母大写）；
#      * s.swapcase() -> str：大写变小写、小写变大写（如 "PyThOn".swapcase() -> "pYtHoN"）。
#    - 独立对齐与补零（返回新 str；除了用 format()，单串填充也可直接调方法）：
#      * s.ljust(width, fillchar=' ') / s.rjust(width, fillchar=' ') -> str：左对齐/右对齐到最小宽度 width（默认填空格，不截断超长串）；
#      * s.zfill(width) -> str：在左侧用 '0' 补齐到 width 位，若带 '+'/'-' 符号则自动把 '0' 补在符号后面（如 "-42".zfill(6) -> "-00042"）。
#    - 三段式切分与行切分：
#      * s.partition(sep) / s.rpartition(sep) -> tuple(3 个 str)：按首次/末次出现的 sep 切一次，返回三元组 (左段, sep, 右段)；找不到 sep 时分别返回 (s, '', '') 或 ('', '', s)，不会报错；
#      * s.splitlines(keepends=False) -> list[str]：按换行符（\n、\r\n 等）切分为每行组成的列表，keepends=True 时保留行尾换行符。
# 3. 序列查表、一维数据解析与格式对齐（课件 lec3 / lec6）：
#    - 序列统一查表思路：除列表/元组下标外，对等长固定标签也可用字符串切片查表（课件例：week_str = "MonTueWedThuFriSatSun"，day(1~7) 对应 week_str[(day-1)*3 : day*3]）。
#    - str.format() / f-string 对齐组合：如 "{:<10}|{:^10}|{:>4d}|{}".format(a, b, c, d) -> str（整数右对齐 d 不能传浮点数；^ 居中差额奇数时左少 1、右多 1）。
#    - 统一替换数字为 '*'：可构造含 "0123456789" -> "**********" 的映射表配合 translate(table) -> str，也可使用 string.digits。
# 4. 中文文本分词概念拓展（课件 lec6 选修认知，本题暂不调用第三方库）：
#    - Python 处理中文文本常用第三方库 jieba，提供三种核心分词模式（均返回分词后的字符串列表 list[str]）：
#      ① 精确模式 jieba.lcut(s) -> list[str]：最常用，精确切开无冗余；
#      ② 全模式 jieba.lcut(s, cut_all=True) -> list[str]：把句子中所有可能成词的组合都扫出来，速度最快但有冗余；
#      ③ 搜索引擎模式 jieba.lcut_for_search(s) -> list[str]：在精确模式基础上对长词再次切分，适合检索建索引。
#
# 输入（分两段，勿打印输入提示）：
# 第 1 行：一个非空纯英文字母密钥单词 key_word（如 Tuesday）。
# 第 2 行起（若干行员工考核记录，最后以一个**空行**终止读入）：
#   - 合法记录应由英文竖线 '|' 分隔为恰好 3 段（姓名 | 部门编号 | 整数分数），允许各段前后有多余空白；
#   - 合法要求：去空白后姓名非空、部门编号非空、且分数可解析为 [0, 100] 之间的整数（含 0 和 100）。
#
# 输出与约束（禁止使用字典 dict、集合 set；不得改动 caesar_shift 函数名和参数表；按 exact 严格匹配，限时 2 秒）：
# 1. 请先补全下方函数 caesar_shift(text, shift)：
#    接收字符串 text 与整数偏移 shift，仅对英文字母按各自大小写字母表循环后移 shift 位，非字母字符不变，返回加密后的新字符串 str。
# 2. 第 1 行（密钥偏移与记录统计）：算出 key_word 各字符编码之和对 26 取余记作 shift；统计空行前读入的有效记录数 valid_cnt 与无效记录数 bad_cnt，输出：
#    SHIFT=<shift> VALID=<valid_cnt> BAD=<bad_cnt>
# 3. 报表明细部分（紧跟第 1 行之后）：
#    - 若 valid_cnt == 0，仅再输出 1 行：EMPTY_REPORT（程序到此结束，勿再输出汇总行）。
#    - 若 valid_cnt > 0，将全部有效记录按“分数降序；同分按清洗后姓名字典序升序”排序后逐行输出，共 valid_cnt 行：
#      * 每一行输出前先把部门编号中所有十进制数字替换为 '*'（其余字符不动）；
#      * 按 [<姓名:左对齐占10格>|<脱敏部门:居中占10格>|<分数:右对齐占4格>|<对清洗后姓名调用caesar_shift的密文>] 输出。
# 4. 最后 1 行（仅当 valid_cnt > 0 时输出）：
#    输出 AVG=<所有有效分数平均值保留2位小数> NAMES=<按上述排序后顺序用 '/' 无空格拼接的全部姓名>
#
# 样例输入：
# Tuesday
#   Alice | dev-01 | 95  
# Bob | ops9 | bad
# Carol | qa-2 | 95
#   | sec1 | 80
#
#
# 样例输出：
# SHIFT=7 VALID=2 BAD=2
# [Alice     |  dev-**  |  95|Hspjl]
# [Carol     |   qa-*   |  95|Jhyvs]
# AVG=95.00 NAMES=Alice/Carol
# 说明："Tuesday" 编码和 735%26=7；Bob 分数非法、第4条姓名为空均计入 BAD；Alice 与 Carol 同分按姓名字典序排列，部门数字脱敏为'*'。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 如果某条记录是 "Alice | dev-1 | 95 | extra"（含 3 个竖线）或 "Alice |   | 80"，分别会在哪个校验条件被归入 BAD？
# 2. 为什么第 3 步中即使两个部门脱敏后都变成 "qa-*"、或两个人姓名相同，排行顺序依然稳定且清晰？如果要求名字列超过 10 个字符就自动截断前 10 位，格式说明符应怎么改？
#
# 评测：12 组测试集中在 评测/题库/37.json（重点自测全无效记录、0/100 边界分、同分姓名排序、部门不含数字/全数字及 shift=0）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第37题”。
#
# -------- 请先补全下方函数体，再在下方完成主程序 --------
def caesar_shift(text, shift):
    # 请在下面写你的代码，返回加密后的新字符串 str：
    encrypted = ""
    for c in text :
        if c.islower() or c.isupper() :
            base = ord('a') if c.islower() else ord('A')
            cur = chr((ord(c) - base + shift) % 26 + base)
        else :
            cur = c
        encrypted += cur
    return encrypted


# 请在下面继续写主程序：
key_word = input().strip()
shift = 0
for c in key_word :
    shift += ord(c)
shift %= 26

log = []
refined_log = []
total_log = 0
bad = 0
while True :
    cur = input()
    if not cur :
        break
    log.append(cur)
    total_log += 1
for tmp in log :
    # 要确认长度再解包
    part = tmp.split('|')
    if len(part) != 3 :
        bad += 1
        continue
    Name, Sector, Point = tmp.split('|')
    name = Name.strip()
    sector = Sector.strip()
    point = Point.strip()
    if not name or not sector or not (point.isdecimal() and point.isascii()) or not 0 <= int(point) <= 100 :
        bad += 1
        continue
    refined_log.append([name, sector, int(point)])
refined_log.sort(key=lambda x: (-x[2], x[0]))

print(f"SHIFT={shift} VALID={total_log - bad} BAD={bad}")

if not refined_log :
    print("EMPTY_REPORT")
else :
    table = str.maketrans("0123456789", "**********")
    total_point = 0
    names = []
    for cur in refined_log :
        cur_shift = 0
        for c in key_word :
            cur_shift += ord(c)
        cur_shift %= 26
        print(f"[{cur[0]:10}|{cur[1].translate(table):^10}|{int(cur[2]):4}|{caesar_shift(cur[0], cur_shift)}]")
        total_point += int(cur[2])
        names.append(cur[0])

    print(f"AVG={total_point / (total_log - bad):.2f} NAMES={'/'.join(names)}")

# 思考1："Alice | dev-1 | 95 | extra" 含 3 个竖线，split('|') 后长度为 4，会在段数校验 `len(part) != 3` 处被拦截归入 BAD（避免解包报错）；"Alice |   | 80" 切分后虽然有 3 段，但中间段 `.strip()` 后变成空串 `""`，会在非空校验 `not sector` 处被拦截归入 BAD。
# 思考2：排序关键字 `(-x[2], x[0])` 只依赖分数与清洗后姓名（脱敏仅在输出时进行），且 Python 的 `list.sort()` 采用稳定排序，即使分数和姓名都相同也会严格保持输入先后顺序；若要求超长名字自动截断前 10 位，应将格式说明符改为 `{cur[0]:<10.10}`（`.10` 控制最大截断长度，`10` 保证不足时补齐 10 格）。