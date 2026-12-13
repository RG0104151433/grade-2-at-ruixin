# 第 57 题：账户状态机、跨对象原子转账与 OOP 五大高频陷阱（第九部分挑战题）
# 所属部分：九、面向对象基础；题型：挑战训练（第九部分压轴收官：综合封装、继承多态、组合容器、状态机与五大期末高频 OOP 陷阱）。
# 参考：课程课件 `lec9-os-oop.pdf` / `os-oop.ipynb`（私有属性陷阱、实例属性遮蔽、Apple.func() 漏 self 辨析）及《Python基础教程》第 7 章，自编挑战题。
#
# 先学（挑战题减少解法剧透，仅精讲 3 个最隐蔽的 OOP 高频陷阱与防线）：
#
# 1. 陷阱一：可变类属性共享陷阱 vs 防御性副本（为什么账本绝不能放类属性，返回列表要切片拷贝？）
#    - **错误写法（所有账户串账！）**：
#        class BadAccount:
#            logs = []                          # ❌ 类属性里放可变列表 []！所有账户共用这同一个列表！
#            def deposit(self, amt):
#                self.logs.append(amt)          # A 存钱，B 的 logs 里居然也多出一条！
#    - **正确写法**：凡是每个对象独立拥有的可变容器（`list`/`dict`/`set`），【必须】在 `__init__` 里写
#      `self.__logs = []` 为每个实例单独新建一份！
#    - **防御性副本**：对外提供 `get_logs(self)` 时，若直接 `return self.__logs`，外部拿到引用后写
#      `acc.get_logs().append("HACK")` 就能绕过封装把内部私有列表改脏！
#      必须返回浅拷贝 **`return self.__logs[:]`**（或 `self.__logs.copy()`），外部怎么改副本都不会伤到内部账本！
#
# 2. 陷阱二：实例属性“遮蔽（Shadowing）”类属性：
#    - 假设类属性 `Account.fee_rate = 0.01`。
#    - 读取 `self.fee_rate` 时，Python 先查【当前实例自己的属性】-> 找不到才去查【类属性 `Account.fee_rate`】。
#    - 因此：
#      * 对某一个特例账户 `c1` 执行 **`c1.fee_rate = 0.0`**，只会在 `c1` 自己身上新建一个实例属性 `fee_rate = 0.0`，
#        把类属性遮蔽掉，**不会修改 `Account.fee_rate`**！
#      * 之后再执行 **`Account.fee_rate = 0.05`** 调整全局费率：未遮蔽的普通账户 `a1` 立刻变成 `0.05`，
#        而已经拥有自己实例属性的 `c1` 依然保持 `0.0`！
#
# 3. 陷阱三：跨对象操作的“原子事务防线”（先全验，再动手！）：
#    - 在 `Bank.transfer(src_id, dst_id, amount)` 中，转出方扣款和转入方入账涉及【两个对象】。
#    - 如果傻傻地先扣了转出方的钱，再去调 `dst.deposit(amt)` 才发现转入方处于 `FROZEN` 冻结状态而报错，
#      转出方的钱就已经凭空蒸发了！
#    - **铁律**：在修改任何对象的余额和日志之前，必须先把所有前置条件全部校验完毕（双账户均存在、非自转、
#      双方均未冻结、金额合法、且“本金 + 手续费”不超过转出方最大可取上限），全部通过后再同步扣款和入账！
#      （另外提示：浮点比较防微小精度误差，可按 `total_debit > limit + 1e-9` 判断超限。）
#
# 输入（多行指令，以一个空行终止，勿打印输入提示）：
# 第 1 行：银行名称 `bank_name`（非空无空格字符串）。
# 第 2 行起：若干行操作指令，以一个空行结束（可能直接为空行），每行属于以下 10 种之一（ID 与户名不含空格）：
# - `OPEN_BASIC <id> <owner> <bal>`：开立基础账户；
# - `OPEN_CREDIT <id> <owner> <bal> <limit>`：开立信用透支账户（信用额度 `limit`）；
# - `DEP <id> <amt>`：向指定账户存款；
# - `WD <id> <amt>`：从指定账户取款；
# - `FREEZE <id>` / `UNFREEZE <id>`：冻结 / 解冻指定账户；
# - `XFER <src_id> <dst_id> <amt>`：跨账户转账（由转出方额外承担手续费）；
# - `RATE_ALL <rate>`：修改全局类属性费率 `Account.fee_rate`；
# - `RATE_ONE <id> <rate>`：仅给单个账户实例挂上专属费率 `acc.fee_rate`（遮蔽类属性）；
# - `HACK <id> <val>`：类外强行给 `acc.__balance` 赋值，并向 `acc.get_logs()` 返回的列表追加 `"HACK"`（验证双重封装免疫）。
#
# 输出与约束（须完成 `Account`、`CreditAccount`、`Bank` 三个类与 `main()`；余额、冻结状态、流水账本与银行账户字典均为私有属性，
#             类内方法不得写 input/print；按 exact 严格匹配，限时 2 秒）：
# 【A. 指定类契约】
# 1. `class Account`（基础账户基类）：
#    - 类属性：`fee_rate = 0.01`、`total_accounts = 0`（统计所有通过 `Account.__init__` 校验成功创建的账户对象总数）。
#    - `__init__(self, acc_id: str, owner: str, balance: float = 0.0)`：
#      校验 `acc_id` 与 `owner` 去空白非空、`balance` 非布尔且转浮点 `>= 0.0`（否则抛 `ValueError`）；
#      保存公有 `acc_id`、`owner`，私有 `__balance`（浮点）、`__frozen = False`、`__logs = []`，并将类属性计数加 1。
#    - `get_balance(self) -> float`、`is_frozen(self) -> bool`、`get_logs(self) -> list[str]`（须返回副本，防止外部篡改内部账本）、
#      `kind(self) -> str`（返回 `"BASIC"`）、`freeze(self) -> None`、`unfreeze(self) -> None`。
#    - `max_withdraw_limit(self) -> float`：基础账户可取上限等于当前余额。
#    - `transfer_fee(self, amount: float) -> float`：按当前对象生效的 `fee_rate * float(amount)` 返回手续费（支持实例遮蔽）。
#    - `deposit(self, amount: float) -> None`：若冻结抛 `RuntimeError`；若 `amount` 为布尔或 `<= 0` 抛 `ValueError`；
#      合法则入账并向私有流水追加 `"+<金额2位小数>"`。
#    - `withdraw(self, amount: float) -> None`：若冻结抛 `RuntimeError`；若 `amount` 为布尔、`<= 0` 或超过当前账户最大可取上限抛 `ValueError`；
#      合法则扣款并向私有流水追加 `"-<金额2位小数>"`。
#    - `__str__(self) -> str`：返回 `"<id>:<owner>[<kind>/<ACTIVE或FROZEN>]=<余额2位小数>"`；
#    - `__repr__(self) -> str`：返回 `"<真实类名>('<id>', bal=<余额2位小数>)"`。
#
# 2. `class CreditAccount(Account)`（信用透支子类，继承自 `Account`）：
#    - `__init__(self, acc_id: str, owner: str, balance: float = 0.0, credit_limit: float = 0.0)`：
#      先校验 `credit_limit` 非布尔且 `>= 0.0`（非法直接抛 `ValueError` 且不得增加 `Account.total_accounts`），
#      再复用父类初始化并保存公有浮点属性 `credit_limit`。
#    - 重写 `max_withdraw_limit(self) -> float`：允许透支，返回 `当前余额 + credit_limit`（不得重复实现 `withdraw`）。
#    - 重写 `kind(self) -> str`：返回 `"CREDIT"`。
#
# 3. `class Bank`（银行管理容器类——组合持有多个账户）：
#    - `__init__(self, name: str)`：公有 `name`，私有账户字典 `__accounts`。
#    - `open_account(self, acc: Account) -> None`：若 `acc.acc_id` 已存在抛 `ValueError`，否则登记入库。
#    - `get_account(self, acc_id: str) -> Account`：不存在抛 `KeyError`，存在返回对应账户对象。
#    - `transfer(self, src_id: str, dst_id: str, amount: float) -> float`（跨对象原子转账）：
#      严格按以下顺序校验：① 先确认 `src_id` 与 `dst_id` 均存在（缺任一方抛 `KeyError`）；② 不得同账户自转（抛 `ValueError`）；
#      ③ 双方均不得处于冻结状态（任一方冻结抛 `RuntimeError`）；④ `amount` 非布尔且 `> 0`，且 `amount + fee` 不超过转出方最大可取上限（否则抛 `ValueError`）；
#      ⑤ 全部通过后一次性完成转出方扣除 `amount + fee`、转入方存入 `amount`，返回手续费 `fee`（任何失败不得改变双方余额与日志）。
#    - `report(self) -> dict`：返回字典
#      `{"total_accounts": Account.total_accounts, "alive": 存活账户数, "credit_cnt": 信用账户数, "frozen_cnt": 当前冻结数, "total_balance": 全部余额总和, "ranked": 按当前余额降序、同余额按acc_id升序排列的账户对象列表}`。
#
# 【B. 主程序响应与 2 行汇总输出】
# 1. 逐条执行指令并严格按以下格式打印：
#    - `OPEN_BASIC` / `OPEN_CREDIT`：成功 `OPEN <str(acc)>`；`ValueError` -> `ERR OPEN <id>`；
#    - `DEP`：成功 `DEP <id> bal=<余额2位小数>`；`KeyError` -> `NOT_FOUND <id>`；`RuntimeError` -> `FROZEN <id>`；`ValueError` -> `ERR DEP <id>`；
#    - `WD`：成功 `WD <id> bal=<余额2位小数>`；`KeyError` -> `NOT_FOUND <id>`；`RuntimeError` -> `FROZEN <id>`；`ValueError` -> `ERR WD <id>`；
#    - `FREEZE` / `UNFREEZE`：成功 `STATE <str(acc)>`；`KeyError` -> `NOT_FOUND <id>`；
#    - `XFER`：成功 `XFER <src_id>-><dst_id> amt=<amt 2位小数> fee=<fee 2位小数>`；`KeyError` -> `NOT_FOUND XFER`；`RuntimeError` -> `FROZEN XFER`；`ValueError` -> `ERR XFER`；
#    - `RATE_ALL`：更新类属性后打印 `RATE_ALL <Account.fee_rate 3位小数>`；
#    - `RATE_ONE`：不存在 `NOT_FOUND <id>`；否则挂实例属性并打印 `RATE_ONE <id> inst=<acc.fee_rate 3位小数> cls=<Account.fee_rate 3位小数>`；
#    - `HACK`：不存在 `NOT_FOUND <id>`；否则执行外部赋值与篡改副本后打印 `HACK <id> outer=<外部属性值2位小数> inner=<内部真实余额2位小数> logs=<内部日志条数>`。
# 2. 全部指令结束后打印 2 行汇总：
#    - 第 1 行：`BANK <bank.name> opened=<total_accounts> alive=<alive> credit=<credit_cnt> frozen=<frozen_cnt> sum=<total_balance 2位小数>`
#    - 第 2 行：`RANK <按 ranked 顺序将每项格式化为 "<id>:<余额2位小数>(<日志条数>)" 并以逗号无空格拼接，空则 NONE>`
#
# 样例输入：
# RuixinBank
# OPEN_BASIC A1 Alice 100
# OPEN_CREDIT C1 Bob 50 100
# RATE_ONE C1 0.00
# RATE_ALL 0.05
# XFER A1 C1 40
# XFER C1 A1 120
# FREEZE A1
# XFER C1 A1 10
# HACK A1 9999
#
#
# 样例输出：
# OPEN A1:Alice[BASIC/ACTIVE]=100.00
# OPEN C1:Bob[CREDIT/ACTIVE]=50.00
# RATE_ONE C1 inst=0.000 cls=0.010
# RATE_ALL 0.050
# XFER A1->C1 amt=40.00 fee=2.00
# XFER C1->A1 amt=120.00 fee=0.00
# STATE A1:Alice[BASIC/FROZEN]=178.00
# FROZEN XFER
# HACK A1 outer=9999.00 inner=178.00 logs=2
# BANK RuixinBank opened=2 alive=2 credit=1 frozen=1 sum=148.00
# RANK A1:178.00(2),C1:-30.00(2)
# 说明：C1 提前用 RATE_ONE 挂上实例属性 fee_rate=0.00 遮蔽了类属性，因此后续 RATE_ALL 0.05 只让 A1 变 5% 费率，
#       C1 依然免手续费并可透支至 -30.00；A1 冻结后 C1->A1 转账原子失败，双方余额与日志均不变；HACK 既改不动私有余额也改不动内部日志。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 如果把 `self.__logs = []` 误写成类属性 `logs = []` 放在 `class Account:` 顶层，当 A1 存钱、A2 没动时，查看 A2 的日志会发生什么？
# 2. 回看老师课件 `os-oop.ipynb` 末尾经典排错题：若在 `class Apple:` 里定义 `def func1(b):`（漏写 `self`），用实例 `a = Apple(); a.func1(10)` 调用会报什么错？为什么用类名 `Apple.func1(10)` 反而不会报参数个数错？
#
# 评测：12 组测试集中在 评测/题库/57.json（重点自测非法开户不增计数 vs 重复ID增opened、冻结/解冻、原子转账失败零扣款、信用透支恰好触顶、实例遮蔽费率与 HACK 双重防护）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第57题”。
#
# 请在下面写你的代码：


