# 第 55 题：单继承、方法重写、`super()`、`isinstance` 与多态调度（第九部分基础题 2）
# 所属部分：九、面向对象基础；题型：基础训练。
# 参考：课程课件 `lec9-os-oop.pdf` / `os-oop.ipynb`（Animal/Dog/Cat 继承、方法重写、isinstance 父子判断与
# run_animal 多态调用），结合《Python编程三剑客》9.3 节（继承与 super()），自编题。
#
# 先学（全面优化版：从零打通“继承链 -> super() 逐层传递 -> 混装对象列表 -> isinstance 避坑 -> 对象排序”）：
#
# 1. 单继承与两层继承（`class 子类名(父类名):`）—— 怎么写、能自动得到什么？
#    - 语法：在类名后的括号里写上直接父类名，例如：
#        class FullTime(Employee):     # FullTime 继承自 Employee
#        class Manager(FullTime):      # Manager 继承自 FullTime（形成两层继承：Manager -> FullTime -> Employee）
#    - 效果：子类【自动拥有】父类及祖父类定义的全部方法（如 describe），无需复制粘贴一遍代码！
#    - 注意：本题基类属性（self.name、self.base）与子类新增属性均为普通公有属性，不加双下划线 __。
#
# 2. `super()` 详解（参数含义、执行轨迹与常见报错）：
#    - 作用：在子类方法里调用“直接父类”的同名方法，复用父类已经写好的初始化或计算逻辑。
#    - 两种最常用写法：
#      1) 在子类 `__init__` 里复用父类初始化（返回 None）：
#           class FullTime(Employee):
#               def __init__(self, name, base, bonus):
#                   super().__init__(name, base)       # ⚠️ 括号里【绝不能写 self】！super() 会自动把 self 传过去！
#                   self.bonus = float(bonus)
#      2) 在子类业务方法里复用父类计算结果（返回值等于父类该方法返回值）：
#           def calc_pay(self):
#               return super().calc_pay() + self.bonus # 先让父类算出底薪，再叠加奖金
#    - ⚠️ 常见报错：如果错写成 `super().__init__(self, name, base)`，会因为多传一个位置参数直接报 TypeError！
#    - 【两层继承轨迹图解】当你执行 `mgr = Manager("Grace", 8000, 2000, 5)` 时，Python 按下面顺序接力：
#      ① 进入 Manager.__init__ -> 调用 super().__init__("Grace", 8000, 2000) 跳进 FullTime.__init__；
#      ② 进入 FullTime.__init__ -> 调用 super().__init__("Grace", 8000) 跳进 Employee.__init__；
#      ③ Employee.__init__ 给 self 挂上 self.name、self.base；
#      ④ 退回 FullTime.__init__ 给同一个 self 挂上 self.bonus；
#      ⑤ 退回 Manager.__init__ 给同一个 self 挂上 self.team_size。
#      同理，Manager.calc_pay() 里调 super().calc_pay() 时，先跳到 FullTime.calc_pay()（算出 base + bonus），
#      Manager 只需在此结果上再加 team_size * 200.0，一步代码都不重复！
#
# 3. 方法重写（Override）与“父类调子类”的动态多态原理：
#    - 方法重写：子类定义与父类【完全同名】的方法（如 calc_pay、role），调用子类对象该方法时会优先执行子类版本。
#    - 为什么只在 Employee 里写一份 describe(self)，就能对 4 个类输出各自不同的标签和薪资？
#      * 查找规则：当对 mgr（Manager 对象）调用 `mgr.describe()` 时，虽然 describe 写在基类 Employee 中，
#        但传进去的 `self` 依然是【mgr 这个 Manager 实例】；
#      * 所以 describe 内部执行 `self.role()` 和 `self.calc_pay()` 时，Python 永远【从最底层的 Manager 类开始往上找】，
#        立刻命中 Manager 自己重写的 role()（"MGR"）和 calc_pay()！因此 3 个子类绝不要重复写 describe()！
#
# 4. 实战衔接 1：从 `input()` 动态创建不同子类，如何统一存进列表并多态调度？
#    - 第 54 题需要按名字查单个学生，所以用字典 students[name]；
#      本题不需要按名字查人，而是要按顺序批量发薪、算总薪资、找最高薪，所以用【一个普通列表 staff = []】统一装着所有员工对象即可！
#    - 示范（以车辆类 Vehicle / Car / Truck 为例看懂完整数据流）：
#        fleet = []
#        while True:
#            line = input().strip()
#            if not line:
#                break
#            parts = line.split()
#            if parts[0] == "CAR":
#                fleet.append(Car(parts[1], float(parts[2])))      # 不同子类实例直接 append 进同一个列表！
#            elif parts[0] == "TRUCK":
#                fleet.append(Truck(parts[1], float(parts[2]), int(parts[3])))
#        # 传进统一调度函数后，直接多态调用，完全不用写 if type(v) == ...：
#        for v in fleet:
#            print(v.describe())                                   # 自动执行 Car 或 Truck 自己的版本！
#
# 5. 实战衔接 2：`isinstance(obj, Class)` 参数/返回值与 ⚠️ 必避红灯（别写 elif！）：
#    - 签名与返回：`isinstance(对象, 类名) -> bool`。
#    - 包含规则：只要对象是该类【或其任意层级子类】的实例，一律返回 True（反过来父类实例不是子类类型）：
#        m = Manager("Grace", 8000, 2000, 5)
#        isinstance(m, Employee)  -> True   # Manager -> FullTime -> Employee，属于 Employee！
#        isinstance(m, FullTime)  -> True   # Manager 继承自 FullTime，也属于 FullTime！
#        isinstance(m, Manager)   -> True   # 本身就是 Manager
#        isinstance(m, Intern)    -> False  # 旁系子类，无关
#        type(m) == FullTime      -> False  # 对比：type 只认最直接的类，不认继承关系！
#    - ⚠️ 必避大坑（写统计代码时千万看清！）：
#      在 run_payroll 中统计 4 个类型的重叠计数时，【必须写 4 个彼此独立的 if】，绝不能写成 if / elif / elif！
#      原因：每个对象都满足 isinstance(emp, Employee)，一旦写成 elif，全都会被第 1 个 if 截走，后面 3 个永远为 0！
#
# 6. 实战衔接 3：列表里装的是“对象”时，怎么求最高薪 TOP？（避开下标报错！）
#    - 以前列表元素是小列表 `r = [name, dept, score]`，所以排序键写 `lambda r: (-r[2], r[0])`。
#    - 现在 `staff` 里每个元素 `e` 是【Employee 或其子类对象】（不能写 `e[0]`，否则报 TypeError: not subscriptable！），
#      要通过点号调方法、读属性来构造排序键：
#        top_emp = min(staff, key=lambda e: (-e.calc_pay(), e.name))
#        # 或者先排好序取第 0 个：top_emp = sorted(staff, key=lambda e: (-e.calc_pay(), e.name))[0]
#      注意：空列表 `staff == []` 时不能直接调 min(staff, ...)（会报 ValueError），先判断 `if staff:` 即可！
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
        self.name = name
        self.base = base

    def calc_pay(self) -> float:
        return self.base

    def role(self) -> str:
        return "EMP"

    def describe(self) -> str:
        return f"{self.name}[{self.role()}]:{self.calc_pay():.2f}"


