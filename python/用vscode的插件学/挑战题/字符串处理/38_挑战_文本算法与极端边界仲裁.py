# 第 38 题：文本算法与极端边界仲裁（第五部分阶段挑战）
# 所属部分：五、字符串与序列处理；题型：阶段挑战（考场短题干算法拆解）。
# 参考：课程课件 `lec3`、`lec6-compound-data-types.pdf`，
# 结合《Python语言程序设计基础（第3版）》第 3/6 章与《python基础教程（第三版）》第 2/3 章，
# 对标《往年题/23级 pretest.pdf》第 8 题《Roman Numerals》、第 10 题《回文》与《往年题/python.docx》`find_offset`，改编挑战题。
#
# 先学（挑战题减少解法提示，只明确罗马数字规则、字符编码与序列比较边界，均标明返回类型）：
# 1. 序列字典序比较、ASCII 判断与字符串拼接惯用法：
#    - 序列比较（str / tuple / list 通用，返回 bool）：比较 "ab" < "aba" 或 [1, 2] < [1, 3] 时，从下标 0 起逐位比较元素的大小（字符串按每个字符的 ord() 比较，如 "Z" < "a" 为 True）；若前缀完全相同，则较短的序列更小。
#    - s.isascii() -> bool（无参数）：判断字符串是否全部由 ASCII 字符（编码 0～127，含英文字母、数字、常见英文标点与空白）组成，空串也返回 True。
#      ⚠️ 注意：s.isalpha() 和 s.isalnum() 会把中文汉字等非 ASCII 字母也判定为 True；若题目严格限定“仅英文/ASCII 字母数字”，需与 isascii() 配合或显式判断编码范围。
#    - 不可变字符串的高效构造：循环内频繁 res += ch 会不断拷贝生成新串；通常把字符或片段先 append() 进列表，最后用 "".join(parts) -> str 一次拼成完整字符串。
# 2. 罗马数字基础（对标 23 级 pretest 第 8 题）：
#    - 仅使用 7 个大写符号：I=1, V=5, X=10, L=50, C=100, D=500, M=1000。
#    - 通常大数在左小数在右、直接累加；但有 6 种左减特例（如 IV=4, IX=9, XL=40, XC=90, CD=400, CM=900）：
#      提示（思考方向）：当某个符号代表的数值“小于”它右边紧邻符号代表的数值时，应当怎么处理当前符号？
# 3. 连续片段扫描与循环移位校验边界：
#    - 用循环做“相邻同字符分组统计”时，通常需要维护“当前字符”与“连续计数”两个状态，务必注意循环结束后还有最后一段要收尾输出。
#    - 求纯小写串 plain 到 cipher 的统一右移偏移量 k（0 <= k < 26）时：每个位置 i 的差值均须按模 26 同余（如 'z' 到 'b' 的 (ord('b') - ord('z')) % 26 == 2）。
#
# 输入（严格 4 行，注意第 1 行可能为空行，请用 4 次 input() 逐行读入，勿打印输入提示）：
# 第 1 行：原始文本 raw_s（长度 0～200，**可能为空行**或全由空格与标点组成，含大小写字母与数字）。
# 第 2 行：待压缩的非空无空格字符串 text（长度 1～200，区分大小写）。
# 第 3 行：一个合法的罗马数字大写字符串 roman（表示整数范围 1～3999）。
# 第 4 行：两个空格分隔的等长非空全小写英文字母串 plain cipher（长度 1～100）。
#
# 输出与约束（禁止使用字典 dict、集合 set、正则表达式 re 或 itertools；按 exact 严格匹配，限时 2 秒）：
# 1. 第 1 行（归一化回文检测）：只保留 raw_s 中的英文字母与数字（忽略空格与标点）并将字母统一转为小写，记作 clean_s；
#    判断 clean_s 是否正读反读完全一致（空串与单字符均视为回文 YES），按 <YES/NO> <clean_s 或为空时输出 EMPTY> 输出。
# 2. 第 2 行（游程长度编码 RLE）：将 text 中连续相同的字符合并为“该字符 + 连续出现次数”（即使只出现 1 次也必须输出数字 1，例如 "aaabcc" -> "a3b1c2"），直接输出压缩串。
# 3. 第 3 行（罗马数字转整数）：输出 roman 对应的十进制整数。
# 4. 第 4 行（统一凯撒偏移判定）：检验是否存在唯一的循环右移量 k（0 <= k < 26），使得 plain 中每一个字母右移 k 位后都恰好变成 cipher 同位置字母；
#    若存在输出该整数 k（0～25），若不存在（各地偏移不一致）输出 -1。
#
# 样例输入：
# A man, a plan, a canal: Panama!
# aaabcc
# MCMIV
# abc def
#
# 样例输出：
# YES amanaplanacanalpanama
# a3b1c2
# 1904
# 3
# 说明：清洗后全小写回文故 YES；"aaabcc" 压缩为 a3b1c2；MCMIV=1000+(1000-100)+(5-1)=1904；'a'->'d','b'->'e','c'->'f' 统一右移 3。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 在第 2 步游程压缩时，如果只在“遇到与前一个不同字符”时把上一段写入结果，循环结束后为什么会漏掉最后一段（如 "aaabcc" 漏掉 "c2"）？
# 2. 为什么不使用字典 dict 也能用“左小则减、否则加”的规律一次扫描完成罗马数字转换？试口述 "MCMIV" 逐字符的加减过程。
#
# 评测：12 组测试集中在 评测/题库/38.json（重点自测空行/全标点回文、大小写混合 RLE、1 字符 RLE、3999 MMMCMXCIX 与跨越 z->a 偏移）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第38题”。
#
# 请在下面写你的代码：
raw = input().strip()
text = input()
roman = input()
plain, cipher = input().split()

