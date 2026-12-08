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
# 下面对每个用到的模块和函数，都按“模块关系 -> 参数含义 -> 操作对象 -> 效果与返回值 -> 例子”讲清楚：
#
# ==================== 一、os 与 os.path 是什么关系？ ====================
# - os 是 Python 标准库里的一个【核心模块】，专门负责和操作系统打交道（建目录、改名、删目录、遍历等）。
# - os.path 是【os 模块内部自带的一个子模块】（专门装“路径字符串工具”：拼路径、拆后缀、查存在、查字节数）。
# - 用法：只要写了一句 import os，os.path 就已经自动可用了，直接写 os.path.join(...) 即可，无需另外 import os.path。
#
# ==================== 二、os 模块：目录与系统操作 ====================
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
# - 注意：如果目标路径为空串 ""（例如 os.path.dirname("notes.txt") 返回 ""），直接传 "" 给
#   os.makedirs("") 会报 FileNotFoundError，因此调用前通常要判断 parent_dir != ""。
#   示例：
#     target = os.path.join(workdir, "archive", "2026", "notes.txt")
#     parent_dir = os.path.dirname(target)        # 取出父目录 ".../archive/2026"
#     if parent_dir:
#         os.makedirs(parent_dir, exist_ok=True)  # 一口气把 archive 和 2026 两级都建出来
#
# 3. os.listdir(path=".")
# - 参数含义：path 为目标目录路径，默认 "."（当前工作目录）。
# - 操作对象：单个目录下的“直接子项”（只看这一层，不会钻进子文件夹里）。
# - 达到效果：扫描该目录下所有的文件名和直接子目录名（不包含 "." 和 ".."）。
# - 返回值：list[str]，元素只是“名称字符串”（不含父路径），且顺序不固定，通常配合 sorted() 排序。
#   示例：
#     names = sorted(os.listdir(workdir))  # -> ["archive", "docs", "empty_box", "src"]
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
#   示例：
#     try:
#         os.rename(src_path, dst_path)  # 把 src_path 改名/移动到 dst_path
#     except (FileNotFoundError, FileExistsError):
#         print("源文件不存在，或目标文件已存在")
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
#   注意：filenames 里只有纯文件名，要得到完整路径必须写 os.path.join(dirpath, fname)！
#   示例：
#     for dirpath, dirnames, filenames in os.walk(workdir):
#         for fname in filenames:
#             full_path = os.path.join(dirpath, fname)
#             print(full_path, os.path.getsize(full_path))
#
# 6. os.rmdir(path) 与 os.remove(path)
# - os.rmdir(path)：只能删除【空目录】。如果目录里哪怕只有一个文件或子目录，就会报 OSError
#   （具体在 Windows/Linux 上通常是 Directory not empty / 权限相关错误，OSError 可以稳妥接住）。
# - os.remove(path)：只能删除【单个文件】，传目录路径会报 PermissionError / IsADirectoryError。两者返回值均为 None。
#   示例：
#     os.remove(os.path.join(workdir, "old.txt"))  # 删除单个文件
#     try:
#         os.rmdir(target_path)                    # 尝试删空目录
#     except OSError:
#         shutil.rmtree(target_path)               # 非空时改用递归删除
#
# ==================== 三、os.path 模块：路径字符串处理与查询 ====================
#
# 1. os.path.join(path, *paths)
# - 参数含义：传入 1 个或多个路径片段字符串（从左到右按从外层目录到内层文件名的顺序排）。
# - 具体怎么拼：
#   * 正常情况：按从左到右的顺序，在每两段之间自动填上当前系统的分隔符（Windows 是 "\"，Linux/macOS 是 "/"）；
#     如果前一段末尾已经带了分隔符，不会重复多添。返回值：str。
#   * 特殊情况 1（极其重要）：如果中间某个片段是“绝对路径”（比如以 "/" 或 "C:\" 开头），前面所有片段都会被直接丢弃，
#     从那个绝对路径重新开始拼！所以除了第 1 个根目录片段外，后面传进来的片段不要带开头的 "/"。
#   * 特殊情况 2：最后一段传空串 "" 会在末尾补一个分隔符（如 os.path.join("docs", "") -> "docs\\"）。
#   示例：
#     os.path.join("C:\\work", "docs", "readme.txt")  # -> "C:\\work\\docs\\readme.txt"
#     os.path.join("C:\\work", "/docs", "a.txt")      # -> 前面的 "C:\\work" 被丢弃！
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
# ==================== 四、shutil 模块：批量文件与目录操作 ====================
# shutil（shell utilities）不止一个函数，它专门负责 os 没做完的高层批量操作：
# - shutil.copy(src, dst) / shutil.copy2(src, dst)：复制单个文件（copy2 顺带保留修改时间等元数据）
# - shutil.copytree(src_dir, dst_dir)：把整个文件夹树完整复制到新位置
# - shutil.move(src, dst)：移动文件或目录（支持跨磁盘分区移动）
# - shutil.rmtree(path)：递归删除【非空】目录树（本题核心使用它）
#
# 重点看 shutil.rmtree(path)：
# - 参数含义：path 是要删除的目录路径。
# - 操作对象：整个目录树（包括里面所有的子文件夹和所有文件）。
# - 达到效果：不管里面有没有文件，递归删个精光（对应 os.rmdir 删不掉非空目录的痛点）。
# - 返回值：None。（注意：真删磁盘文件不可恢复，练手时一定要放在 tempfile.TemporaryDirectory() 里！）
#   示例：
#     shutil.rmtree(os.path.join(workdir, "docs"))  # 把 docs 以及它里面所有文件一并删除
#
# ==================== 五、pathlib.Path：现代面向对象路径 ====================
# 先分清库名、类名和变量名：
# - 库名是 pathlib（Python 标准库）；Path 是 pathlib 库里面定义的一个【类】。
# - 如果写 import pathlib，就要写 pathlib.Path(...)；
#   如果像本题下方模板写了 from pathlib import Path，代码里直接写 Path(...) 就行。
# - 下面例子里的 file_p 只是我自己起的普通【变量名】（file_path 的简写），不是关键字也不是固定函数名！
#   你完全可以改成 fp、p 或 target_file。
#
# 1. Path(p) 与 "/" 运算符
# - 参数含义：p 是基础路径（str 或 Path）。
# - 达到效果：把普通字符串包装成 Path 路径对象；用 "/" 就能按从外到内顺序把后面的路径片段接上去：
#     file_p = Path(workdir) / "docs/readme.txt"
#   哪怕后半段写成 "docs/readme.txt"，Path 在 Windows 上也会自动正确解析目录层级。
#
# 2. Path 对象的“属性”（不加括号）与“方法”（必须加括号）：
# 假设此时 file_p = Path("C:/tmp/docs/readme.txt")：
# - 常用属性（直接读取信息，后面不能加 ()）：
#   * file_p.parent -> 上一级目录对应的 Path 对象：Path("C:/tmp/docs")
#   * file_p.name   -> 最后的文件名 str："readme.txt"
#   * file_p.stem   -> 不带扩展名的主文件名 str："readme"
#   * file_p.suffix -> 扩展名 str（自带前导点）：".txt"
# - 常用方法（执行操作或查询，必须加 ()）：
#   * file_p.parent.mkdir(parents=True, exist_ok=True)
#     先把父目录建出来（parents=True 允许一次建多级，exist_ok=True 已存在时不报错），返回 None。
#   * file_p.write_text("hi", encoding="utf-8")
#     内部自动以 "w" 模式打开文件 -> 写入字符串 "hi" -> 自动关闭，返回写入字符数 2（省掉 with open）。
#   * file_p.read_text(encoding="utf-8")
#     内部自动打开文件 -> 读出全部文本并关闭，返回 str。
#   * file_p.exists() / file_p.is_file() / file_p.is_dir()
#     查询该路径是否存在 / 是不是文件 / 是不是目录，返回 bool。
#
# ==================== 六、终极防混总表：“纯字符串 str 派” vs “Path 对象派”（最重要！） ====================
# 写路径代码之所以总报错，90% 是因为把下面两条路线的函数混着用了：
# - 路线 A（os / os.path）：所有路径都是普通字符串 str，全部是【函数(字符串)】的写法；
# - 路线 B（pathlib.Path）：所有路径都是 Path 对象，全部是【路径对象.方法()】或【.属性】的写法。
#
#   操作目的       | 路线 A：os / os.path（返回/接收 str）      | 路线 B：pathlib.Path（返回/接收 Path 对象）
#   ---------------|--------------------------------------------|--------------------------------------------
#   拼接路径       | p = os.path.join(workdir, "docs/a.txt")    | p = Path(workdir) / "docs/a.txt"
#   获取上一级目录 | parent = os.path.dirname(p)                | parent = p.parent        （注：不加括号）
#   创建多级父目录 | if parent: os.makedirs(parent,exist_ok=True)| p.parent.mkdir(parents=True, exist_ok=True)
#   检查是否存在   | os.path.exists(p)                          | p.exists()
#   检查是否目录   | os.path.isdir(p)                           | p.is_dir()
#   检查是否文件   | os.path.isfile(p)                          | p.is_file()
#   获取扩展名     | os.path.splitext(p)[1]                     | p.suffix                 （注：不加括号）
#
# 一句话防错铁律：
# 1) os.path.join(...) 产出的 p 是“裸字符串 str”，它身上绝没有 .parent / .is_dir() / .exists()！
# 2) Path(...) / "..." 产出的 p 是“Path 对象”，不要忘记先拼上后半段（如 / "docs/a.txt"），
#    然后它的 .parent 才是剥掉最后一段（a.txt）后的上级目录（docs），不会跑到 workdir 外面去！
# 3) open(p)、os.rename(src, dst)、os.rmdir(p)、shutil.rmtree(p) 是“通用接口”，str 和 Path 对象都能吃。
#
# ==================== 七、Windows 路径转义小贴士 ====================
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
#    答：os.path.dirname("new_name.txt") 会返回空字符串 ""（因为文件名里不含任何目录斜杠）。
#        如果直接传给 os.makedirs("")，系统找不到空路径，会直接抛出 FileNotFoundError。
#        （注意：如果先拼了 workdir，例如 os.path.dirname(os.path.join(workdir, "new_name.txt"))，
#        得到的是 workdir 本身，虽然非空，但养成 if parent: 的习惯能避免传入纯相对文件名时崩溃。）
# 2. 在 Windows 下跑本地文件时，如果已经把 notes.txt 改名为 archive/notes_bak.txt，
#    若 archive/notes_bak.txt 事先已经存在，os.rename 会发生什么？如果希望“存在就覆盖”，
#    你知道 os.replace(src, dst) 和 os.rename(src, dst) 的区别吗？
#    答：在 Windows 下如果目标文件已存在，os.rename(src, dst) 会抛出 FileExistsError 并拒绝覆盖；
#        而 os.replace(src, dst) 无论是 Windows 还是 Linux，只要目标文件已存在就会直接覆盖替换（同磁盘下是原子替换）。


