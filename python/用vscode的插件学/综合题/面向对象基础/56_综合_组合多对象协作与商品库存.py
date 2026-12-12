# 第 56 题：组合多对象协作、继承多态、封装与 `__repr__`（第九部分综合题）
# 所属部分：九、面向对象基础；题型：综合训练（跨部分融合字典管理、异常分流、多关键字排序与双层 OOP 架构）。
# 参考：课程课件 `lec9-os-oop.pdf`（封装、继承、多态）与《Python编程三剑客》9.3 节（将实例用作属性——组合），自编题。
#
# 先学（本节重点：分清“组合 vs 继承”、吃透 `__repr__` 与 `__str__`、容器类与实体类协作及异常透传）：
#
# 1. 组合（Composition, has-a）vs 继承（Inheritance, is-a）—— 写多类程序时怎么选？
#    - **继承（is-a，“是一种”）**：折扣商品 `DiscountItem`【是一种】商品 `Item`，所以写 `class DiscountItem(Item):`。
#    - **组合（has-a，“拥有”）**：商店 `Store` 并不是“一种商品”，而是【拥有】一批商品！
#      所以绝不要让 `Store` 继承 `Item`，而是在 `Store.__init__` 里建一个私有字典把商品对象装起来：
#        class Store:
#            def __init__(self, title):
#                self.title = title
#                self.__items = {}      # 组合：键=sku字符串，值=Item 或 DiscountItem 对象！
#                self.__revenue = 0.0   # 私有累计营业额
#    - 对比第 54 题：第 54 题是把 `students = {}` 散放在 `main()` 里；本题升级成真正的 OOP 工程架构——
#      把“花名册字典”和“增/补货/售卖/汇总逻辑”全部封装进容器类 `Store`，`main()` 只管解析输入和打印！
#
# 2. 彻底讲透 `__str__` 与 `__repr__`（是什么？干什么？谁在调？和第 55 题 `describe()` 有何区别？）：
#    - **先破除误解**：`__str__` 和 `__repr__` 都【不是用来执行 print 的】，它们是 Python 官方留好的两个
#      “对象 -> 字符串翻译官（钩子函数）”：
#      * 操作对象：当前实例对象 `self`（参数只有 `self`，不收其他参数）；
#      * 做的事：把 `self` 的属性拼成一段文本；
#      * 返回值：【必须 return 一个 str 字符串】（绝不能在里面只写 print 不 return！）。
#    - **为什么需要它们？（和第 55 题普通方法 `describe()` 对比）**：
#      * 如果你完全不写 `__str__` / `__repr__`，直接 `print(pen)` 只会印出 `<__main__.Item object at 0x0000...>`（内存地址）！
#      * 第 55 题的 `describe()` 是我们随便起的普通方法名，Python 不认识它，每次必须显式写 `emp.describe()` 才能拿到文字；
#      * 而 `__str__` 与 `__repr__` 是 Python 官方规定的固定名字——只要在类里定义好，下面这些内置写法就会【自动替你调用】：
#        1) `print(obj)` / `str(obj)` / `f"ADD {obj}"`  -> 自动调 `obj.__str__()`（面向普通用户：美观易读）
#        2) `repr(obj)` / `f"{obj!r}"` / `print([obj])` -> 自动调 `obj.__repr__()`（面向开发者调试/列表展示：标清类名与关键参数）
#      * 保底关系：只写了 `__repr__` 没写 `__str__` 时，`print(obj)` 会退而借用 `__repr__`；反之则不会！
#    - **巧妙技巧（子类不用重写 `__repr__`！）**：
#      在基类 `Item` 里写：
#        def __repr__(self) -> str:
#            return f"{type(self).__name__}({self.sku!r}, stock={self.__stock})"
#      * `type(self).__name__` 会动态取当前对象真实类名字符串：普通商品得 `"Item"`，折扣商品自动得 `"DiscountItem"`！
#      * `{self.sku!r}` 中的 `!r` 等价于对 `self.sku` 调 `repr(...)`，会自动给字符串包上单引号，
#        例如 `sku="D01"` 时自动输出 `DiscountItem('D01', stock=2)`！
#
# 3. 跨类协作与“异常透传”（容器类 -> 实体类 -> `main()` 分流）：
#    - 当 `main()` 调用 `store.sell(sku, qty)` 时，两层类的分工极其清爽（类内都不写 `try/except`，直接 `raise` 往外甩）：
#      1) `Store.sell` 先查 `sku` 在不在 `self.__items` 里：不在直接 `raise KeyError(sku)`；
#      2) 找到了商品对象 `item`，直接委托它自己处理：`amount = item.sell(qty)`；
#      3) 如果 `qty <= 0` 或库存不足，`Item.sell` 会直接 `raise ValueError(...)`——异常直接穿透 `Store.sell` 甩回 `main()`，
#         下面的 `self.__revenue += amount` **根本不会执行**，营业额和库存双双保持原样！
#      4) `main()` 在最外层分别用 `except KeyError:`（打印 `NOT_FOUND`）和 `except ValueError:`（打印 `ERR SELL`）精准接住！
#
# 4. 什么是“多态”？什么叫“父类 `sell()` 调用 `self.unit_price()` 触发多态”？
#    - **一句话懂多态**：同一种调用写法（同一个方法名，如 `item.unit_price()`），面对不同类型的对象，自动表现出不同的计算行为，
#      调用方完全不用写 `if type(item) == DiscountItem: ... else: ...`！
#      （打比方：遥控器上同一个“播放键” `device.play()`，对着电视按放画面，对着音响按放声音，不用换按钮！）
#    - **什么叫“父类里调用 `self.unit_price()` 触发多态”？（按执行轨迹看清！）**：
#      假设折扣牛奶 `milk = DiscountItem("D01", "Milk", 10.0, 6, 0.8)`，当你执行 `milk.sell(4)` 时：
#      ① `DiscountItem` 没重写 `sell()` -> Python 顺着继承找到父类 `Item.sell`，并把 `milk` 传给 `self`；
#      ② 父类 `Item.sell` 执行到 `return self.unit_price() * qty` 时，因为此时的 `self` 是 `DiscountItem` 实例，
#         Python 会【重新从最底层的 DiscountItem 找 unit_price()】-> 命中折后价 8.0，返回 32.0！
#      ③ 反过来，如果 `Item.sell` 错写死了 `return self.price * qty`（绕过了 `self.unit_price()`），就没有触发多态，
#         卖折扣商品就会错按原价 10.0 * 4 = 40.0 算！
#      因此：只要基类 `Item` 在 `sell`/`inventory_value`/`to_dict`/`__str__` 中都调用 `self.unit_price()` 和 `self.kind()`，
#      子类 `DiscountItem` 只需要重写这 2 个小方法，其余方法全部自动按折后价生效！
#    - 对象列表排序与统计（在 `Store.summary()` 中）：
#      `items = list(self.__items.values())` 拿到所有商品对象后，可直接用对象方法/属性统计和排序：
#        ranked = sorted(items, key=lambda it: (-it.inventory_value(), it.sku))
#      （⚠️ 注意：对字典直接写 `for x in self.__items:` 拿到的是字符串键 `sku`，不是商品对象！取对象必用 `.values()`。）
#
# 5. 本题高频语法与实战细节补充（全部对应你在写题中遇到的疑问）：
#    - **`self.price` vs `self.unit_price()` 分工**：
#      `self.price` 是吊牌原价（普通/折扣商品均原样保存）；`self.unit_price()` 是实际售卖单价（折扣子类重写乘以 `rate`）。
#      凡算成交额、算货值、展示单价，一律调 `self.unit_price()`，不要直接用 `self.price`！
#    - **抛异常必写 `raise`，绝不写 `return ValueError`**：
#      `return ValueError` 只是把异常类当普通值返回（在 `__init__` 里甚至会报 `TypeError`），根本不会触发外层 `except`！
#      且类内部如果打算把 `KeyError`/`ValueError` 交给外层处理，不要画蛇添足写 `try/except` 再重抛，更不能 `except: return` 吞掉报错！
#    - **变量类型标注（如 `self.__items: dict[str, Item] = {}`）**：
#      冒号和类型只是写给人和编辑器的提示便利贴，运行时等价于 `self.__items = {}`（完全可以不写冒号部分）。
#    - **字典键存在判断 `if item.sku in self.__items:`**：
#      `x in 字典` 专门检查 `x` 是否是字典中的某个键（key），返回 `bool`；这里用来拦截重复商品编号 `sku`。
#    - **链式调用 `store.get_item(sku).get_stock()`**：
#      从左往右分两步理解：① `store.get_item(sku)` 返回一个商品对象 `item`；② 紧接着对这个 `item` 调 `.get_stock()`。
#      觉得一时转不过来时，拆成两行 `item = store.get_item(sku)` 与 `left = item.get_stock()` 完全等价！
#    - **`except EOFError: break` 与括号内多行相邻 f-string 拼接**：
#      在 `while True:` 里捕 `EOFError` 可防测试数据末尾无空行直接结束时崩溃；
#      在 `print(...)` 括号里紧挨着放两个 f-string（中间不加逗号！）Python 会自动把它们无缝拼成一个长字符串，纯粹为了换行美观！
#
# 输入（多行指令，以一个空行终止，勿打印输入提示）：
# 第 1 行：商店名称 `store_title`（非空无空格字符串）。
# 第 2 行起：若干行操作指令，以一个空行结束（可能直接为空行），每行属于以下 5 种之一（编号与商品名均不含空格）：
# - `ADD_STD <sku> <name> <price> <stock>`：上架普通商品；
# - `ADD_DISC <sku> <name> <price> <stock> <rate>`：上架折扣商品（折扣率 `rate`）；
# - `RESTOCK <sku> <qty>`：给指定商品补货；
# - `SELL <sku> <qty>`：售出指定商品；
# - `INFO <sku>`：查看指定商品的 `repr` 调试串与字典快照。
#
# 输出与约束（须完成 `Item`、`DiscountItem`、`Store` 三个类与 `main()`，库存与商店仓库/营业额须为私有属性，
#             类内方法不得写 input/print；按 exact 严格匹配，限时 2 秒）：
# 【A. 指定类契约】
# 1. `class Item`（普通商品基类）：
#    - `__init__(self, sku: str, name: str, price: float, stock: int)`：
#      * 校验：`sku` 与 `name` 去空白后均非空；`price` 非布尔且转浮点后 `> 0`；`stock` 非布尔、为整数且 `>= 0`；
#        任意一项不合法均主动抛出 `ValueError`；
#      * 属性：公有属性 `sku`、`name`、`price`（浮点），**私有属性 `__stock`**（整数）。
#    - `get_stock(self) -> int`：返回私有库存。
#    - `restock(self, qty: int) -> None`：`qty` 须为非布尔正整数（`> 0`），否则抛 `ValueError`；合法则增加私有库存。
#    - `sell(self, qty: int) -> float`：`qty` 须为非布尔正整数且不得超过当前库存，否则抛 `ValueError`；
#      合法则扣减库存，并按当前实际售卖单价计算返回本次成交额。
#    - `unit_price(self) -> float`：返回原价 `price`。
#    - `inventory_value(self) -> float`：返回剩余库存总货值（当前实际售卖单价 * 剩余库存）。
#    - `kind(self) -> str`：返回 `"STD"`。
#    - `to_dict(self) -> dict`：返回字典 `{"sku": ..., "name": ..., "kind": ..., "unit_price": 保留2位小数的四舍五入浮点, "stock": ...}`。
#    - `__str__(self) -> str`：返回 `"<sku>:<name>[<kind>]@<实际单价保留2位小数>x<库存>"`。
#    - `__repr__(self) -> str`：返回 `"<真实类名>('<sku>', stock=<库存>)"`（子类自动显示其自身类名，无需重写）。
#
# 2. `class DiscountItem(Item)`（折扣商品子类，继承自 `Item`）：
#    - `__init__(self, sku: str, name: str, price: float, stock: int, rate: float)`：
#      校验 `rate` 非布尔且满足 `0.0 < float(rate) <= 1.0`（否则抛 `ValueError`），复用父类初始化并保存公有浮点属性 `rate`。
#    - 重写 `unit_price(self) -> float`：在父类单价基础上乘以 `rate`。
#    - 重写 `kind(self) -> str`：返回 `"DISC"`。
#
# 3. `class Store`（商店管理容器类——组合持有多个商品对象）：
#    - `__init__(self, title: str)`：保存公有店名 `title`，初始化私有字典 `__items` 与私有浮点营业额 `__revenue = 0.0`。
#    - `add_item(self, item: Item) -> None`：若 `item.sku` 已存在则抛 `ValueError`，否则登记进私有仓库。
#    - `get_item(self, sku: str) -> Item`：找不到抛 `KeyError`，找到返回对应商品对象。
#    - `restock(self, sku: str, qty: int) -> Item`：定位商品并补货，返回该商品对象（不存在抛 `KeyError`，数量非法抛 `ValueError`）。
#    - `sell(self, sku: str, qty: int) -> float`：定位商品并售出，将成交额累加进私有营业额并返回成交额（失败时营业额不变）。
#    - `get_revenue(self) -> float`：返回累计营业额。
#    - `summary(self) -> dict`：返回字典：
#      `{"sku_count": 商品种数, "disc_count": 折扣商品个数, "total_stock": 总剩余件数, "total_value": 总剩余货值, "ranked": 按货值降序、同货值按sku升序排列的商品对象列表}`。
#
# 【B. 主程序响应与 2 行总结输出】
# 1. 逐条执行指令并按以下格式打印：
#    - `ADD_STD` / `ADD_DISC`：成功打印 `ADD <str(item)>`；捕获 `ValueError` 打印 `ERR ADD <sku>`；
#    - `RESTOCK`：成功打印 `RESTOCK <str(item)>`；捕获 `KeyError` 打印 `NOT_FOUND <sku>`；捕获 `ValueError` 打印 `ERR RESTOCK <sku>`；
#    - `SELL`：成功打印 `SELL <sku> amt=<成交额2位小数> left=<剩余库存>`；捕获 `KeyError` 打印 `NOT_FOUND <sku>`；捕获 `ValueError` 打印 `ERR SELL <sku>`；
#    - `INFO`：成功打印 `INFO <repr(item)> | dict=<sku>/<kind>/<unit_price 2位小数>/<stock>`；捕获 `KeyError` 打印 `NOT_FOUND <sku>`。
# 2. 全部指令结束后，输出 2 行汇总：
#    - 第 1 行：`STORE <title> skus=<sku_count> disc=<disc_count> stock=<total_stock> value=<total_value 2位小数> rev=<revenue 2位小数>`
#    - 第 2 行：`RANK <按 ranked 顺序将每项格式化为 "sku:货值2位小数" 并以逗号无空格拼接，空则印 NONE>`
#
# 样例输入：
# CampusMart
# ADD_STD P01 Pen 5.0 10
# ADD_DISC D01 Milk 10.0 6 0.8
# ADD_STD P01 DupPen 3.0 5
# SELL D01 4
# SELL D01 5
# RESTOCK P01 5
# INFO D01
# INFO Ghost
#
#
# 样例输出：
# ADD P01:Pen[STD]@5.00x10
# ADD D01:Milk[DISC]@8.00x6
# ERR ADD P01
# SELL D01 amt=32.00 left=2
# ERR SELL D01
# RESTOCK P01:Pen[STD]@5.00x15
# INFO DiscountItem('D01', stock=2) | dict=D01/DISC/8.00/2
# NOT_FOUND Ghost
# STORE CampusMart skus=2 disc=1 stock=17 value=91.00 rev=32.00
# RANK P01:75.00,D01:16.00
# 说明：D01 折后单价 8.00，售出 4 件成交 32.00 剩 2 件；再卖 5 件因库存不足抛 ValueError，营业额仍为 32.00；
#       最后 P01 货值 5*15=75.00，D01 货值 8*2=16.00，合计 91.00。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 为什么本题让 `DiscountItem` 继承 `Item`，却让 `Store` 通过私有字典组合持有 `Item`，而不让 `Store` 继承 `Item`？
# 2. 如果 `Item.sell()` 里不是调用 `self.unit_price()` 而是直接写成 `self.price * qty`，售卖 `DiscountItem` 会出现什么 Bug？`__str__` 与 `__repr__` 在使用场景上有什么区别？
#
# 评测：12 组测试集中在 评测/题库/56.json（重点自测空商店、0/负价格与折扣率越界、重复SKU跨类型拦截、售空再补货、同货值按SKU升序与中文名称）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第56题”。
#
# 请在下面写你的代码：


