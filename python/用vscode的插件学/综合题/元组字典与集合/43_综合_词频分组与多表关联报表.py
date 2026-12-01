# 第 43 题：词频分组与多表关联报表（第六部分综合题）
# 所属部分：六、元组、字典与集合；题型：综合训练（跨部分复习文本处理、循环、条件与统计）。
# 参考：课程课件 `lec6-compound-data-types.pdf` / `compound-data-types.ipynb`（Word frequency statistical analysis with dict），
# 结合《Python语言程序设计基础（第3版）》第 6 章（文本词频统计）与《Python编程三剑客》5.3 节（嵌套数据结构建模），改编自编题。
#
# 先学（本节整合第六部分词频统计、多字典关联与返回值接力，均标明参数、返回类型与含义）：
# 1. 英文词频清洗与统计流程（课件 lec6 标准套路）：
#    - 清洗英文标点：可将 string.punctuation 中的全部英文标点先替换为单个空格（如用 str.maketrans(string.punctuation, ' ' * len(string.punctuation)) 配合 s.translate(table) -> str），
#      再 .lower().split() -> list[str]（先换空格再 split，能避免 "hello,world" 粘成一词）；
#    - 跳过长度 < 2 的单字符词后，用 counts[w] = counts.get(w, 0) + 1 累计频次（dict.get(k, 0) 返回 int）；
#    - 排序取 Top-N：sorted(counts.items(), key=lambda x: (-x[1], x[0])) -> list[tuple[str, int]]，直接切片 [:top_n] 即可拿到前 N 名！
# 2. 多字典关联与集合跨组统计（返回值接力实战）：
#    - 部门成员去重收集：dept_members.setdefault(dept, set()).add(name)（setdefault 返回绑定在键上的 set 本身，直接接 .add() 原地去重）；
#    - 部门/个人分数列表收集：dept_scores.setdefault(dept, []).append(score) 与 stu_scores.setdefault(name, []).append(score)；
#    - 跨部门成员判断：对任意查询部门 q，其余所有部门的成员总并集 other_all = set()；
#      遍历 dept_members.items()，把 d != q 的集合 other_all.update(members)（注意 update 返回 None，必须单独一行调用）；
#      最后用集合交集 dept_members[q] & other_all -> set 即可求得跨部门成员，len(...) 返回个数。
# 3. 常见易错点复盘提醒：
#    - 多段空回车终止输入时，每次都要用新的 while True 循环并在读到空串 "" 时 break；
#    - 解析 "部门|姓名|分数" 时先 parts = line.split('|') 并检查 len(parts) != 3 再解包；
#    - 分数区间 [0, 100] 校验别忘用 or 短路（not (s.isascii() and s.isdecimal()) or not 0 <= int(s) <= 100）。
#
# 输入（分四段，勿打印输入提示）：
# 第 1 行：一个正整数 top_n（1 <= top_n <= 10）。
# 第 2 行起（若干行英文/数字词频文本，以一个**空行**终止读入；可能直接为空行）。
# 接下来（若干行 "部门|姓名|分数" 记录，以一个**空行**终止读入；可能直接为空行）：
#   - 合法记录需由 '|' 恰分 3 段，去首尾空白后部门非空、姓名非空、且分数为 [0, 100] 之间的十进制整数。
# 最后 1 行：一个待查询部门名 query_dept（非空无空格）。
#
# 输出与约束（不得改动 tokenize_and_count 函数名与参数表；按 exact 严格匹配，限时 2 秒）：
# 1. 请先补全下方函数 tokenize_and_count(lines)：
#    接收文本行列表 lines（list[str]），将每行中的全部 ASCII 标点符号替换为空格、统一转为小写后按空白切分，
#    忽略长度 < 2 的词，统计其余单词出现次数并返回 dict[str, int]。
# 2. 第 1 行（词频 Top-N）：调用 tokenize_and_count 得到词频字典。若字典为空输出 EMPTY_TEXT；
#    否则按“频次降序、同频按单词字典序升序”取前 top_n 项，输出：WORD_TOP=<word1:cnt1,word2:cnt2,...>
# 3. 第 2 行（记录校验与部门列表）：统计有效记录数 valid_cnt 与无效记录数 bad_cnt；
#    输出：RECORDS VALID=<valid_cnt> BAD=<bad_cnt> DEPTS=<按部门名升序逗号无空格拼接，无有效记录输出 NONE>
# 4. 第 3 部分（部门明细，仅当 valid_cnt > 0 时按部门名升序逐行输出，共 len(DEPTS) 行）：
#    - 每个部门的成员按姓名字典序升序去重排列；
#    - dept_avg 为该部门收到的全部有效记录分数平均值（保留 2 位小数）；
#    - star 为该部门成员中**个人历史全部有效记录平均分最高者**（按其在所有有效记录中的个人均分计算；同均分取姓名字典序较小者）；
#    - 每行格式：[<部门>:<成员1,成员2...> | avg=<dept_avg> | star=<star>]
# 5. 最后 1 行（查询部门与跨部门协作人数）：
#    - 若 query_dept 不在有效部门中，输出：QUERY <query_dept>: NOT_FOUND
#    - 否则统计 query_dept 的去重成员中有多少人同时也在其他任意部门出现过（记作 cross_cnt），输出：
#      QUERY <query_dept>: MEMBERS=<该部门去重成员数> CROSS=<cross_cnt>
#
# 样例输入：
# 2
# Python, is great! Python & data;
# data is fun.
#
# dev | Alice | 90
# dev | Bob | 80
# bad_line
# qa | Alice | 100
# dev | Alice | 90
#
# dev
#
# 样例输出：
# WORD_TOP=data:2,is:2
# RECORDS VALID=4 BAD=1 DEPTS=dev,qa
# [dev:Alice,Bob | avg=86.67 | star=Alice]
# [qa:Alice | avg=100.00 | star=Alice]
# QUERY dev: MEMBERS=2 CROSS=1
# 说明：词频data=2,is=2,python=2并列，按字典序取前2为data,is；Alice均分(90+100+90)/3=93.33高于Bob(80)故dev的star为Alice；dev有Alice,Bob两人，其中Alice也在qa出现故CROSS=1。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 为什么 `tokenize_and_count` 中把标点替换成**空格**而不是直接删除（比如面对 `"hello,world"`）？
# 2. 在算 `star` 时，如果一个人同时属于 `dev` 和 `qa` 且在 `qa` 得了 100 分，为什么只需建一个全局 `stu_scores` 字典就能在任何部门里直接关联到他的个人总均分？
#
# 评测：12 组测试集中在 评测/题库/43.json（重点自测空文本段、全无效记录、单字符过滤、同频词序、跨多部门成员与 star 同分取最小姓名）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第43题”。
#
# -------- 请先补全下方函数体，再在下方完成主程序 --------
import string

def tokenize_and_count(lines):
    # 请在下面写你的代码，返回 dict[str, int]：
    pass


# 请在下面继续写主程序：