# 请在下面写你的代码：
import os
from pathlib import Path
import shutil
import tempfile


def init_workspace(workdir: str, file_specs: list[str]) -> tuple[bool, int]:
    mkdir_blocked = False
    file_created = 0
    os.mkdir(os.path.join(workdir, "empty_box")) # 所以是说mkdir函数传入的path有什么要求？要从哪一级开始写到最深的一级？是从已有的目录中写入的那一个开始？请你说清楚
    try :
        os.mkdir(os.path.join(workdir, "empty_box"))
    except FileExistsError :
        mkdir_blocked = True
    for item in file_specs :
        # [原错写] rel_path, content = item.split(':')
        # [原错写] work_path = os.path.join(workdir, rel_path)
        # [原错写] try :
        # [原错写]     # os.makedirs(work_path, exist_ok = False)
        # [原错写]     work_path.parent.mkdir(parents = True, exist_ok = True)
        # [原错写]     with open(work_path, "w", encoding = "utf-8") as f :
        # [原错写]         f.write(content)
        # [原错写]     file_created += 1
        # [原错写] except FileNotFoundError :
        # [原错写]     continue
        #
        # 【错因详解】
        # 1) os.path.join(...) 返回的是普通字符串 str，不是 pathlib.Path 对象！
        #    字符串没有 .parent 属性，因此 work_path.parent 会直接报 AttributeError。
        # 2) 之前注释里的 os.makedirs(work_path, exist_ok=False) 也有两处错：
        #    a) work_path 是“文件路径”（如 .../docs/readme.txt），对它调用 os.makedirs 会建出一个
        #       名叫 readme.txt 的【空文件夹】，导致后面的 open(..., "w") 把文件夹当文件打开而报错；
        #    b) exist_ok=False 在同目录建第 2 个文件（如 docs/notes.log）时会因为 docs 已存在而报 FileExistsError。
        # 3) item.split(":") 万一内容里出现冒号会多劈，写成 split(":", 1) 只按第 1 个冒号拆更稳。
        #
        # 【正确写法与原理】
        # 改用 Path(workdir) / rel_path 直接构造出 Path 路径对象：
        # 1) .parent 只提取上一级父目录（如 .../docs），绝不会错把文件名当文件夹建；
        # 2) .mkdir(parents=True, exist_ok=True) 自动递归补齐多级父目录，且目录已存在时不报错；
        # 3) Path 对象可以直接交给 open(...)，然后写入 UTF-8 文本即可。
        rel_path, content = item.split(":", 1)
        work_path = Path(workdir) / rel_path
        work_path.parent.mkdir(parents=True, exist_ok=True)
        with open(work_path, "w", encoding="utf-8") as f:
            f.write(content)
        file_created += 1
    return mkdir_blocked, file_created