class Item:
    def __init__(self, sku: str, name: str, price: float, stock: int):
        sku_cur = sku.strip()
        name_cur = name.strip()
        # [修正] 抛异常必须用 raise，不能写 return ValueError
        if not sku_cur or not name_cur:
            raise ValueError("EMPTY_FIELD")
        if isinstance(price, bool) or isinstance(stock, bool) or not isinstance(stock, int):
            raise ValueError("INVALID_TYPE")
        price_cur = float(price)
        if price_cur <= 0 or stock < 0:
            raise ValueError("INVALID_RANGE")
        self.sku = sku_cur
        self.name = name_cur
        self.price = price_cur
        self.__stock = stock

    def get_stock(self) -> int:
        return self.__stock

    def restock(self, qty: int) -> None:
        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
            raise ValueError("INVALID_QTY")
        self.__stock += qty

    def sell(self, qty: int) -> float:
        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0 or qty > self.__stock:
            raise ValueError("INVALID_SELL")
        self.__stock -= qty
        # [修正] 必须调用多态方法 self.unit_price()（原写 self.price 会导致折扣商品按原价算钱！）
        return self.unit_price() * qty

    def unit_price(self) -> float:
        return self.price

    def inventory_value(self) -> float:
        return self.__stock * self.unit_price()

    def kind(self) -> str:
        return "STD"

    def to_dict(self) -> dict:
        # [修正] unit_price 契约要求是四舍五入的浮点数 round(..., 2)，不是字符串（否则外部 :.2f 会报错）
        return {
            "sku": self.sku,
            "name": self.name,
            "kind": self.kind(),
            "unit_price": round(self.unit_price(), 2),
            "stock": self.__stock,
        }

    def __str__(self) -> str:
        # [修正] self.kind 是方法必须加括号 ()，单价直接调 self.unit_price():.2f 最简洁
        return f"{self.sku}:{self.name}[{self.kind()}]@{self.unit_price():.2f}x{self.__stock}"

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.sku!r}, stock={self.__stock})"


