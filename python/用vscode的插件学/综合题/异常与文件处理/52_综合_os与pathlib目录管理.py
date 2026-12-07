# ==========================================
# 第52题：os / pathlib / shutil 目录与路径管理综合
# 难度：综合（第八部分：异常与文件处理，第 4/5 题）
# 考点：os 目录与文件操作、os.path 路径解析、os.walk 遍历、shutil 递归删除、pathlib.Path 面向对象路径
# ==========================================

# ------------------------------------------
# 先学：为什么既学 os/os.path，又学 pathlib 和 shutil？
# ------------------------------------------
# 在实际做自动化脚本或工程项目时，你几乎天天要跟“文件夹”和“路径”打交道：
# 创建目录、检查文件存不存在、按后缀筛选文件、重命名移动、最后清理临时目录。
# Python 标准库里有三组最常用的路径与目录工具：
# 1) os 与 os.path：最经典、最底层（基于字符串路径 str），几乎所有老代码和面试都会考；
# 2) pathlib.Path：Python 3.4+ 推荐的现代写法（把路径封装成对象），用 / 就能直接拼路径，写法更清爽；
# 3) shutil（shell utilities）：补充 os 做不到的“高层批量操作”，比如一次删掉非空文件夹。
#
# 下面对每个用到的函数，都按“参数含义 -> 操作对象 -> 达到效果 -> 返回值 -> 常见报错”讲清楚：
#
# ==================== 一、os 模块：目录与系统操作 ====================
#
# 1. os.mkdir(path)
# - 参数含义：path 是要创建的单层目录路径（str 或 PathLike）。
# - 操作对象：文件系统中的父目录（要求 path 的父目录必须已经存在）。
# - 达到效果：在磁盘上新建这最后一级文件夹。
# - 返回值：None。
# - 常见报错：
#   * 如果该文件夹已经存在 -> 报错 FileExistsError；
#   * 如果父目录不存在（比如直接创建 "a/b"，但 "a" 还没建）-> 报错 FileNotFoundError。
#   示例：
#     os.mkdir(os.path.join(workdir, "empty_box"))  # 第一次成功
#     try:
#         os.mkdir(os.path.join(workdir, "empty_box"))
#     except FileExistsError:
#         print("目录已存在，被 os.mkdir 拦下")
#
# 2. os.makedirs(name, exist_ok=False)
# - 参数含义：
#   * name：可以包含多级不存在的目录路径，如 "a/b/c"；
#   * exist_ok：布尔值，默认 False。设为 True 时，“目录已存在”不会报错，而是安静跳过。
# - 操作对象：磁盘目录树。
# - 达到效果：递归补齐路径上缺失的所有中间文件夹（类似 mkdir -p）。
# - 返回值：None。
# - 注意：如果目标路径不为空串 ""（例如 os.path.dirname("notes.txt") 返回 ""），直接传 "" 给
#   os.makedirs("") 会报 FileNotFoundError，因此调用前通常要判断 parent_dir != ""。
#
# 3. os.listdir(path=".")
# - 参数含义：path 为目标目录路径，默认 "."（当前工作目录）。
# - 操作对象：单个目录下的“直接子项”（只看这一层，不会钻进子文件夹里）。
# - 达到效果：扫描该目录下所有的文件名和直接子目录名（不包含 "." 和 ".."）。
# - 返回值：list[str]，元素只是“名称字符串”（不含父路径），且顺序不固定，通常配合 sorted() 排序。
#   示例：sorted(os.listdir(workdir))  ->  ["archive", "docs", "empty_box", "src"]
#
# 4. os.rename(src, dst)
# - 参数含义：
#   * src：原文件（或原目录）的完整路径或相对路径；
#   * dst：目标新路径（改名 + 跨目录移动都可以用它一步完成）。
# - 操作对象：src 对应的文件/目录条目（要求 dst 所在的父目录必须先存在）。
# - 达到效果：把 src 重命名或移动到 dst。
# - 返回值：None。
# - 常见报错：
#   * src 不存在 -> 报错 FileNotFoundError；
#   * Windows 下如果 dst 已经存在 -> 报错 FileExistsError（注意：Linux 下会覆盖，Windows 下会报错！）；
#   * dst 的父目录还没创建 -> 报错 FileNotFoundError。
#
# 5. os.walk(top, topdown=True)
# - 参数含义：
#   * top：开始遍历的根目录路径；
#   * topdown：默认 True（从根目录由外向内逐层深入）。
# - 操作对象：整个目录树（包含所有子目录和孙目录）。
# - 达到效果：逐个目录生成三元组 (dirpath, dirnames, filenames)：
#   * dirpath (str)：当前正在访问的目录路径；
#   * dirnames (list[str])：当前目录下的直接子目录名列表；
#   * filenames (list[str])：当前目录下的直接文件名列表。
# - 返回值：一个生成器（generator），通常用 for dirpath, dirnames, filenames in os.walk(top): 来遍历。
#   注意：要得到每个文件的完整路径，必须写 os.path.join(dirpath, fname)，不能只拿 fname！
#
# 6. os.rmdir(path) 与 os.remove(path)
# - os.rmdir(path)：只能删除【空目录】。如果目录里哪怕只有一个文件或子目录，就会报 OSError
#   （具体在 Windows/Linux 上通常是 Directory not empty / 权限相关错误，OSError 可以稳妥接住）。
# - os.remove(path)：只能删除【单个文件】，传目录路径会报错。两者返回值均为 None。
#
# ==================== 二、os.path 模块：路径字符串处理与查询 ====================
#
# 1. os.path.join(path, *paths)
# - 参数含义：传入多段路径片段，如 os.path.join(workdir, "docs", "readme.txt")。
# - 达到效果：自动用当前系统的路径分隔符（Windows 是 "\"，Linux/macOS 是 "/"）拼起来，
#   再也不用自己手写 +"/"+ 导致跨平台出错。返回值：str。
#
# 2. os.path.dirname(p) 与 os.path.basename(p) / os.path.split(p)
# - 参数含义：p 是一个路径字符串。
# - os.path.split("archive/notes_bak.txt") -> 返回二元组 ("archive", "notes_bak.txt")
# - os.path.dirname("archive/notes_bak.txt") -> 返回父目录部分 "archive"（若传入 "a.txt" 则返回 ""）
# - os.path.basename("archive/notes_bak.txt") -> 返回最后的文件名 "notes_bak.txt"
#
# 3. os.path.splitext(p)
# - 参数含义：p 是文件名或完整路径（注意拼写是 splitext，不是 splittext！）。
# - 达到效果：从右往左按最后一个 "." 把主文件名和扩展名拆开。
# - 返回值：二元组 (root, ext)。
#   * os.path.splitext("docs/readme.txt") -> ("docs/readme", ".txt")  # 注意 ext 自带前导点 "."！
#   * os.path.splitext("Makefile")        -> ("Makefile", "")        # 没有扩展名时 ext 为 ""
# - 非常实用：按后缀过滤文件时，直接判断 os.path.splitext(fname)[1] == target_ext。
#
# 4. os.path.relpath(path, start=os.curdir)
# - 参数含义：path 是目标路径，start 是基准根目录。
# - 达到效果：计算 path 相对于 start 的“相对路径”。返回值：str。
# - 跨平台细节（重要！）：在 Windows 上 os.path.relpath 返回的分隔符是反斜杠 "\"，
#   例如 "docs\\readme.txt"。为了输出统一格式，通常会写 .replace("\\", "/") 统一转成正斜杠 "/"。
#
# 5. 状态检查与大小查询（全部接受路径 str，不修改磁盘）：
# - os.path.exists(p)：路径（文件或目录）是否存在 -> bool
# - os.path.isdir(p)：路径是否存在且是一个目录 -> bool
# - os.path.isfile(p)：路径是否存在且是一个普通文件 -> bool
# - os.path.getsize(p)：返回文件的字节大小（单位：字节）-> int（文件不存在会报 FileNotFoundError）
#
# ==================== 三、shutil 模块：删除非空目录 ====================
#
# 1. shutil.rmtree(path)
# - 参数含义：path 是要删除的目录路径。
# - 操作对象：整个目录树（包括里面所有的子文件夹和所有文件）。
# - 达到效果：不管里面有没有文件，递归删个精光（对应 os.rmdir 删不掉非空目录的痛点）。
# - 返回值：None。（注意：真删磁盘文件不可恢复，练手时一定要放在 tempfile.TemporaryDirectory() 里！）
#
# ==================== 四、pathlib.Path：现代面向对象路径 ====================
#
# 1. Path(p) 与 "/" 运算符
# - 参数含义：p 是基础路径（str 或 Path）。
# - 达到效果：把普通字符串包装成 Path 对象；用斜杠 "/" 就能直接把后面一段相对路径接上去：
#     file_p = Path(workdir) / "docs/readme.txt"
#   哪怕后半段写成 "docs/readme.txt"，Path 在 Windows 上也会自动正确解析子目录关系。
#
# 2. Path.parent / Path.mkdir(parents=False, exist_ok=False) / Path.write_text(...)
# - file_p.parent：属性（不是方法，不用加括号！），返回上一级目录对应的 Path 对象。
# - file_p.parent.mkdir(parents=True, exist_ok=True)：
#   * parents=True：自动补齐缺失的多级父目录（相当于 os.makedirs）；
#   * exist_ok=True：父目录已经存在时不报错。返回值：None。
# - file_p.write_text(data, encoding="utf-8")：
#   * 内部自动以 "w" 模式打开文件 -> 写入字符串 data -> 自动关闭文件，省去写 with open(...) 的样板代码。
#   * 返回值：写入的字符数 int。
# - 另外：Path 对象还常用 .exists()、.is_dir()、.name、.suffix（如 ".txt"）等属性和方法。
#
# ==================== 五、Windows 路径转义小贴士 ====================
# 以后你在自己电脑上写固定路径（如 C:\new\test.txt）时，"\n" 和 "\t" 会被当成换行和制表符。
# 最安全的做法是加原始字符串前缀 r"C:\new\test.txt"，或者统一用正斜杠 "C:/new/test.txt"。
# 本题为了让你安全练习“删目录、建目录、重命名”，主程序依然在 tempfile.TemporaryDirectory() 里做隔离沙盒！