def organize_and_scan(
    workdir: str, rename_src: str, rename_dst: str, target_ext: str
) -> dict:
    file_cnt = 0
    total_bytes = 0
    matched = []
    src_p = os.path.join(workdir, rename_src)
    # [原错写] dst_p = os.path.join(workdir, rename_dst)
    # [原错写] dst_p.parent.mkdir(parents=True, exist_ok=True)
    #
    # 【错因详解】
    # 与上面一样，os.path.join 返回的是字符串 str，不是 Path 对象，调用 .parent 会报 AttributeError。
    #
    # 【正确写法与原理】
    # 本函数统一采用 os / os.path 纯字符串风格：
    # 用 os.path.dirname(dst_p) 取出目标文件的父目录字符串，再判空（防止纯文件名得到 "" 报错）后
    # 调用 os.makedirs(dst_parent, exist_ok=True) 确保目标父目录提前建好，再执行 os.rename。
    dst_p = os.path.join(workdir, rename_dst)
    dst_parent = os.path.dirname(dst_p)
    if dst_parent:
        os.makedirs(dst_parent, exist_ok=True)
    try:
        os.rename(src_p, dst_p)
        renamed = True
    except (FileNotFoundError, FileExistsError):
        renamed = False
    # [原错写] for dirpath, dirnames, filenames in os.walk(workdir):
    # [原错写]     file_cnt += 1
    # [原错写]     total_bytes += os.path.getsize(os.path.join(workdir, dirpath, filenames))
    # [原错写]     if filenames == target_ext :
    # [原错写]         matched.append(os.path.relpath(os.path.join(workdir, dirpath, filenames), start = workdir).replace('\\', '/')) # 记得等会sort一下
    #
    # 【错因详解（5 处误区）】
    # 1) 少了一层循环：os.walk 每轮返回的是一个文件夹的信息，filenames 是“文件名列表（list[str]）”，
    #    不是单个文件。在外层写 file_cnt += 1 统计的是“文件夹个数”，不是“文件总数”。
    # 2) 路径拼接错：dirpath 本身就已经包含 workdir 前缀，前面不要再重复拼 workdir；
    #    而且列表 filenames 不能直接传给 os.path.join，必须用内层循环拿到的单个文件名 fname。
    # 3) 后缀比较错：filenames == target_ext 是拿整个列表去和 ".txt" 比较，结果永远是 False。
    #    正确做法是用 os.path.splitext(fname)[1] 提取扩展名（自带前导点 "."）再比较。
    # 4) 缺少排序：题目要求 matched 按字典序升序排列，收集完后需要调 matched.sort()。
    #
    # 【正确写法与原理】
    # 外层遍历每个目录，内层遍历该目录里的每一个文件名 fname，拼出唯一完整路径 full_p，
    # 分别统计文件数、累加 os.path.getsize(full_p)、筛选后缀并用 os.path.relpath 算出相对路径后排序。
    for dirpath, _dirnames, filenames in os.walk(workdir):
        for fname in filenames:
            full_p = os.path.join(dirpath, fname)
            file_cnt += 1
            total_bytes += os.path.getsize(full_p)
            if os.path.splitext(fname)[1] == target_ext:
                rel_p = os.path.relpath(full_p, start=workdir).replace("\\", "/")
                matched.append(rel_p)
    matched.sort()
    root_entries = sorted(os.listdir(workdir))
    return {
        "renamed": renamed, 
        "matched": matched, 
        "file_cnt": file_cnt, 
        "total_bytes": total_bytes, 
        "root_entries": root_entries
    }