class DiscountItem(Item):
    def __init__(self, sku: str, name: str, price: float, stock: int, rate: float):
        if isinstance(rate, bool):
            raise ValueError("BOOL_RATE")
        rate_cur = float(rate)
        if not (0.0 < rate_cur <= 1.0):
            raise ValueError("INVALID_RATE")
        super().__init__(sku, name, price, stock)
        self.rate = rate_cur

    def unit_price(self) -> float:
        # [优化] 用 super().unit_price() 复用父类单价计算
        return super().unit_price() * self.rate

    def kind(self) -> str:
        return "DISC"


class Store:
    def __init__(self, title: str):
        self.title = title
        # [解答] ": dict[str, Item]" 和 ": float" 是变量类型标注（只给人和编辑器看），运行时与 self.__items = {} / 0.0 完全等价
        self.__items: dict[str, Item] = {}
        self.__revenue: float = 0.0

    def add_item(self, item: Item) -> None:
        # [修正 & 解答] x in 字典 用于检查 x 是否已是字典里的某个键（返回 bool）；这里检查新商品的 sku 是否已在仓库里重复
        if item.sku in self.__items:
            raise ValueError("DUP_SKU")
        self.__items[item.sku] = item

    # [解答你的注释对比]
    # 1) self.__items[sku] 找不到键时本身就会直接抛出 KeyError，不需要在后面多写 if not item:，
    #    也不需要先 try/except KeyError 再重抛一遍 KeyError（画蛇添足）。
    # 2) 最清晰规范的写法：在 get_item 里显式判断 not in 并抛 KeyError，下面 restock 和 sell 直接复用 self.get_item(sku)！
    def get_item(self, sku: str) -> Item:
        if sku not in self.__items:
            raise KeyError(sku)
        return self.__items[sku]

    def restock(self, sku: str, qty: int) -> Item:
        item = self.get_item(sku)
        item.restock(qty)
        # [修正] 契约要求返回商品对象 item（不能访问外部类的私有属性 item.__stock）
        return item

    def sell(self, sku: str, qty: int) -> float:
        # [修正] 千万不要在这里 except ValueError: return 把错误吞掉！
        #        直接让 item.sell(qty) 的 ValueError 透传给外层 main()，此时 self.__revenue += amount 自动不会执行！
        item = self.get_item(sku)
        amount = item.sell(qty)
        self.__revenue += amount
        return amount

    def get_revenue(self) -> float:
        return self.__revenue

    def summary(self) -> dict:
        # [修正] 遍历字典的值必须用 self.__items.values()（直接 for x in self.__items 拿到的是字符串键 sku！）
        #        且 disc_count 值不要套花括号 {}（套了会变成 set 集合）
        items = list(self.__items.values())
        disc_count = sum(1 for it in items if isinstance(it, DiscountItem))
        total_stock = sum(it.get_stock() for it in items)
        total_value = sum(it.inventory_value() for it in items)
        ranked = sorted(items, key=lambda it: (-it.inventory_value(), it.sku))
        return {
            "sku_count": len(items),
            "disc_count": disc_count,
            "total_stock": total_stock,
            "total_value": total_value,
            "ranked": ranked,
        }


