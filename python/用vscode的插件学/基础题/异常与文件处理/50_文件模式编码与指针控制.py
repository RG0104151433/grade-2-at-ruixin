# 第 50 题：文件打开模式、编码、读写方法与指针 seek（第八部分基础题 2）
# 所属部分：八、异常与文件处理；题型：基础训练。
# 参考：课程课件 `lec7-files.pdf` / `files.ipynb`（文本 vs 二进制、open 模式、read/readline/readlines/write/writelines、
# w+ 与 seek(3) 字节偏移），结合《python基础教程（第三版）》第 11 章与《Python从入门到精通》13.1 节，自编题。
#
# 先学（本节重点：看清 open 模式矩阵、encoding='utf-8'、writelines 不换行以及字节指针 seek）：
#
# 1. 文本文件（str + encoding）vs 二进制文件（bytes）：
#    - **文本模式**（`'r'`/`'w'`/`'a'`/`'x'`/`'w+'`，默认带 `'t'`）：按字符编码把硬盘字节翻译成普通 `str`。
#      ⚠️ **Windows 必坑点**：国内 Windows 默认编码常常是 GBK，读写含中文文件时**务必显式写 `encoding="utf-8"`**，
#      否则很容易乱码或报 `UnicodeDecodeError`！在 UTF-8 中，常见英文/数字占 **1 字节**，常见中文汉字占 **3 字节**。
#    - **二进制模式**（`'rb'`/`'wb'`）：**绝对不能传 `encoding` 参数**（传了直接报 `ValueError`），
#      读/写的是原始字节串 `bytes`（`b'...'`），`len(raw_bytes)` 得到真实字节数。
#
# 2. `open()` 完整模式表与 `with` 上下文管理器：
#    - `open(path, mode="r", encoding=...)`：
#      * `'r'`：只读（默认，等价 `'rt'`）；**文件不存在直接抛 `FileNotFoundError`**；
#      * `'w'`：只写；文件存在则**清空原内容重写**，不存在则新建；
#      * `'x'`：**独占新建写**；文件不存在才创建，**文件若已存在直接抛 `FileExistsError`**（防止误覆盖重要文件！）；
#      * `'a'`：追加写；写到文件最末尾，不清空原内容（不存在则新建）；
#      * `'w+'` / `'r+'` / `'a+'`：带 `+` 表示可读可写；其中 `'w+'` 依然会先清空文件（不存在则新建）。
#    - **`with open(...) as f:`（推荐标准写法）**：
#        with open(path, "r", encoding="utf-8") as f:
#            text = f.read()
#      离开 `with` 缩进块时（哪怕中间报错了）Python 会**自动调用 `f.close()` 释放文件锁**，不用手动关闭。
#
# 3. 4 种读取方式与 2 种写入方式（看清返回类型与换行坑）：
#    - 读取（注意：**下面按行读取都会保留每行末尾的 `'\n'`**，常见需 `.rstrip("\r\n")` 清掉换行符）：
#      * `f.read(size=-1) -> str`：不传参一次读完整个文件（大文件占内存）；传 `size` 读前 `size` 个字符（或 `'rb'` 下前 `size` 字节）。
#      * `f.readline(size=-1) -> str`：每次只读**一行**；读到文件末尾后继续读返回空串 `""`。
#      * `f.readlines(hint=-1) -> list[str]`：把所有行一次性读成列表（每项末尾通常带有 `'\n'`）。
#      * `for line in f:`（最推荐）：流式逐行迭代文件对象，省内存且不用一次全部加载。
#    - 写入（重点区分返回值和换行行为！）：
#      * `f.write(s) -> int`：把字符串 `s` 写入文件，**返回本次写入的字符数**（文本模式）或字节数（二进制模式）。
#      * `f.writelines(lines) -> None`：把字符串序列连续写入，**没有返回值（返回 `None`），且绝对不会自动添加换行符 `'\n'`！**
#        例：`f.writelines(["alpha", "beta"])` 写进文件里是 `"alphabeta"`；要分行必须自己写 `f.writelines(f"{x}\n" for x in items)`！
#
# 4. 文件指针 `tell()` 与 `seek(offset)` 的字节陷阱：
#    - 刚用 `'w+'` 写完内容后，文件指针停在**文件最末尾**，此时直接调 `f.read()` 会读到空串 `""`！
#      必须先用 `f.seek(0)` 把指针拨回文件开头（第 0 字节），才能 `f.read()` 读出刚写进去的内容。
#    - `f.tell() -> int`：返回当前文件指针所在的**字节偏移量**（如 `"中文Py"` 是 4 个字符，占 `3+3+1+1 = 8` 字节，`write` 返 `4`，`tell()` 返 `8`！）。
#    - **⚠️ UTF-8 字节截断报错**：`seek(offset)` 按**字节**跳转而非按字符！
#      如果在 UTF-8 文本模式下用 `seek(1)` 停在某个 3 字节汉字的中间，紧接着 `read()` 就会直接触发 **`UnicodeDecodeError`**！
#
# 5. 考场与日常中的 `path` 怎么写？以及本题临时目录怎么传 `path`？
#    - **`path` 本质就是一个文件路径字符串 `str`，日常/考场主要有 3 种写法**：
#      1) 同目录相对路径（考场真题最常见，如 `open("info.txt", "r", encoding="utf-8")`）：文件与 .py 在一起，直接写文件名；
#      2) 子目录相对路径（推荐用正斜杠 `/`）：如 `"data/note.txt"`（Windows 下 Python 同样完全认正斜杠 `/`）；
#      3) Windows 完整路径（⚠️ 避开反斜杠转义坑！）：`"C:\test\note.txt"` 里 `\t` `\n` 会被误当成制表符和换行符报错！
#         必须改成原始字符串 **`r"C:\test\note.txt"`** 或正斜杠 **`"C:/test/note.txt"`**。
#    - **本题为什么用 `tempfile.TemporaryDirectory()`，以及 4 个 `path` 怎么拼**：
#        with tempfile.TemporaryDirectory() as workdir:
#            note_p = f"{workdir}/note.txt"      # 1) 先交给 w+ 写入 title，之后它就真实存在于硬盘上了
#            miss_p = f"{workdir}/missing.txt"   # 2) 故意不创建，传给 missing_path 专门触发 FileNotFoundError
#            raw_p  = f"{workdir}/raw.txt"       # 3) 测 writelines 不加换行
#            nl_p   = f"{workdir}/nl.txt"        # 4) 测 writelines 加换行 + 'a' 模式追加
#            # ⚠️ 这 3 个函数的调用都必须写在 with 缩进里面！离开 with 缩进后整个临时文件夹会被自动删除！
# 
# 输入（共 3 行，勿打印输入提示）：
# 第 1 行：一个非空文本串 `title`（可能包含中文与英文字母/数字）。
# 第 2 行：若干个空格分隔字符串 `items`（可能是空行，表示空列表 `[]`）。
# 第 3 行：一个非负整数 `seek_pos`（`0 <= seek_pos <= 20`，表示尝试移动到的字节偏移量）。
#
# 输出与约束（须在临时目录中真正完成磁盘文件读写操作，按 exact 严格匹配，限时 2 秒）：
# 【A. 指定函数契约（统一显式使用 UTF-8 编码读写文本，函数内不得打印输出）】
# 1. `write_and_reread_wplus(path: str, text: str) -> tuple[int, str, int, str]`：
#    以 `'w+'` 可写可读模式打开 `path`，将 `text` 写入并记录返回的写入字符数 `written_chars`；
#    **先不移动指针**尝试直接读取全部内容记为 `before_seek`，再获取当前指针位置记为 `pos_after_write`；
#    接着把指针拨回开头并再次读取全部内容记为 `after_seek`；返回四元组 `(written_chars, before_seek, pos_after_write, after_seek)`。
# 2. `test_modes_and_writelines(existing_path: str, missing_path: str, lines_path: str, lines_nl_path: str, items: list[str])`：
#    - 尝试以独占创建模式对已存在的 `existing_path` 打开写，捕获文件已存在异常记 `x_blocked = True`（未触发则 `False`）；
#    - 尝试以只读模式打开不存在的 `missing_path`，捕获文件缺失异常记 `missing_caught = True`（未触发则 `False`）；
#    - 以清空写模式打开 `lines_path`，用序列行写入方式把原样 `items`（**不额外加换行符**）写入，再以只读模式读回行列表记为 `raw_lines`；
#    - 以清空写模式打开 `lines_nl_path`，让 `items` 每项各自占一行写入，随后再用追加模式在末尾多写一行 `"END"`；
#      最后逐行读回 `lines_nl_path` 并去掉每行末尾换行符得到 `clean_lines`；
#    - 返回四元组 `(x_blocked, missing_caught, raw_lines, clean_lines)`。
# 3. `inspect_binary_and_seek(path: str, seek_pos: int) -> tuple[int, str]`：
#    - 用二进制只读模式打开 `path`，读取全部原始字节并统计总字节数 `byte_len`；
#    - 用 UTF-8 文本只读模式打开 `path`，把指针移动到字节位置 `seek_pos` 后尝试读取剩余文本：
#      * 若因截断多字节字符触发解码异常，返回 `(byte_len, "DECODE_ERR")`；
#      * 否则返回 `(byte_len, snippet)`（若读到的是空串，统一记为 `"EOF"`）。
#
# 【B. 主程序调用与 4 行输出顺序】
# 在 `main()` 中读入 3 行输入，在 `tempfile.TemporaryDirectory()` 临时目录中依次规划 4 个文件路径并顺序调用以上 3 个函数，打印 4 行：
# - 第 1 行：`WPLUS chars=<written_chars> before=<before_seek 或为空则印 EMPTY> tell=<pos_after_write> after=<after_seek>`
# - 第 2 行：`MODES x_blocked=<x_blocked> missing_caught=<missing_caught>`
# - 第 3 行：`WRITELINES no_nl=<raw_lines 用逗号无空格拼接，若空则印 EMPTY> | with_a=<clean_lines 用逗号无空格拼接>`
# - 第 4 行：`BIN bytes=<byte_len> seek_<seek_pos>=<snippet>`
#
# 样例输入：
# 中文Py
# alpha beta
# 1
#
# 样例输出：
# WPLUS chars=4 before=EMPTY tell=8 after=中文Py
# MODES x_blocked=True missing_caught=True
# WRITELINES no_nl=alphabeta | with_a=alpha,beta,END
# BIN bytes=8 seek_1=DECODE_ERR
# 说明："中文Py" 共 4 字符、8 字节；w+ 写后直接读为 EMPTY，seek(0) 后读出全文；writelines 不加换行符使 alpha 与 beta 粘在一起；
#       字节偏移 1 落入 UTF-8 汉字“中”(3字节)内部，文本读取触发 UnicodeDecodeError。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 对于文本 `"中文Py"`，为什么 `f.write()` 返回的字符数是 `4`，而紧接着 `f.tell()` 与 `'rb'` 二进制读到的长度却是 `8`？
# 2. 同样写入列表 `["alpha", "beta"]`，为什么 `raw_lines` 读出来是只有 1 项的 `["alphabeta"]`？如果给每项末尾手动加上 `'\n'` 再用 `writelines` 写入并追写 `'a'`，为何读回来还要清理行尾换行符？
#
# 评测：10 组测试集中在 评测/题库/50.json（重点自测汉字字节截断 vs 整字对齐 seek=3/6、到末尾或越界返回 EOF、空 items 列表与纯 ASCII 文本）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第50题”。
#
# 请在下面写你的代码：
import tempfile