def safe_remove_dir(workdir: str, target_dir: str) -> tuple[bool, bool]:
    # [原错写] work_path = os.path.join(workdir, target_dir)
    # [原错写] rmdir_ok = False
    # [原错写] if not work_path.is_dir() :
    # [原错写]     return rmdir_ok, work_path.exists()
    # [原错写] try :
    # [原错写]     os.rmdir(work_path)
    # [原错写]     rmdir_ok = True
    # [原错写] except OSError :
    # [原错写]     shutil.rmtree(os.path.join(workdir, work_path))
    # [原错写] return rmdir_ok, work_path.exists()
    #
    # 【错因详解】
    # 1) os.path.join 返回的是字符串 str，不能调用 Path 对象的方法 .is_dir() 和 .exists()，
    #    否则直接报 AttributeError。os.path 对应的函数写法是 os.path.isdir(...) 与 os.path.exists(...)。
    # 2) shutil.rmtree(os.path.join(workdir, work_path)) 重复拼接了 workdir，因为 work_path 本身就是完整路径。
    #
    # 【正确写法与原理】
    # 全程保持 os / os.path 字符串风格一致：
    # 先用 os.path.isdir(work_path) 检查目标是不是已存在目录；再尝试用 os.rmdir 删空目录；
    # 若因目录非空触发 OSError，再用 shutil.rmtree(work_path) 递归清空整个目录树；
    # 最后返回 (rmdir_ok, os.path.exists(work_path)) 确认清理结果。
    work_path = os.path.join(workdir, target_dir)
    rmdir_ok = False
    if not os.path.isdir(work_path):
        return rmdir_ok, os.path.exists(work_path)
    try:
        os.rmdir(work_path)
        rmdir_ok = True
    except OSError:
        shutil.rmtree(work_path)
    return rmdir_ok, os.path.exists(work_path)


def main():
    # 读取输入信息
    file_specs = [x for x in input().split()]
    rename_src, rename_dst, target_ext = input().strip().split()
    target_dir = input().strip()

    # 调用函数进行操作
    with tempfile.TemporaryDirectory() as workdir :
        mkdir_blocked, created_count = init_workspace(workdir, file_specs)
        scan = organize_and_scan(workdir, rename_src, rename_dst, target_ext)
        rmdir_ok, after_exist = safe_remove_dir(workdir, target_dir)

    # 4 行固定格式输出
    root_str = ",".join(scan["root_entries"]) if scan["root_entries"] else "NONE"
    matched_str = ",".join(scan["matched"]) if scan["matched"] else "NONE"
    print(f"INIT mkdir_blocked={mkdir_blocked} created={created_count} root={root_str}")
    print(f"SCAN renamed={scan['renamed']} files={scan['file_cnt']} bytes={scan['total_bytes']}")
    print(f"MATCHED ext={target_ext} items={matched_str}")
    print(f"CLEAN dir={target_dir} rmdir_empty_ok={rmdir_ok} exists_after={after_exist}")


if __name__ == "__main__":
    main()
