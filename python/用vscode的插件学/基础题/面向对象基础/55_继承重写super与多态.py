# 第 55 题：单继承、方法重写、`super()`、`isinstance` 与多态调度（第九部分基础题 2）
# 所属部分：九、面向对象基础；题型：基础训练。
# 参考：课程课件 `lec9-os-oop.pdf` / `os-oop.ipynb`（Animal/Dog/Cat 继承、方法重写、isinstance 父子判断与
# run_animal 多态调用），结合《Python编程三剑客》9.3 节（继承与 super()），自编题。
#
# 先学（本节重点：吃透继承语法、方法重写、super() 复用父类、isinstance 包含关系与多态）：
#
# 1. 单继承（`class 子类名(父类名):`）—— 避免重复造轮子：
#    - 如果“全职员工 FullTime”和“实习生 Intern”都属于“员工 Employee”（都有姓名 name、底薪 base，
#      也都能输出自我介绍 describe），就不需要把相同代码复制三份，直接让子类继承父类即可：
#        class Employee:
#            def __init__(self, name, base):
#                self.name = name
#                self.base = float(base)
#            def calc_pay(self):
#                return self.base
#            def describe(self):
#                return f"{self.name}:{self.calc_pay():.2f}"
#
#        class FullTime(Employee):             # 括号里写父类名：FullTime 自动拥有 Employee 的全部方法！
#            ...
#    - 多层继承同样合法：例如 `class Manager(FullTime):` 表示 Manager 继承自 FullTime，
#      同时也就间接继承了祖父类 Employee（继承链：Manager -> FullTime -> Employee -> object）。
#
# 2. `super()` 的作用与调用写法（极其高频！）：
#    - 当子类需要扩展 `__init__`（增加新属性如 bonus）或扩展父类方法（在父类薪资基础上再加奖金）时，
#      直接调用 **`super().方法名(...)`** 即可复用父类的逻辑，不用重写一遍父类代码！
#      示例：
#        class FullTime(Employee):
#            def __init__(self, name, base, bonus):
#                super().__init__(name, base)  # ⚠️ 注意：括号里【不要】写 self！super() 会自动帮你传 self！
#                self.bonus = float(bonus)
#            def calc_pay(self):
#                return super().calc_pay() + self.bonus
#    - 常见报错：如果错写成 `super().__init__(self, name, base)`，会因为多传了一个实参报 TypeError！
#
# 3. 方法重写（Override）与多态（Polymorphism）的威力：
#    - **方法重写**：子类定义了和父类【完全同名】的方法（如 calc_pay、role），调用子类对象该方法时，
#      Python 会优先执行子类自己的版本，把父类的同名版本“覆盖”掉。
#    - **父类方法里的 self 也会触发多态！**：
#      比如只在基类 Employee 里写了一份 `describe(self)`，里面调用了 `self.role()` 和 `self.calc_pay()`。
#      当你对一个 Manager 对象调用 `mgr.describe()` 时，虽然 describe 写在父类里，但此时的 self 是 Manager，
#      所以它会自动调到 Manager 自己的 `role()`（返回 "MGR"）和 `calc_pay()`！子类根本不用重复写 describe！
#    - **多态统一调度**：外部函数 `def run_payroll(staff):` 拿到混装了 Employee / FullTime / Intern / Manager 的列表，
#      只需要统一循环写 `emp.describe()` 和 `emp.calc_pay()`，【完全不需要】写 `if type(emp) == FullTime: ...`！
#      这就是“开闭原则”——以后再加 10 种新员工子类，run_payroll 一行都不用改。
#
# 4. `isinstance(obj, Class)` 继承关系判断（与 `type(obj) == Class` 的本质区别！）：
#    - 参数与返回值：`isinstance(对象, 类名)` 返回 `bool`。
#    - **核心规则（is-a 包含关系）**：只要 obj 是该类【或其任意子类】的实例，都返回 `True`！
#      示例（假设 Manager 继承 FullTime，FullTime 继承 Employee）：
#        m = Manager("Grace", 8000, 2000, 5)
#        isinstance(m, Manager)   -> True   # m 是 Manager
#        isinstance(m, FullTime)  -> True   # Manager 是 FullTime 的子类，所以 m 也是 FullTime！
#        isinstance(m, Employee)  -> True   # FullTime 又是 Employee 的子类，所以 m 也是 Employee！
#        isinstance(m, Intern)    -> False  # Intern 是旁系分支，无关
#      而反过来，父类实例不是子类类型：
#        e = Employee("Alice", 5000)
#        isinstance(e, FullTime)  -> False  # 员工不一定是全职员工！
#    - 对比：`type(m) == FullTime` 为 False（`type` 不认继承关系，只看直接类型），所以平时判类型推荐用 `isinstance`。
#
# 输入（多行员工记录，以一个空行终止，勿打印输入提示）：
# 若干行员工数据（可能直接为空行，表示空团队），每行属于以下 4 种格式之一（姓名不含空格）：
# - `EMP <name> <base>`：普通员工（底薪 base）
# - `FULL <name> <base> <bonus>`：全职员工（底薪 base + 奖金 bonus）
# - `INTERN <name> <base> <days> <daily_rate>`：实习生（上限 base、出勤天数 days、日薪 daily_rate）
# - `MGR <name> <base> <bonus> <team_size>`：经理（底薪 base + 奖金 bonus + 管理人数 team_size）
#
# 输出与约束（须完成 4 个类组成的继承体系、`run_payroll` 与 `main()`；`run_payroll` 计算薪资与描述时严禁按类型写死分支；
#             按 exact 严格匹配，限时 2 秒）：
# 【A. 指定类体系与调度函数契约（内部均不得写 input/print）】
# 1. `class Employee`（基类）：
#    - `__init__(self, name: str, base: float)`：保存姓名 `name` 与浮点底薪 `base`；
#    - `calc_pay(self) -> float`：返回底薪 `base`；
#    - `role(self) -> str`：返回 `"EMP"`；
#    - `describe(self) -> str`：利用自身方法返回 `"<name>[<role>]:<pay 保留2位小数>"`（子类直接继承，不得重复实现）。
# 2. `class FullTime(Employee)`（继承自 `Employee`）：
#    - `__init__(self, name: str, base: float, bonus: float)`：复用父类初始化，新增浮点属性 `bonus`；
#    - 重写 `calc_pay(self) -> float`：在父类薪资结果基础上加上 `bonus`；
#    - 重写 `role(self) -> str`：返回 `"FULL"`。
# 3. `class Intern(Employee)`（继承自 `Employee`）：
#    - `__init__(self, name: str, base: float, days: int, daily_rate: float)`：复用父类初始化，新增整型 `days` 与浮点 `daily_rate`；
#    - 重写 `calc_pay(self) -> float`：按 `days * daily_rate` 计薪，但封顶不超过 `base`；
#    - 重写 `role(self) -> str`：返回 `"INTERN"`。
# 4. `class Manager(FullTime)`（继承自 `FullTime`，两层继承）：
#    - `__init__(self, name: str, base: float, bonus: float, team_size: int)`：复用直接父类初始化，新增整型 `team_size`；
#    - 重写 `calc_pay(self) -> float`：在直接父类薪资结果基础上，每人加 200.0 元带队津贴（即 `+ team_size * 200.0`）；
#    - 重写 `role(self) -> str`：返回 `"MGR"`。
# 5. `run_payroll(staff: list[Employee]) -> tuple[list[str], float, dict[str, int]]`：
#    - 遍历 `staff`，统一通过多态接口收集每名员工的描述字符串列表 `lines` 并累加总薪资 `total_pay`；
#    - 分别统计属于 `Employee`、`FullTime`、`Manager`、`Intern` 类型的对象个数（允许父子类重叠计数），
#      存入字典 `counts = {"emp": ..., "full": ..., "mgr": ..., "intern": ...}`；
#    - 返回三元组 `(lines, total_pay, counts)`。
#
# 【B. 主程序输出顺序】
# 1. 按输入顺序为每名员工打印 1 行：`PAY <desc>`（空团队则不打印 `PAY` 行）；
# 2. 打印汇总行 1：`TOTAL count=<员工总数> pay=<总薪资保留2位小数>`；
# 3. 打印汇总行 2：`ISINSTANCE emp=<counts['emp']> full=<counts['full']> mgr=<counts['mgr']> intern=<counts['intern']>`；
# 4. 打印汇总行 3：选出实发薪资最高者（同薪资按姓名升序取前者）打印 `TOP=<name>:<pay 保留2位小数>`（空团队打印 `TOP=NONE`）。
#
# 样例输入：
# EMP Alice 5000
# FULL Bob 6000 1500
# INTERN Tom 3000 12 200
# INTERN Amy 3000 20 200
# MGR Grace 8000 2000 5
#
#
# 样例输出：
# PAY Alice[EMP]:5000.00
# PAY Bob[FULL]:7500.00
# PAY Tom[INTERN]:2400.00
# PAY Amy[INTERN]:3000.00
# PAY Grace[MGR]:11000.00
# TOTAL count=5 pay=28900.00
# ISINSTANCE emp=5 full=2 mgr=1 intern=2
# TOP=Grace:11000.00
# 说明：Amy 20*200=4000 超过上限 3000 故封顶 3000.00；Grace 既属于 Manager，又属于 FullTime 和 Employee，
#       因此 ISINSTANCE 统计中 full=2（Bob 与 Grace）、emp=5（全体 5 人）。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 为什么在样例输出里，`ISINSTANCE` 一行中 `full=2` 而不是 `1`？如果把判断改成 `type(emp) == FullTime`，结果会变成什么？
# 2. 三个子类 `FullTime`、`Intern`、`Manager` 都没有重新写 `describe()` 方法，为什么调用 `mgr.describe()` 时却能正确输出 `"Grace[MGR]:11000.00"` 而不是 `"Grace[EMP]:8000.00"`？
#
# 评测：10 组测试集中在 评测/题库/55.json（重点自测空团队、纯基类、纯 Manager 双层包含、实习生 0 天/临界/封顶、同薪按姓名排序与小数精度）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第55题”。
#
# 请在下面写你的代码：


class Employee:
    def __init__(self, name: str, base: float):
        pass

    def calc_pay(self) -> float:
        pass

    def role(self) -> str:
        pass

    def describe(self) -> str:
        pass


class FullTime(Employee):
    def __init__(self, name: str, base: float, bonus: float):
        pass

    def calc_pay(self) -> float:
        pass

    def role(self) -> str:
        pass


class Intern(Employee):
    def __init__(self, name: str, base: float, days: int, daily_rate: float):
        pass

    def calc_pay(self) -> float:
        pass

    def role(self) -> str:
        pass


class Manager(FullTime):
    def __init__(self, name: str, base: float, bonus: float, team_size: int):
        pass

    def calc_pay(self) -> float:
        pass

    def role(self) -> str:
        pass


def run_payroll(staff: list[Employee]) -> tuple[list[str], float, dict[str, int]]:
    pass


def main():
    pass


if __name__ == "__main__":
    main()