def write_and_reread_wplus(path: str, text: str) -> tuple[int, str, int, str]:
    with open(path, "w+", encoding = "utf-8") as f:
        written_chars = f.write(text)
        before_seek = f.read()
        pos_after_write = f.tell()
        f.seek(0)
        after_read = f.read()
        return (written_chars, before_seek, pos_after_write, after_read)

def test_modes_and_writelines(existing_path: str, missing_path: str, lines_path: str, lines_nl_path: str, items: list[str]):
    x_blocked, missing_caught = False, False
    # 两个异常处理必须拆成两个独立的 try/except，否则第一个一报错第二个就永远跳过不执行
    try :
        with open(existing_path, "x", encoding = "utf-8") as f :
            f.write("should not happen")
    except FileExistsError :
        x_blocked = True
    try :
        with open(missing_path, "r", encoding = "utf-8") as f :
            f.read()
    except FileNotFoundError :
        missing_caught = True
    # writelines 不会自动加 \n，所以无换行写入后会粘成同一行
    with open(lines_path, "w", encoding = "utf-8") as f :
        f.writelines(items)
    with open(lines_path, "r", encoding = "utf-8") as f :
        raw_lines = f.readlines()
    # 每项末尾手动补 \n，再用 'a' 模式末尾追加 "END\n"，最后以 'r' 读回并清理行尾换行符
    with open(lines_nl_path, "w", encoding = "utf-8") as f :
        f.writelines(f"{s}\n" for s in items)
    with open(lines_nl_path, "a", encoding = "utf-8") as f :
        f.write("END\n")
    with open(lines_nl_path, "r", encoding = "utf-8") as f :
        clean_lines = [line.rstrip("\r\n") for line in f]
    return (x_blocked, missing_caught, raw_lines, clean_lines)


