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
# 2. `__str__` vs `__repr__`（两个魔术方法的区别与写法）：
#    - `__str__(self) -> str`：面向【普通用户】的美观展示；执行 `print(obj)`、`str(obj)`、`f"{obj}"` 时自动调用。
#    - `__repr__(self) -> str`：面向【开发者调试 / 列表展示】的精确标识；执行 `repr(obj)`、或在列表里
#      `print([obj1, obj2])` 时自动调用（如果没写 `__str__`，`print(obj)` 也会退而求其次调用 `__repr__`）。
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
# 4. 父类 `sell()` / `inventory_value()` / `to_dict()` 调用 `self.unit_price()` 自动触发多态：
#    - 只要基类 `Item` 在 `sell`、`inventory_value`、`to_dict`、`__str__` 里都通过 **`self.unit_price()`** 取单价
#      （而不是写死 `self.price`！），子类 `DiscountItem` 只需要重写 `unit_price()` 和 `kind()`，
#      其余全部方法自动按折后价生效，一行重复代码都不用写！
#    - 对象列表排序与统计（在 `Store.summary()` 中）：
#      `items = list(self.__items.values())` 拿到所有商品对象后，可直接用对象方法/属性统计和排序：
#        ranked = sorted(items, key=lambda it: (-it.inventory_value(), it.sku))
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
        pass

    def get_stock(self) -> int:
        pass

    def restock(self, qty: int) -> None:
        pass

    def sell(self, qty: int) -> float:
        pass

    def unit_price(self) -> float:
        pass

    def inventory_value(self) -> float:
        pass

    def kind(self) -> str:
        pass

    def to_dict(self) -> dict:
        pass

    def __str__(self) -> str:
        pass

    def __repr__(self) -> str:
        pass


class DiscountItem(Item):
    def __init__(self, sku: str, name: str, price: float, stock: int, rate: float):
        pass

    def unit_price(self) -> float:
        pass

    def kind(self) -> str:
        pass


class Store:
    def __init__(self, title: str):
        pass

    def add_item(self, item: Item) -> None:
        pass

    def get_item(self, sku: str) -> Item:
        pass

    def restock(self, sku: str, qty: int) -> Item:
        pass

    def sell(self, sku: str, qty: int) -> float:
        pass

    def get_revenue(self) -> float:
        pass

    def summary(self) -> dict:
        pass


def main():
    pass


if __name__ == "__main__":
    main()