# ------------------------------------------
# 题目：实现 3 个目录与路径管理函数 + 主程序流水线
# ------------------------------------------
# 下面你需要完成：
#   1) init_workspace(workdir, file_specs)
#   2) organize_and_scan(workdir, rename_src, rename_dst, target_ext)
#   3) safe_remove_dir(workdir, target_dir)
#   4) main()
#
# 【输入格式】
# 共 3 行标准输入（使用 input().strip() 读取）：
# - 第 1 行：若干个空格分隔的文件描述项，每项格式为 "相对路径:文本内容"（路径与内容均不含空格与冒号）；
#   例如："docs/readme.txt:hi src/app.py:code docs/notes.log:log1 notes.txt:abc"
#   （若第 1 行为空串，表示初始不创建任何普通文件，只创建 empty_box 目录）
# - 第 2 行：三个空格分隔的字符串 rename_src rename_dst target_ext；
#   例如："notes.txt archive/notes_bak.txt .txt"
# - 第 3 行：一个字符串 target_dir（相对 workdir 的目录名）；
#   例如："docs"


# ------------------------------------------
# 输出与约束
# ------------------------------------------
# 【A. 指定函数契约（评测脚本会单独导入并测试这 3 个函数）】
# 1. init_workspace(workdir: str, file_specs: list[str]) -> tuple[bool, int]
#    - 在 workdir 下新建名为 "empty_box" 的空目录；接着故意再以同样的方式尝试创建一次 "empty_box"，
#      捕获目录已存在的异常，将 mkdir_blocked 记为 True（若未触发异常则为 False）。
#    - 遍历 file_specs 中的每一项 "rel_path:content"（可用 spec.split(":", 1) 拆成相对路径与内容）：
#      使用路径对象拼接到 workdir 下，确保其多级父目录均已存在（不存在则自动创建），再以 UTF-8 编码写入 content。
#    - 返回二元组 (mkdir_blocked, created_count)，其中 created_count 为成功创建的文件个数（即 len(file_specs)）。
#
# 2. organize_and_scan(workdir: str, rename_src: str, rename_dst: str, target_ext: str) -> dict
#    - 计算 rename_src 和 rename_dst 位于 workdir 下的对应路径；若 rename_dst 的父目录还不存在，先确保父目录创建完毕。
#    - 尝试把源文件重命名/移动到目标路径：
#      * 若成功，renamed 为 True；
#      * 若源文件不存在或目标文件已存在而触发异常，捕获异常并将 renamed 设为 False（不让程序崩溃）。
#    - 完整遍历整个 workdir 目录树下的所有文件：
#      * 统计总文件个数 file_cnt；
#      * 累加所有文件的字节大小得到 total_bytes；
#      * 找出扩展名恰好等于 target_ext 的所有文件，计算它们相对于 workdir 的相对路径，
#        将路径分隔符统一规范为 "/"，收集后按字典序升序排列得到 matched 列表。
#    - 读取 workdir 第一层的直接子项名称，按字典序升序排列得到 root_entries 列表。
#    - 返回字典：
#      {"renamed": renamed, "matched": matched, "file_cnt": file_cnt,
#       "total_bytes": total_bytes, "root_entries": root_entries}
#
# 3. safe_remove_dir(workdir: str, target_dir: str) -> tuple[bool, bool]
#    - 定位 workdir 下的 target_dir 路径：
#      * 若它不是一个已存在的目录（例如不存在或是普通文件），直接返回 (False, 该路径是否存在)。
#      * 先尝试用“仅删除空目录”的方式删除该目录：
#        - 若直接删除成功，rmdir_ok 为 True；
#        - 若因目录非空而触发异常，捕获该异常，将 rmdir_ok 设为 False，并改用递归删除方式清理整个目录树。
#    - 返回二元组 (rmdir_ok, 删除操作后该路径是否仍然存在)。
#
# 【B. 主程序调用与 4 行输出顺序】
# 1. 从标准输入读取第 1~3 行参数：
#    * line1 = input().strip(); file_specs = line1.split() if line1 else []
#    * rename_src, rename_dst, target_ext = input().strip().split()
#    * target_dir = input().strip()
# 2. 使用临时目录上下文创建隔离的沙盒工作目录 workdir：
#    1) 调用 init_workspace(workdir, file_specs) 得到 (mkdir_blocked, created_cnt)；
#    2) 调用 organize_and_scan(workdir, rename_src, rename_dst, target_ext) 得到 scan；
#    3) 调用 safe_remove_dir(workdir, target_dir) 得到 (rmdir_ok, exists_after)。
# 3. 严格按以下 4 行格式打印结果（注意空格、等号与逗号分隔，列表为空时 items 打印 NONE）：
#    INIT mkdir_blocked=<bool> created=<int> root=<用逗号拼接的 root_entries，若空则为 NONE>
#    SCAN renamed=<bool> files=<int> bytes=<int>
#    MATCHED ext=<target_ext> items=<用逗号拼接的 matched，若空则为 NONE>
#    CLEAN dir=<target_dir> rmdir_empty_ok=<bool> exists_after=<bool>
#
# 【样例（Case 01）】
# 输入：
# docs/readme.txt:hi src/app.py:code docs/notes.log:log1 notes.txt:abc
# notes.txt archive/notes_bak.txt .txt
# docs
#
# 输出：
# INIT mkdir_blocked=True created=4 root=archive,docs,empty_box,src
# SCAN renamed=True files=4 bytes=13
# MATCHED ext=.txt items=archive/notes_bak.txt,docs/readme.txt
# CLEAN dir=docs rmdir_empty_ok=False exists_after=False


# ------------------------------------------
# 末尾思考（做完后再想一想）
# ------------------------------------------
# 1. 为什么先学部分提醒“调用 os.makedirs(parent) 之前要检查 parent != "" ”？
#    当 rename_dst 是直接放在根目录下的 "new_name.txt" 时，os.path.dirname("new_name.txt")
#    会返回什么？如果不判空直接传给 os.makedirs，会发生什么异常？
# 2. 在 Windows 下跑本地文件时，如果已经把 notes.txt 改名为 archive/notes_bak.txt，
#    若 archive/notes_bak.txt 事先已经存在，os.rename 会发生什么？如果希望“存在就覆盖”，
#    你知道 os.replace(src, dst) 和 os.rename(src, dst) 的区别吗？


# 请在下面写你的代码：
import os
from pathlib import Path
import shutil
import tempfile


def init_workspace(workdir: str, file_specs: list[str]) -> tuple[bool, int]:
    pass


def organize_and_scan(
    workdir: str, rename_src: str, rename_dst: str, target_ext: str
) -> dict:
    pass


def safe_remove_dir(workdir: str, target_dir: str) -> tuple[bool, bool]:
    pass


def main():
    pass


if __name__ == "__main__":
    main()