def main():
    store_title = input().strip()
    store = Store(store_title)
    while True:
        try:
            raw = input().strip()
        except EOFError: # 这个确实是我之前没想到的，得记下
            break
        if not raw:
            break
        line = raw.split()
        cmd = line[0]

        if cmd == "ADD_STD":
            sku = line[1]
            try:
                # [修正] store.add_item(cur) 必须放在 try 里面，这样重复 SKU 抛出的 ValueError 才能被接住！
                cur = Item(sku, line[2], float(line[3]), int(line[4]))
                store.add_item(cur)
            except ValueError:
                print(f"ERR ADD {sku}")
            else:
                # [修正] 打印商品对象 {cur} 触发 __str__，不是只打印编号 {line[1]}
                print(f"ADD {cur}")

        elif cmd == "ADD_DISC":
            sku = line[1]
            try:
                cur = DiscountItem(sku, line[2], float(line[3]), int(line[4]), float(line[5]))
                store.add_item(cur)
            except ValueError:
                print(f"ERR ADD {sku}")
            else:
                print(f"ADD {cur}")

        elif cmd == "RESTOCK":
            # [修正] 指令名是 RESTOCK（原写成了 RESTORE）
            sku = line[1]
            try:
                item = store.restock(sku, int(line[2]))
            except KeyError:
                print(f"NOT_FOUND {sku}")
            except ValueError:
                print(f"ERR RESTOCK {sku}")
            else:
                print(f"RESTOCK {item}")

        elif cmd == "SELL":
            sku = line[1]
            try:
                amount = store.sell(sku, int(line[2]))
                # [解答] 链式调用等价于两步：item = store.get_item(sku); left = item.get_stock()（先从商店取商品对象，再向商品要库存）
                left = store.get_item(sku).get_stock()
            except KeyError:
                print(f"NOT_FOUND {sku}")
            except ValueError:
                print(f"ERR SELL {sku}")
            else:
                print(f"SELL {sku} amt={amount:.2f} left={left}")

        elif cmd == "INFO":
            sku = line[1]
            try:
                item = store.get_item(sku)
            except KeyError:
                print(f"NOT_FOUND {sku}")
            else:
                d = item.to_dict()
                # [解答] 在括号内把两个字符串/f-string 紧挨着写（中间不加逗号），Python 会自动无缝拼成同一个长字符串，只是为了换行不超宽
                print(
                    f"INFO {repr(item)} | "
                    f"dict={d['sku']}/{d['kind']}/{d['unit_price']:.2f}/{d['stock']}"
                )

    s = store.summary()
    print(
        f"STORE {store.title} skus={s['sku_count']} disc={s['disc_count']} "
        f"stock={s['total_stock']} value={s['total_value']:.2f} rev={store.get_revenue():.2f}"
    )
    rank_str = (
        ",".join(f"{it.sku}:{it.inventory_value():.2f}" for it in s["ranked"])
        if s["ranked"]
        else "NONE"
    )
    print(f"RANK {rank_str}")


if __name__ == "__main__":
    main()

# 思考1：继承表达的是“is-a（是一种）”关系——DiscountItem 是一种商品，复用并扩展 Item 的全部行为；而组合表达的是“has-a（拥有）”关系——Store 不是一种商品，而是拥有并管理多个商品对象，因此通过私有字典 self.__items 组合持有 Item 实例才符合逻辑，也避免了把商店和商品的职责混为一谈。
# 思考2：如果 Item.sell() 直接写 self.price * qty 而不调用 self.unit_price()，就绕过了多态分发，售卖 DiscountItem 时会错按原价结算而不是折后价；__str__ 面向普通用户（在 print(obj)/str(obj)/f"{obj}" 时自动调用，强调美观易读），__repr__ 面向开发者调试与容器打印（在 repr(obj) 或 print([obj]) 时自动调用，强调准确标出真实类名与关键状态）。