class FullTime(Employee):
    def __init__(self, name: str, base: float, bonus: float):
        super().__init__(name, base)
        self.bonus = bonus

    def calc_pay(self) -> float:
        return super().calc_pay() + self.bonus

    def role(self) -> str:
        return "FULL"


class Intern(Employee):
    def __init__(self, name: str, base: float, days: int, daily_rate: float):
        super().__init__(name, base)
        self.days = days
        self.daily_rate = daily_rate

    def calc_pay(self) -> float:
        return min(super().calc_pay(), self.days * self.daily_rate)

    def role(self) -> str:
        return "INTERN"


class Manager(FullTime):
    def __init__(self, name: str, base: float, bonus: float, team_size: int):
        super().__init__(name, base, bonus)
        self.team_size = team_size

    def calc_pay(self) -> float:
        return super().calc_pay() + self.team_size * 200.0

    def role(self) -> str:
        return "MGR"


def run_payroll(staff: list[Employee]) -> tuple[list[str], float, dict[str, int]]:
    count = {"emp" : 0, "full" : 0, "mgr" : 0, "intern" : 0}
    total_pay = 0.0
    lines = []
    for stf in staff :
        total_pay += stf.calc_pay()
        if isinstance(stf, Employee) :
            count['emp'] += 1
        if isinstance(stf, FullTime) :
            count['full'] += 1
        if isinstance(stf, Intern) :
            count['intern'] += 1
        if isinstance(stf, Manager) :
            count['mgr'] += 1
        lines.append(stf.describe())
    return lines, total_pay, count


def main(): # 既然你没说，我就先不做数据的异常处理，应该没事吧
    lines = []
    while True :
        line = input().split()
        if not line :
            break
        if line[0] == "EMP" :
            cur = Employee(line[1], float(line[2]))
            lines.append(cur)
        elif line[0] == "FULL" :
            cur = FullTime(line[1], float(line[2]), float(line[3]))
            lines.append(cur)
        elif line[0] == "INTERN" :
            cur = Intern(line[1], float(line[2]), int(line[3]), float(line[4]))
            lines.append(cur)
        elif line[0] == "MGR" :
            cur = Manager(line[1], float(line[2]), float(line[3]), int(line[4]))
            lines.append(cur)
    record, total_pay, count = run_payroll(lines)
    for staff in record :
        print(f"PAY {staff}")
    print(f"TOTAL count={len(lines)} pay={total_pay:.2f}")
    print(f"ISINSTANCE emp={count['emp']} full={count['full']} mgr={count['mgr']} intern={count['intern']}")
    sorted_emp = sorted(lines, key = lambda e: (-e.calc_pay(), e.name))
    if sorted_emp :
        top_emp = sorted_emp[0]
        print(f"TOP={top_emp.name}:{top_emp.calc_pay():.2f}")
    else :
        print("TOP=NONE")


if __name__ == "__main__":
    main()