class Account:
    fee_rate = 0.01           # [陷阱三-类属性] 全局默认手续费率；注意类内读取要用 self.fee_rate 才能被实例属性遮蔽
    total_accounts = 0        # [类属性计数] 统计所有通过 Account.__init__ 校验成功创建的对象总数

    def __init__(self, acc_id: str, owner: str, balance: float = 0.0):
        if not acc_id.strip() or not owner.strip():
            raise ValueError("EMPTY_FIELD")
        # [原代码] if isinstance(balance, bool) or balance < 0.0 :
        # [修正] 先拦截 bool，再转 float(balance) 校验 >= 0.0，确保传入字符串/整数也能正确转为浮点
        if isinstance(balance, bool):
            raise ValueError("BOOL_BALANCE")
        bal = float(balance)
        if bal < 0.0:
            raise ValueError("NEG_BALANCE")
        self.acc_id = acc_id.strip()
        self.owner = owner.strip()
        # [原代码] self.__balance = balance
        self.__balance = bal
        self.__frozen = False
        self.__logs = []      # [陷阱二-可变属性必须放 __init__] 每个账户独占一份列表，绝不能放到 class 顶层！
        Account.total_accounts += 1
 
    def get_balance(self) -> float:
        return self.__balance

    def is_frozen(self) -> bool:
        return self.__frozen

    def get_logs(self) -> list[str]:
        return self.__logs[:]  # [陷阱二-防御性拷贝] 返回浅拷贝，外部 append 不会污染内部私有账本

    def kind(self) -> str:
        return "BASIC"

    def freeze(self) -> None:
        self.__frozen = True

    def unfreeze(self) -> None:
        self.__frozen = False

    def max_withdraw_limit(self) -> float:
        return self.__balance

    def transfer_fee(self, amount: float) -> float:
        # [陷阱三-读取 self.fee_rate] 先查实例自身属性，没有再退回类属性 Account.fee_rate
        return self.fee_rate * float(amount)

    def deposit(self, amount: float) -> None:
        if self.__frozen:
            raise RuntimeError("FROZEN")
        # [原代码] if isinstance(amount, bool) or amount <= 0 :
        # [修正] 先拦截 bool 再转 float，防止传入字符串时报错 TypeError
        if isinstance(amount, bool):
            raise ValueError("BOOL_AMOUNT")
        amt = float(amount)
        if amt <= 0.0:
            raise ValueError("NON_POSITIVE")
        self.__balance += amt
        self.__logs.append(f"+{amt:.2f}")

    def withdraw(self, amount: float) -> None:
        if self.__frozen:
            raise RuntimeError("FROZEN")
        # [原代码] if isinstance(amount, bool) or amount <= 0 or amount > self.__balance :
        # [修正][陷阱四-多态上限] 必须调用 self.max_withdraw_limit() 而不是写死 self.__balance！
        # 这样子类 CreditAccount 继承 withdraw 时会自动按“余额 + 信用额度”放行透支，且加 1e-9 防浮点误差
        if isinstance(amount, bool):
            raise ValueError("BOOL_AMOUNT")
        amt = float(amount)
        if amt <= 0.0 or amt > self.max_withdraw_limit() + 1e-9:
            raise ValueError("INVALID_WITHDRAW")
        self.__balance -= amt
        self.__logs.append(f"-{amt:.2f}")

    def __str__(self) -> str:
        # [微调] 抽出 state 变量，避免 f-string 嵌套双引号在 Python 3.11 及以下版本报语法错
        state = "FROZEN" if self.__frozen else "ACTIVE"
        return f"{self.acc_id}:{self.owner}[{self.kind()}/{state}]={self.__balance:.2f}"

    def __repr__(self) -> str:
        # [原代码] return f"{type(self).__name__}({self.acc_id}, bal={self.__balance:.2f})"
        # [修正] 契约要求 acc_id 外侧带单引号："<真实类名>('<id>', bal=<余额2位小数>)"
        return f"{type(self).__name__}('{self.acc_id}', bal={self.__balance:.2f})"


