# 第 54 题：类、对象、`self`、类属性与私有属性封装（第九部分基础题 1）
# 所属部分：九、面向对象基础；题型：基础训练。
# 参考：课程课件 `lec9-os-oop.pdf` / `os-oop.ipynb`（Student 类、__init__、self、双下划线私有属性 __score、
# get/set 封装、动态属性 major 与 del 删除属性），结合《Python编程三剑客》第 9 章，自编题。
#
# 先学（本节重点：从零看懂 class、self、实例属性 vs 类属性、__attr 封装陷阱与 __str__）：
#
# 1. 为什么要用面向对象（OOP）？类（class）和对象（instance）是什么关系？
#    - 以前表示一个学生，往往要写字典 std = {"name": "Mary", "score": 90}，再在外面另写函数 print_score(std)。
#      数据和处理数据的函数是分开的，字典的键还很容易被外部随便改乱（比如把 score 改成 -999）。
#    - 面向对象把“数据（属性）”和“操作数据的函数（方法）”打包进一个【类（class）】：
#      * 类（class Student）：像一张“房屋设计图纸”（本身不占具体某人的数据）；
#      * 对象 / 实例（Mary = Student("Mary", 90)）：按图纸造出来的“具体房子”，可以造出成百上千个，互不干扰！
#
# 2. `__init__` 构造方法与 `self` 的本质（初学最关键概念！）：
#      class Student:
#          def __init__(self, name, score):    # 构造方法：每次执行 Student("Mary", 90) 时自动触发！
#              self.name = name                # 把数据挂在“当前这个新造出来的对象”身上
#              self.score = score
#
#          def get_grade(self):                # 实例方法：定义时第一个参数【必须】写 self！
#              if self.score >= 90:
#                  return "A"
#              return "B"
#
#      m = Student("Mary", 90)                 # 实例化：Python 自动把新对象 m 传给 self，你只传 ("Mary", 90)
#      print(m.get_grade())                    # 调用方法：Python 自动把 m 传给 self，括号里【不要】写 m！
#    - 参数与返回值规则：
#      * `__init__` 只能返回 None（不要在 __init__ 里写 return 某个值，写了会报 TypeError）；
#      * 如果在定义实例方法时漏写了 self（例如写成 def get_grade():），外部调用 m.get_grade() 会直接报：
#        TypeError: Student.get_grade() takes 0 positional arguments but 1 was given（因为 Python 自动塞了 m 进去！）。
#
# 3. 实例属性 vs 类属性（区别极重要！）：
#    - 实例属性：写在 __init__ 里、挂在 self.xxx 上，【每个对象独享一份】（Mary 的分数改了不影响 Jerry）。
#    - 类属性：直接写在 class 缩进内、所有 def 方法外面，【所有实例共同共享一份】！
#      示例：
#        class Student:
#            school = "Ruixin"                 # 类属性：所有学生默认共享学校名
#            count = 0                         # 类属性：用来统计一共创建了多少个学生
#            def __init__(self, name):
#                self.name = name              # 实例属性
#                Student.count += 1            # 修改类属性【必须】写 类名.属性名（不要写 self.count += 1！）
#    - 常见坑：修改类属性时如果错写成 self.count += 1，会在当前实例上新建一个同名的实例属性 count，
#      把类属性遮蔽掉，导致 Student.count 永远停在 0！读取类属性可写 Student.school 或 self.school。
#
# 4. 数据封装：公有属性 vs 双下划线私有属性（`self.__score`）与头号陷阱！
#    - 在类内部以双下划线开头（且不以双下划线结尾）的属性，如 self.__name、self.__score，叫【私有属性】：
#      * 在类的内部方法里（如 get_score、set_score、__str__）可以正常读写 self.__score；
#      * 在类的外部直接读 m.__score -> 直接报错 AttributeError！（Python 底层悄悄把它改名成了 _Student__score）
#    - ⚠️ 课件头号经典陷阱：在类的外部直接写 `m.__score = 98`！
#      * Python 不会报错！但它【根本没有修改】类里面真正的私有属性 self.__score！
#      * 相反，它只是给对象 m 动态挂载了一个名叫 "__score" 的全新普通属性！
#      * 所以外部读 m.__score 看到的是 98，而调用 m.get_score() 读出的内部真实分数依然是原来的 90！
#    - 规范封装做法：把核心数据藏成私有属性，对外提供 get_xxx() 读取与 set_xxx(val) 修改；
#      在 __init__ 和 set_xxx 中做范围校验（如不在 [0, 100] 就主动 raise ValueError(...)），守住数据合法性。
#
# 5. `__str__(self) -> str` 魔术方法、动态属性与 `del`：
#    - `__str__(self)`：定义后，只要你执行 print(stu)、str(stu) 或 f"{stu}"，Python 会自动调用它并展示你返回的字符串
#      （注意：__str__ 必须【返回 str】，不能只 print 不 return，否则会报 TypeError）。
#    - 动态属性与 del（对照课件 os-oop.ipynb）：
#      Python 允许在运行期随时给单个对象临时挂新属性（如 stu.major = "BigData"，只影响这个 stu，不影响其他学生）；
#      用 `del stu.major` 可以把该属性从对象上删掉；删除后再访问 stu.major 会立即抛出 AttributeError！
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
        pass

    def get_name(self) -> str:
        pass

    def get_score(self) -> int:
        pass

    def set_score(self, new_score: int) -> None:
        pass

    def get_grade(self) -> str:
        pass

    def __str__(self) -> str:
        pass


def main():
    pass


if __name__ == "__main__":
    main()
