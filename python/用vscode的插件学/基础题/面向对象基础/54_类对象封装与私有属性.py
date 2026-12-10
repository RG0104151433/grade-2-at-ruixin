# 第 54 题：类、对象、`self`、类属性与私有属性封装（第九部分基础题 1）
# 所属部分：九、面向对象基础；题型：基础训练。
# 参考：课程课件 `lec9-os-oop.pdf` / `os-oop.ipynb`（Student 类、__init__、self、双下划线私有属性 __score、
# get/set 封装、动态属性 major 与 del 删除属性），结合《Python编程三剑客》第 9 章，自编题。
#
# 先学（全面优化版：从零打通“概念 -> 内存流程 -> 动态字典管理 -> 实战代码”的全部技术细节）：
#
# 1. 为什么要用面向对象（OOP）？类（class）和对象（instance）是什么关系？
#    - 以前表示一个学生，往往要写字典 std = {"name": "Mary", "score": 90}，再在外面另写函数 print_score(std)。
#      数据和处理数据的函数是分开的，字典的键还很容易被外部随便改乱（比如把 score 改成 -999）。
#    - 面向对象把“数据（属性）”和“操作数据的函数（方法）”打包进一个【类（class）】：
#      * 类（class Student）：像一张“房屋设计图纸”（本身不存具体某一个人的成绩）；
#      * 对象 / 实例（stu = Student("Mary", 90)）：按图纸在内存里造出来的“具体房子”，可以造出成百上千个，互不干扰！
#
# 2. `stu = Student("Mary", 90)` 底层按什么顺序走？`self` 到底是什么？
#    执行 `stu = Student("Mary", 90)` 时，Python 底层严格走 3 步：
#    - 第 1 步：在堆内存里开辟一块空白的 Student 对象空间；
#    - 第 2 步：自动把这块空间作为第 1 个参数 `self`，去调用你写的 `def __init__(self, name, score):`；
#      * 如果 __init__ 里校验发现非法而执行 `raise ValueError(...)`，初始化原地中止，对象根本不会造出来！
#      * 因此类属性计数 `Student.count += 1` 必须写在所有校验 `if ... raise` 之后；
#      * `__init__` 不能有 return 某个值（只能自然结束返回 None）。
#    - 第 3 步：`__init__` 顺利跑完后，`Student(...)` 表达式整体返回【这个新对象的内存引用】，赋给左边的 `stu`。
#
#    方法里的 `self` 怎么工作？（为什么 `set_score(self, new_score)` 不需要传学生姓名！）
#    - 面向过程思维（错路）：用类名调 `Student.set_score("Mary", 95)`，让函数去外面查字典找人；
#    - 面向对象思维（正解）：先在外面把“Mary 这个对象”找出来（`stu = students["Mary"]`），再让【对象自己】调用：
#        stu.set_score(95)
#      调用时 Python 会自动把点号左边的 `stu` 塞进第 1 个参数 `self`！
#      所以在方法内部，`self` 本身就已经是 Mary 了，直接改 `self.__score = new_score` 就改了 Mary 自己的成绩！
#      （若定义方法时漏写 self，调用 `stu.get_grade()` 会直接报 TypeError: takes 0 positional arguments but 1 was given。）
#
# 3. 名字从 `input()` 动态读入时，造出来的对象存哪？（字典管理对象引用）
#    - 课件里只有两个固定学生，所以直接写死变量名 `Mary = Student(...)`。
#    - 实战做题时，学生名字是运行时从键盘读进来的字符串 `name`，Python 字典的 value 可以直接存自定义类对象：
#        students = {}                       # 花名册：键=姓名str，值=Student对象引用
#        stu = Student(name, score)          # 1) 造对象，务必拿变量接住！
#        students[name] = stu                # 2) 登记进字典（不存进字典对象立刻丢失！）
#        # 后面收到 SET/SHOW 等指令拿到字符串 name 时：
#        if name not in students:            # 3) 先查在不在花名册里
#            print(f"NOT_FOUND {name}")
#        else:
#            stu = students[name]            # 4) 捞出堆里【同一个对象】的引用
#            stu.set_score(95)               # 5) 原地改它内部属性，字典里的对象自动同步变化，无需重新赋值！
#    - 注意：如果创建了两次同名的 `NEW Alice`，字典里的 `"Alice"` 会被覆盖成新对象，
#      所以累计创建数 `Student.count` 是 2，但当前存活数 `len(students)` 是 1。
#
# 4. 类属性 vs 实例属性（读写规则极其重要！）：
#    - 实例属性：挂在 `self.xxx` 上，【每个对象独享一份】（Mary 改分数不影响 Jerry）。
#    - 类属性：写在 `class Student:` 缩进内、所有 `def` 外面，【所有实例共享一份】（如 `school = "Ruixin"`、`count = 0`）。
#    - 读取规则：访问 `self.school` 时，Python 先看该对象自己身上有没有实例属性 `school` -> 没有，就去类上找 `Student.school`！
#      因此外面修改 `Student.school = "CS_Dept"` 后，所有已创建的学生调用 `self.school` 都会同步变成 `"CS_Dept"`。
#    - ⚠️ 修改规则：想改类属性，【必须】写 `类名.属性名`（如 `Student.count += 1`、`Student.school = ...`）！
#      如果错写成 `self.count += 1`，等价于 `self.count = self.count + 1`，是在当前对象自己身上新建了一个实例属性 `count`
#      把类属性遮蔽掉，真正的 `Student.count` 永远停在 0！
#
# 5. 双下划线私有属性（`self.__score`）、底层改名与异常分工铁律：
#    - Python 没有 C++/Java 的 `private` 关键字，官方内置的解释器级私有机制就是在类内属性名前加双下划线 `__`
#      （且末尾不加双下划线），例如 `self.__name`、`self.__score`：
#      * 底层机制（Name Mangling 名称改写）：凡写在 `class Student:` 内部的代码里，`self.__score` 会被 Python
#        自动改名为 `self._Student__score`；所以类外部直接读 `stu.__score` 会报 `AttributeError`。
#      * ⚠️ 课件头号陷阱：如果在类外部（如 `main()` 里）强行写 `stu.__score = 98`：
#        因为这句写在类外部，Python 不会改名，而是直接往 `stu` 身上贴了一个名叫 `"__score"` 的全新普通公有属性！
#        此时 `stu` 肚子里同时存在互不相干的两份数据：`{"_Student__score": 90, "__score": 98}`！
#        所以外部读 `stu.__score` 得到 98，而调用 `stu.get_score()` 读内部 `_Student__score` 依然是 90！
#    - 什么时候加 `__`，什么时候不加 `__`？
#      * 需要受类保护、禁止外部乱改的核心数据（如 `__name`、`__score`）-> 在类内部加 `__`，对外只提供 `get/set` 方法；
#      * 外部故意临时贴上去的公开标签（如 `stu.major = "BigData"`）-> 本来就是公开动态属性，直接写 `stu.major`，不加 `__`！
#    - ⚠️ 异常分工铁律（防吞错！）：
#      * 在 `__init__` 和 `set_score` 内部，校验不合法时【只管 `raise ValueError(...)` 往外甩】，
#        绝对不要在方法内部自己写 `try / except ValueError: return` 把错偷偷吞掉（否则外面 `main()` 以为创建成功！）；
#      * `try / except ValueError:` 统一写在外面调用它们的 `main()` 里，负责接住错误并打印 `ERR NEW` / `ERR SET`。
#
# 6. `__str__(self) -> str` 自动触发、动态属性与 `del` 验删：
#    - `__str__(self)`：定义后，外面执行 `print(stu)`、`str(stu)` 或 `f"NEW {stu}"` 时，Python 自动调用 `stu.__str__()`
#      并把你 `return` 的字符串嵌进输出（注意：必须 `return` 一个 `str`，不要在里面写 `print`）。
#    - 动态挂载属性 + `del` 删除 + 验证已删除的标准写法：
#        stu.major = "BigData"          # 1) 给单个对象临时贴属性（不影响其他学生）
#        before = stu.major             # 2) 先记下删除前的值
#        del stu.major                  # 3) 删掉该属性
#        deleted = False
#        try:
#            _ = stu.major              # 4) 故意再读一次刚删掉的属性，预期抛 AttributeError
#        except AttributeError:
#            deleted = True             # 5) 抓到报错，证明确实删干净了！
#
# 输入（多行指令，以一个空行终止，勿打印输入提示）：
# 若干行操作指令（可能直接为空行），每行属于以下 6 种之一（所有名字、专业、学校名均不含空格）：
# - `NEW <name> <score_raw>`：尝试把 `<score_raw>` 转整数并创建 `Student(name, score)` 存入字典 `students[name]`；
# - `SET <name> <score_raw>`：尝试把 `<score_raw>` 转整数并更新指定学生的分数；
# - `FAKE <name> <val>`：在类外部故意对该学生直接执行双下划线属性赋值（演示外部赋值改不动内部私有属性）；
# - `TAG <name> <major>`：给该学生动态挂载临时属性 `major`，记录值后用 `del` 删除并验证再访问会触发 `AttributeError`；
# - `SCHOOL <new_school>`：修改类属性 `Student.school` 为 `<new_school>`；
# - `SHOW <name>`：展示该学生当前格式化信息。
#
# 输出与约束（须完成 `Student` 类与 `main()`，不得跳过封装直接改 `_Student__score`；按 exact 严格匹配，限时 2 秒）：
# 【A. 指定类契约（类内方法不得写 input/print）】
# 1. `class Student`：
#    - 类属性：`school = "Ruixin"`、`count = 0`（统计累计成功创建的学生实例总数）。
#    - `__init__(self, name: str, score: int)`：
#      * 校验 `name` 去首尾空白后非空，且 `score` 为闭区间 `[0, 100]` 内的整数（且不是布尔值）；
#        不合法则主动抛出 `ValueError`（此时 `Student.count` 绝不得增加！）；
#      * 校验通过后存入私有属性 `__name` 与 `__score`，并将类属性计数加 1。
#    - `get_name(self) -> str`：返回私有姓名。
#    - `get_score(self) -> int`：返回私有成绩。
#    - `set_score(self, new_score: int) -> None`：校验 `new_score` 为 `[0, 100]` 间的整数（非布尔），
#      合法则更新私有成绩，不合法则抛出 `ValueError` 且保持原成绩不变。
#    - `get_grade(self) -> str`：`>= 90` 返回 `"A"`、`>= 60` 返回 `"B"`、其余返回 `"F"`。
#    - `__str__(self) -> str`：返回 `"<姓名>(<当前学校名>):<成绩>[<等级>]"`（随类属性 `school` 变化而同步更新）。
#
# 【B. 主程序指令响应与汇总输出】
# 1. 逐条执行输入指令，按以下格式输出（若 `SET`/`FAKE`/`TAG`/`SHOW` 的学生不在 `students` 中，统一打印 `NOT_FOUND <name>`）：
#    - `NEW`：创建成功存入 `students[name]` 并打印 `NEW <str(stu)> count=<Student.count>`；
#             若转整数或构造校验失败捕获 `ValueError`，打印 `ERR NEW <name>`（不入字典、不增计数）。
#    - `SET`：修改成功打印 `SET <str(stu)>`；若值非法捕获 `ValueError`，打印 `ERR SET <name> keep=<当前真实成绩>`。
#    - `FAKE`：在类外对对象执行 `stu.__score = int(val)` 后，打印 `FAKE <name> outer=<外部属性值> inner=<真实内部成绩>`。
#    - `TAG`：给对象动态挂载 `major` 并记录其值 `before`，删除该属性后再尝试读取它，
#             捕获 `AttributeError` 记 `deleted = True`（未触发则 `False`），打印 `TAG <name> major=<before> deleted=<deleted>`。
#    - `SCHOOL`：更新类属性 `school` 后打印 `SCHOOL <当前学校名>`。
#    - `SHOW`：打印 `SHOW <str(stu)>`。
# 2. 全部指令结束后，最后 1 行汇总打印：`SUMMARY total_created=<Student.count> alive=<当前字典中存活学生数>`。
#
# 样例输入：
# NEW Mary 90
# NEW Tom 105
# FAKE Mary 98
# SET Mary 95
# SET Mary -5
# TAG Mary BigData
# SCHOOL CS_Dept
# SHOW Mary
# NEW Jerry 59
#
#
# 样例输出：
# NEW Mary(Ruixin):90[A] count=1
# ERR NEW Tom
# FAKE Mary outer=98 inner=90
# SET Mary(Ruixin):95[A]
# ERR SET Mary keep=95
# TAG Mary major=BigData deleted=True
# SCHOOL CS_Dept
# SHOW Mary(CS_Dept):95[A]
# NEW Jerry(CS_Dept):59[F] count=2
# SUMMARY total_created=2 alive=2
# 说明：NEW Tom 105 抛 ValueError 未创建成功，count 仍为 1；FAKE Mary 98 只挂出外部 __score=98，
#       内部真实成绩仍为 90；修改类属性 SCHOOL 后，已创建的 Mary 与新创建的 Jerry 都同步显示 CS_Dept。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 在 `Student.__init__` 中，为什么递增累计人数要写 `Student.count += 1`，而不能写 `self.count += 1`？
# 2. 为什么在 `main()` 中执行 `stu.__score = 98` 既没有报错，也没有把 `stu.get_score()` 的返回值改成 98？
#
# 评测：10 组测试集中在 评测/题库/54.json（重点自测 0/59/60/89/90/100 临界等级、非法构造不增 count、同名覆盖字典但 count 递增、先 FAKE 再 SET、多次修改类属性与中文输入）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第54题”。
#
# 请在下面写你的代码：