def inspect_binary_and_seek(path: str, seek_pos: int) -> tuple[int, str]:
    with open(path, "rb") as f :
        byte_len = len(f.read())
    # f.seek(seek_pos) 只是把字节指针拨到目标偏移；**真正读取内容靠后面的 f.read()**，切进汉字中间会触发 UnicodeDecodeError
    try :
        with open(path, "r", encoding = "utf-8") as f :
            f.seek(seek_pos)
            snippet = f.read()
        return (byte_len, snippet if snippet else "EOF")
    except UnicodeDecodeError :
        return (byte_len, "DECODE_ERR")

def main():
    title = input().strip()
    items = [x for x in input().split()]
    seek_pos = int(input())
    with tempfile.TemporaryDirectory() as workdir:
        note_p = f"{workdir}/note.txt"
        miss_p = f"{workdir}/missing.txt"
        raw_p  = f"{workdir}/raw.txt"
        nl_p   = f"{workdir}/nl.txt"
        written_chars, before_seek, pos_after_write, after_seek = write_and_reread_wplus(path = note_p, text = title)
        x_blocked, missing_caught, raw_lines, clean_lines = test_modes_and_writelines(
            existing_path = note_p,
            missing_path = miss_p,
            lines_path = raw_p,
            lines_nl_path = nl_p,
            items = items,
        )
        byte_len, snippet = inspect_binary_and_seek(path = note_p, seek_pos = seek_pos)
    print(f"WPLUS chars={written_chars} before={'EMPTY' if not before_seek else before_seek} tell={pos_after_write} after={after_seek or 'EMPTY'}")
    print(f"MODES x_blocked={x_blocked} missing_caught={missing_caught}")
    print(f"WRITELINES no_nl={','.join(raw_lines) if raw_lines else 'EMPTY'} | with_a={','.join(clean_lines)}")
    print(f"BIN bytes={byte_len} seek_{seek_pos}={snippet}")


if __name__ == "__main__":
    main()
    
# 思考1：文本模式下 f.write("中文Py") 返回的是按字符个数算的 4；而在 UTF-8 编码下每个中文汉字占 3 字节、每个英文字符占 1 字节，一共 3+3+1+1=8 字节，所以按字节计量的 f.tell() 和 'rb' 二进制读到的 bytes 长度都是 8。
# 思考2：因为 f.writelines(items) 只是把列表里的字符串首尾相接直接写入硬盘、绝不会自动补充 '\n'，所以 "alpha" 和 "beta" 粘连在了同一行里得 ["alphabeta"]；而当每项手动带上 '\n' 并在 'a' 模式继续写入 "END\n" 后，无论是 readlines() 还是 for line in f 都会把行尾的 '\n' 一并读入字符串里，如果不清理换行符再拼接或比对就会多出多余换行。