class CreditAccount(Account):
    def __init__(self, acc_id: str, owner: str, balance: float = 0.0, credit_limit: float = 0.0):
        # [做得很好！][陷阱五-计数时机] 先校验 credit_limit，非法直接抛错，避免 super().__init__ 白白把 total_accounts 加 1
        if isinstance(credit_limit, bool):
            raise ValueError("BOOL_LIMIT")
        limit = float(credit_limit)
        if limit < 0.0:
            raise ValueError("NEG_LIMIT")
        super().__init__(acc_id, owner, balance)
        self.credit_limit = limit

    def max_withdraw_limit(self) -> float:
        # [原代码] return self.credit_limit + self.__balance
        # [修正][陷阱一-私有属性改名] __balance 属于父类 Account（真实名 _Account__balance）；
        # 子类里写 self.__balance 会被改名为 _CreditAccount__balance 导致 AttributeError！必须调公开接口 get_balance()
        return self.get_balance() + self.credit_limit

    def kind(self) -> str:
        return "CREDIT"


class Bank:
    def __init__(self, name: str):
        self.name = name
        self.__accounts: dict[str, Account] = {}

    def open_account(self, acc: Account) -> None:
        # [原代码] if acc.acc_id :
        # [修正] 非空字符串 bool("A1") 永远为 True！判断“ID 是否已存在”必须用 `in self.__accounts` 查字典键
        if acc.acc_id in self.__accounts:
            raise ValueError("DUP_ID")
        self.__accounts[acc.acc_id] = acc

    def get_account(self, acc_id: str) -> Account:
        if acc_id not in self.__accounts:
            raise KeyError(acc_id)
        return self.__accounts[acc_id]

    def transfer(self, src_id: str, dst_id: str, amount: float) -> float:
        # [陷阱五-跨对象原子事务] 以下 ①～④ 全部校验通过后，才在第 ⑤ 步同步修改双方余额与流水
        # ① 先确认双方均存在（缺任一方抛 KeyError）
        src_account = self.get_account(src_id)
        dst_account = self.get_account(dst_id)
        # ② 不得同账户自转
        if src_id == dst_id:
            raise ValueError("SELF_TRANSFER")
        # ③ 双方均不得冻结
        # [原代码] if src_account.__frozen == True or dst_account.__frozen == True :
        # [修正][陷阱一-跨类禁止直访私有属性] Bank 中不能访问 Account 的 __frozen，必须调公开方法 is_frozen()
        if src_account.is_frozen() or dst_account.is_frozen():
            raise RuntimeError("FROZEN")
        # ④ 校验金额非布尔、> 0，且“本金 + 手续费”不超过转出方最大可取上限
        # [原代码] if isinstance(amount, bool) or amount <= 0 or amount > src_account.max_withdraw_limit() :
        # [修正] 之前漏算了手续费 fee！必须校验 amt + fee <= max_withdraw_limit() + 1e-9
        if isinstance(amount, bool):
            raise ValueError("BOOL_AMOUNT")
        amt = float(amount)
        if amt <= 0.0:
            raise ValueError("NON_POSITIVE")
        fee = src_account.transfer_fee(amt)
        total_debit = amt + fee
        if total_debit > src_account.max_withdraw_limit() + 1e-9:
            raise ValueError("INSUFFICIENT")
        # ⑤ 全部通过，一次性完成扣款与入账
        src_account.withdraw(total_debit)
        dst_account.deposit(amt)
        return fee

    def report(self) -> dict:
        credit_cnt = 0
        frozen_cnt = 0
        total_balance = 0.0
        # [原代码] for account in self.__accounts :
        # [修正] 直接遍历字典得到的是 key（字符串 acc_id），要遍历账户对象必须用 .values()！
        accs = list(self.__accounts.values())
        for account in accs:
            if isinstance(account, CreditAccount):
                credit_cnt += 1
            # [原代码] if account.__frozen == True : / total_balance += account.__balance
            # [修正][陷阱一] 跨类必须调用 is_frozen() 和 get_balance()
            if account.is_frozen():
                frozen_cnt += 1
            total_balance += account.get_balance()
        # [原代码] 字典值全部套了 {...}（把值包成了 set 集合，且 {sorted(...)} 会报 list 不可哈希 TypeError！），
        #          且 sorted(self.__accounts, ...) 遍历的是字符串键并直访了私有 __balance
        # [修正] 字典字面量的 value 直接写表达式，不要套花括号！
        ranked = sorted(accs, key=lambda acc: (-acc.get_balance(), acc.acc_id))
        return {
            "total_accounts": Account.total_accounts,
            "alive": len(accs),
            "credit_cnt": credit_cnt,
            "frozen_cnt": frozen_cnt,
            "total_balance": total_balance,
            "ranked": ranked,
        }