class Student:
    school = "Ruixin"
    count = 0

    def __init__(self, name: str, score: int):
        # [补全校验] 除 0 <= score <= 100 外，一并拦截空白姓名、bool 与非整数；
        #            且仅在全部校验通过后才执行 Student.count += 1（防止非法创建误增计数）
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("EMPTY_NAME")
        if isinstance(score, bool) or not isinstance(score, int) or not (0 <= score <= 100):
            raise ValueError("INVALID_SCORE")
        self.__name = clean_name
        self.__score = score
        Student.count += 1

    def get_name(self) -> str:
        return self.__name

    def get_score(self) -> int:
        return self.__score

    def set_score(self, new_score: int) -> None:
        if isinstance(new_score, bool) or not isinstance(new_score, int) or not (0 <= new_score <= 100):
            raise ValueError("INVALID_SCORE")
        self.__score = new_score

    def get_grade(self) -> str:
        score = self.__score
        if score >= 90:
            return "A"
        if score >= 60:
            return "B"
        return "F"

    def __str__(self) -> str:
        # [补全] 外部写 f"{stu}" / print(stu) 时自动调用；读 self.school 会自动追踪类属性 Student.school 的变化
        return f"{self.__name}({self.school}):{self.__score}[{self.get_grade()}]"


def main():
    # [优化] 把 students 字典放在 main() 内部作为局部变量，避免污染模块全局状态
    students = {}
    while True:
        try:
            line = input().strip()
        except EOFError:
            break
        if not line:
            break
        cur = line.split()
        if cur[0] == "NEW":
            try:
                cur_stu = Student(cur[1], int(cur[2]))
                students[cur[1]] = cur_stu
                # [修正] 这里必须放对象 {cur_stu}（触发 __str__），原写 {cur[1]} 只会印纯姓名
                print(f"NEW {cur_stu} count={Student.count}")
            except ValueError:
                print(f"ERR NEW {cur[1]}")
        elif cur[0] == "SET":
            name = cur[1]
            if name not in students:
                print(f"NOT_FOUND {name}")
                continue
            stu = students[name]
            try:
                stu.set_score(int(cur[2]))
                print(f"SET {stu}")
            except ValueError:
                print(f"ERR SET {name} keep={stu.get_score()}")
        elif cur[0] == "FAKE":
            name = cur[1]
            if name not in students:
                print(f"NOT_FOUND {name}")
                continue
            stu = students[name]
            stu.__score = int(cur[2])
            # [修正] 上一行挂的是 stu.__score，原写误写成 stu.__price（来自 Book 示例）
            print(f"FAKE {name} outer={stu.__score} inner={stu.get_score()}")
        elif cur[0] == "TAG":
            name = cur[1]
            if name not in students:
                print(f"NOT_FOUND {name}")
                continue
            stu = students[name]
            # [解答注释疑问] major 是类外部临时挂载的普通公开动态属性（不需要封装保护，且在类外写 __ 也不会触发改名），所以不加 __
            stu.major = cur[2]
            before = stu.major
            # [修正] 挂的是 stu.major，删除也必须写 del stu.major（原写误写成 del stu.tag）
            del stu.major
            deleted = False
            try:
                _ = stu.major
            except AttributeError:
                deleted = True
            print(f"TAG {name} major={before} deleted={deleted}")
        elif cur[0] == "SCHOOL":
            Student.school = cur[1]
            print(f"SCHOOL {Student.school}")
        elif cur[0] == "SHOW":
            # [补全] SHOW 指令：先查字典是否存在，存在再打印对象（自动触发 __str__）
            name = cur[1]
            if name not in students:
                print(f"NOT_FOUND {name}")
            else:
                print(f"SHOW {students[name]}")
    # [修正缩进] SUMMARY 必须在 while 循环完全结束之后打印一次，原写缩进进了 while 块内部
    print(f"SUMMARY total_created={Student.count} alive={len(students)}")


if __name__ == "__main__":
    main()

# 思考1：因为 count 是所有学生共享的类属性；若写成 self.count += 1（即 self.count = self.count + 1），Python 会只在当前实例对象自己身上新建一个同名实例属性 count，根本不会修改类上的 Student.count，导致累计人数永远停在 0；必须写 Student.count += 1 才能真正递增类属性。
# 思考2：Python 的私有属性名称改写（Name Mangling）只作用于 class 缩进体内部：类里面的 self.__score 已被改名存为 _Student__score；而在 main()（类外部）执行 stu.__score = 98 不会触发改名，只是给 stu 动态贴了一个名叫 "__score" 的全新普通公有属性，完全没碰到 _Student__score，所以既不报错，stu.get_score() 读出的内部真实成绩也依然保持原值。