cleaning = []
for c in raw :
    if c.isascii() :
        if c.isalpha() :
            cleaning.append(c.lower())
        elif c.isalnum() :
            cleaning.append(c)
        else :
            continue
clean = "".join(cleaning)
print("YES" if cleaning[::-1] == cleaning else "NO", clean if clean else "EMPTY")

compress = []
cnt = 1
cur = text[0]
for i in range(len(text)) :
    if i > 0 :
        if text[i] != text[i - 1] :
            compress.append(cur)
            compress.append(str(cnt))
            cnt = 1
            cur = text[i]
        else :
            cnt += 1
    if i == len(text) - 1 :
        compress.append(cur)
        compress.append(str(cnt))
print(''.join(compress))

table = str.maketrans("IVXLCDM", "abcdefg")
cal_roman = roman.translate(table)
result = 0
for i in range(len(cal_roman)) :
    worth = 10 ** ((ord(cal_roman[i]) - ord('a')) // 2) * (1 if (ord(cal_roman[i]) - ord('a')) % 2 == 0 else 5)
    if i + 1 < len(roman) :
        if cal_roman[i] < cal_roman[i + 1] :
            result -= worth
        else :
            result += worth
    else :
        result += worth
print(result)

dif = -1
for i in range(len(plain)) :
    if dif != -1 and (ord(cipher[i]) - ord(plain[i])) % 26 != dif :
        dif = -1
        break
    else :
        dif = (ord(cipher[i]) - ord(plain[i])) % 26
print(dif)

# 思考1：因为游程压缩是在“发现当前字符与上一段字符不同”的切换边界才把上一段提交写入结果，而字符串的最后一段后面已经没有新字符能触发这种切换（比如 "aaabcc" 的最后一个 'c' 后面是字符串结尾），所以循环结束时当前统计的 (cur, cnt) 还留在变量里；必须在循环末尾（或当 i == len(text) - 1 时）额外补一次提交，否则最后一段（以及只有 1 个字符的字符串）都会丢失。
# 思考2：罗马字符只有固定的 7 个符号，不用字典 dict 也能通过平行序列查表或编码映射直接得到每个字符对应的面值并比较大小（如本题用 `str.maketrans("IVXLCDM", "abcdefg")` 既按面值升序映射成 `'a'..'g'`，又能由索引直接算面值）；由于合法罗马数字中所有左减特例（IV/IX/XL/XC/CD/CM）都恰好表现为“当前位面值 < 下一位面值”，一次从左到右扫描即可处理全部情况。以 "MCMIV" 为例：第 0 位 M(1000)>=C(100) 得 +1000；第 1 位 C(100)<M(1000) 得 -100；第 2 位 M(1000)>=I(1) 得 +1000；第 3 位 I(1)<V(5) 得 -1；最后第 4 位 V(5) 得 +5，合计 1000 - 100 + 1000 - 1 + 5 = 1904。