def main():
    bank_name = input().strip()
    bank = Bank(bank_name)
    # [原代码] acc_record = {}
    # [修正] 不要在 main() 里另建字典绕过 Bank！所有账户统一由 bank.open_account / bank.get_account 管理
    while True:
        try:
            line = input().strip()
        except EOFError:
            break
        if not line:
            break
        cur = line.split()
        cmd = cur[0]

        if cmd == "OPEN_BASIC":
            acc_id = cur[1]
            try:
                # [原代码] acc_record[id] = Account(cur[1], cur[2], cur[3])
                # [修正] cur[3] 是字符串，先转 float；先造对象再交给 bank.open_account 登记（重复 ID 会抛 ValueError）
                acc = Account(acc_id, cur[2], float(cur[3]))
                bank.open_account(acc)
            except ValueError:
                print(f"ERR OPEN {acc_id}")
            else:
                print(f"OPEN {acc}")

        elif cmd == "OPEN_CREDIT":
            acc_id = cur[1]
            try:
                # [原代码] acc_record[id] = CreditAccount(id, cur[2], cur[3], cur[4])
                acc = CreditAccount(acc_id, cur[2], float(cur[3]), float(cur[4]))
                bank.open_account(acc)
            except ValueError:
                print(f"ERR OPEN {acc_id}")
            else:
                print(f"OPEN {acc}")

        elif cmd == "DEP":
            acc_id = cur[1]
            try:
                cur_acc = bank.get_account(acc_id)
                cur_acc.deposit(float(cur[2]))
            except KeyError:
                # [原代码] print(f"NOT FOUND {cur[1]}")  # 少了下划线！
                print(f"NOT_FOUND {acc_id}")
            except RuntimeError:
                print(f"FROZEN {acc_id}")
            except ValueError:
                print(f"ERR DEP {acc_id}")
            else:
                # [原代码] print(f"DEP {id} bal={cur_acc.__balance:.2f}")  # 类外不能直访私有属性！
                print(f"DEP {acc_id} bal={cur_acc.get_balance():.2f}")

        elif cmd == "WD":
            acc_id = cur[1]
            try:
                cur_acc = bank.get_account(acc_id)
                cur_acc.withdraw(float(cur[2]))
            except KeyError:
                print(f"NOT_FOUND {acc_id}")
            except RuntimeError:
                print(f"FROZEN {acc_id}")
            except ValueError:
                print(f"ERR WD {acc_id}")
            else:
                # [原代码] print(f"WD {id}, bal")
                print(f"WD {acc_id} bal={cur_acc.get_balance():.2f}")

        # [补全] 冻结与解冻状态机指令
        elif cmd == "FREEZE":
            acc_id = cur[1]
            try:
                cur_acc = bank.get_account(acc_id)
                cur_acc.freeze()
            except KeyError:
                print(f"NOT_FOUND {acc_id}")
            else:
                print(f"STATE {cur_acc}")

        elif cmd == "UNFREEZE":
            acc_id = cur[1]
            try:
                cur_acc = bank.get_account(acc_id)
                cur_acc.unfreeze()
            except KeyError:
                print(f"NOT_FOUND {acc_id}")
            else:
                print(f"STATE {cur_acc}")

        # [补全][陷阱五-跨对象原子转账] 转账全校验封装在 bank.transfer 内，外层按 3 类异常分流
        elif cmd == "XFER":
            src_id, dst_id = cur[1], cur[2]
            try:
                amt = float(cur[3])
                fee = bank.transfer(src_id, dst_id, amt)
            except KeyError:
                print("NOT_FOUND XFER")
            except RuntimeError:
                print("FROZEN XFER")
            except ValueError:
                print("ERR XFER")
            else:
                print(f"XFER {src_id}->{dst_id} amt={amt:.2f} fee={fee:.2f}")

        # [补全][陷阱三-全局类属性 vs 单实例遮蔽]
        elif cmd == "RATE_ALL":
            Account.fee_rate = float(cur[1])      # 改类属性：影响所有“没挂自己实例属性”的账户
            print(f"RATE_ALL {Account.fee_rate:.3f}")

        elif cmd == "RATE_ONE":
            acc_id = cur[1]
            try:
                cur_acc = bank.get_account(acc_id)
                cur_acc.fee_rate = float(cur[2])  # 只给该实例新建专属属性，遮蔽类属性，不改 Account.fee_rate
            except KeyError:
                print(f"NOT_FOUND {acc_id}")
            else:
                print(f"RATE_ONE {acc_id} inst={cur_acc.fee_rate:.3f} cls={Account.fee_rate:.3f}")

        # [补全][陷阱一 + 陷阱二 双重封装免疫演练]
        elif cmd == "HACK":
            acc_id = cur[1]
            try:
                cur_acc = bank.get_account(acc_id)
                cur_acc.__balance = float(cur[2])  # 陷阱一：类外赋值只是挂了个假属性 "__balance"，动不到 "_Account__balance"
                cur_acc.get_logs().append("HACK")  # 陷阱二：get_logs() 返回的是切片副本，append 动不到内部 self.__logs
            except KeyError:
                print(f"NOT_FOUND {acc_id}")
            else:
                print(
                    f"HACK {acc_id} outer={cur_acc.__balance:.2f} "
                    f"inner={cur_acc.get_balance():.2f} logs={len(cur_acc.get_logs())}"
                )

    # [补全] 全部指令结束后的 2 行汇总输出
    r = bank.report()
    print(
        f"BANK {bank.name} opened={r['total_accounts']} alive={r['alive']} "
        f"credit={r['credit_cnt']} frozen={r['frozen_cnt']} sum={r['total_balance']:.2f}"
    )
    rank_str = (
        ",".join(f"{a.acc_id}:{a.get_balance():.2f}({len(a.get_logs())})" for a in r["ranked"])
        if r["ranked"]
        else "NONE"
    )
    print(f"RANK {rank_str}")


# [参考思考]
# 1. 若把 logs = [] 误写成类属性，所有 Account 实例共用内存中同一个 list 对象；
#    A1 存钱往 logs 里 append 后，从未动过的 A2 调用 get_logs() 也会看到 A1 的流水（严重“串账”）。
# 2. 用实例调用 a.func1(10) 时，Python 会自动把实例 a 作为第 1 个隐式实参传进去，实际传入了 (a, 10) 共 2 个参数，
#    但 def func1(b): 只收 1 个位置参数，于是报 TypeError: Apple.func1() takes 1 positional argument but 2 were given；
#    而用类名调用 Apple.func1(10) 时不会自动传实例，只传了 10 这 1 个参数正好赋给 b，所以不会报参数个数错。


if __name__ == "__main__":
    main()
