# 参考示范：使用 `tempfile` 创建、写入、修改并回读 CSV 与 JSON 文件

> **关联文件**：[第51题：一二维结构化数据、CSV 与 JSON 格式化流水线](51_综合_csv与json格式化流水线.py) ｜ [教学路线图](../../教学路线图.md) ｜ [当前进度](../../当前进度.md)
> **阅读目标**：通过一个完整的“图书调价示范程序”，看清 Python 中**如何凭空创建文件、如何“编辑修改”已有文件、以及 `csv` / `json` / `tempfile` 如何配合使用**。

---

## 一、完整可运行示范代码（带详细注释）

```python
import csv
import json
import tempfile


def main():
    # 1. 创建临时沙箱工作目录（离开这个 with 缩进块后，临时文件夹与内部文件会自动删除）
    #    注：平时自己写程序若想把文件留在当前文件夹，只需把路径直接写成 "books.csv"
    with tempfile.TemporaryDirectory() as workdir:
        csv_path = f"{workdir}/books.csv"
        json_path = f"{workdir}/meta.json"

        # 2. 【凭空创建并写入新 CSV 文件】
        #    没有专门的“新建文件函数”，用 "w" 打开不存在的路径就会自动建出 books.csv
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)                   # 包装出 CSV 写入器对象
            writer.writerow(["title", "price"])      # 写表头（一维列表 = 表格 1 行）
            writer.writerows([                       # 批量写多行（二维列表 = 多行数据）
                ["Python入门", 50],
                ["算法,图解", 60],                   # 含逗号时，writer 会自动包上双引号
            ])

        # 3. 【“编辑/修改”已有 CSV 文件（标准两步套路：先读入改内存，再整份覆盖写回）】
        # 3a) 先用 "r" 模式把旧文件内容读入内存列表并完成涨价计算
        updated_rows = []
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)                   # 创建行迭代器
            header = next(reader, None)              # 取出第 1 行表头列表 ['title', 'price']
            if header is not None:
                for title, price_s in reader:        # 自动从第 2 行真实数据开始迭代
                    updated_rows.append([title, int(price_s) + 5])

        # 3b) 再用 "w" 模式清空重写回原路径，完成文件修改
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(updated_rows)

        # 4. 【创建并写入新 JSON 文件】
        #    用普通 Python 字典组织结果（注意：里面必须用 list，不能直接塞 set）
        meta = {
            "count": len(updated_rows),
            "titles": [r[0] for r in updated_rows],
        }
        with open(json_path, "w", encoding="utf-8") as f:
            # ensure_ascii=False 保留中文不转义为 \uXXXX；indent=2 缩进排版方便阅读
            json.dump(meta, f, ensure_ascii=False, indent=2)

        # 5. 【回读硬盘上两个文件的真实文本内容，验证写入效果】
        with open(csv_path, "r", encoding="utf-8") as f:
            print("=== books.csv 内容 ===")
            print(f.read(), end="")

        with open(json_path, "r", encoding="utf-8") as f:
            print("=== meta.json 内容 ===")
            print(f.read())

        # 顺便演示从 JSON 文件反序列化读回成 Python 字典
        with open(json_path, "r", encoding="utf-8") as f:
            reloaded = json.load(f)
            print("回读后的 Python 字典类型与内容：", type(reloaded).__name__, reloaded)


if __name__ == "__main__":
    main()
```

### 实际运行输出结果

```text
=== books.csv 内容 ===
title,price
Python入门,55
"算法,图解",65
=== meta.json 内容 ===
{
  "count": 2,
  "titles": [
    "Python入门",
    "算法,图解"
  ]
}
回读后的 Python 字典类型与内容： dict {'count': 2, 'titles': ['Python入门', '算法,图解']}
```

---

## 二、逐段详解（怎么建、怎么改、怎么写）

### 第 1 段：工作目录与文件路径拼接

```python
with tempfile.TemporaryDirectory() as workdir:
    csv_path = f"{workdir}/books.csv"
    json_path = f"{workdir}/meta.json"
```

- **做了什么**：向操作系统申请一个全新且唯一的临时空文件夹，并把文件夹路径字符串赋给 `workdir`；接着用 f-string 拼出即将操作的两个文件路径字符串。
- **核心注意**：
  1. 这两行此时**还没有**在硬盘上生成 `books.csv` 和 `meta.json`，只是提前准备好了路径字符串；
  2. 所有对该目录内文件的读写代码都**必须写在 `with tempfile.TemporaryDirectory()` 的缩进内部**，一旦退出缩进块，临时文件夹和里面的所有文件会自动清理删除；
  3. **日常对比**：如果你在写自己的实用脚本希望保留文件，去掉 `tempfile` 外壳，直接写 `csv_path = "books.csv"` 即可，文件会直接保存在当前代码目录下。

---

### 第 2 段：如何凭空创建并写入新的 CSV 文件

```python
with open(csv_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["title", "price"])
    writer.writerows([
        ["Python入门", 50],
        ["算法,图解", 60],
    ])
```

- **文件是怎么凭空建出来的？**：Python **没有**单独的 `create_file()` 函数。只要对还不存在的路径执行 `open(..., "w", ...)`（或 `"a"`、`"x"`、`"w+"`），操作系统就会自动在硬盘上新建该文件。
- **`newline=""` 干什么用？**：关闭 `open()` 自带的换行符自动替换，防止 Windows 下 `csv.writer` 自带的 `\r\n` 被二次转成 `\r\r\n` 而出现每两行之间夹空行的问题。
- **`writer` 是什么？**：无需引入什么 `writer` 库，`import csv` 后调用 `csv.writer(f)` 会返回一个“CSV 写入器对象”，`writer` 只是接收它的变量名。
- **`writerow` vs `writerows`**：
  - `writer.writerow(["title", "price"])`：传入**一维列表**（表格的 1 行），写完自动换行；
  - `writer.writerows([...])`：传入**二维列表**（多行表格），自动循环写入全部行；
  - 遇到元素 `"算法,图解"` 自带逗号时，`csv.writer` 会自动在硬盘中写成 `"算法,图解",60`（用双引号把这一列包住）。

---

### 第 3 段：如何“修改 / 编辑”磁盘上已经存在的 CSV 文件

```python
updated_rows = []
with open(csv_path, "r", encoding="utf-8", newline="") as f:
    reader = csv.reader(f)
    header = next(reader, None)
    if header is not None:
        for title, price_s in reader:
            updated_rows.append([title, int(price_s) + 5])

with open(csv_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(updated_rows)
```

- **为什么不能直接改文件中的某个数字？**：磁盘文件是连续字节流，把 `"50"` 改成 `"55"` 或把 `"9"` 改成 `"100"` 会改变字节长度，直接覆盖会挤坏后面的内容。因此工程上的标准“修改文件”永远分成两步：
  1. **用 `"r"` 读进内存并加工**：
     - `reader = csv.reader(f)` 返回行迭代器；
     - `header = next(reader, None)` 从迭代器里取走第 1 行表头成为普通列表 `['title', 'price']`（空文件则返回 `None`），同时使 `reader` 前进一步跳过表头；
     - 后面的 `for title, price_s in reader:` 直接从第 2 行真实数据开始读取，注意读出来的每个单元格都是 **`str`**，参与数值运算前必须 `int(price_s)`，改完暂存在内存列表 `updated_rows` 中。
  2. **用 `"w"` 清空整份写回**：把 `header` 和改好的 `updated_rows` 重新写入原文件（或写入一个新文件名如 `clean.csv`），退出 `with` 块即落盘保存。

---

### 第 4 段：如何创建并写入新的 JSON 文件

```python
meta = {
    "count": len(updated_rows),
    "titles": [r[0] for r in updated_rows],
}
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
```

- **准备数据**：JSON 文本支持字典、`list`、`str`、`int`/`float`、`bool`、`None`，**不支持 `set`（集合）**！如果有去重集合，必须先用 `sorted(s)` 转成 `list` 再放进字典。
- **`json.dump(obj, fp, ...)` 参数与返回值**：
  - 第 1 参 `meta` 是要保存的 Python 字典/列表；
  - 第 2 参 `f` 是用 `"w"` 打开的**文件句柄**（写 JSON 文件不需要加 `newline=""`）；
  - `ensure_ascii=False` 保证 `"Python入门"` 和 `"算法,图解"` 直接以清晰中文保存，而不是变成 `"\u7b97\u6cd5..."`；
  - `indent=2` 让输出按 2 空格缩进换行，便于人眼阅读；
  - 该函数**返回 `None`**，执行完即已将全部文本写入文件对象 `f`。

---

### 第 5 段：回读验证与 JSON 反序列化

```python
with open(json_path, "r", encoding="utf-8") as f:
    reloaded = json.load(f)
```

- `json.load(f)` 直接从打开的文件句柄 `f` 读取全文并还原成 Python 原生字典 `dict`（读出后直接按普通字典用 `reloaded["titles"]` 访问，不用自己做 `split`）。
- 若担心读到的文件可能残缺或格式非法，用 `try / except json.JSONDecodeError:` 捕获即可。

---

## 三、如何把本示范对应到第 51 题？

对照 [第51题](51_综合_csv与json格式化流水线.py) 的 4 个函数，每一块都能直接一一映射：

| 第 51 题模块 | 在上面示范程序里的对应环节 |
| :--- | :--- |
| `main()` 前半段造测试文件 | 用 `with tempfile.TemporaryDirectory() as workdir:` 和 `"w"` 把输入的配置行、表格行分别写进 `cfg.json` 与 `raw.csv` |
| `load_filter_cfg(json_path)` | 用 `"r"` + `json.load(f)` 读取 `cfg.json`（套 `try / except (json.JSONDecodeError, ValueError, TypeError)` 兜底默认值） |
| `process_csv(raw_csv_path, clean_csv_path, ...)` | 对照第 3 段：用 `csv.reader` + `next(reader, None)` 读 `raw.csv` 清洗过滤排序，再用 `"w"` + `newline=""` + `csv.writer` 写出 `clean.csv` 并检查物理行数 |
| `export_json_summary(out_json_path, ...)` | 对照第 4～5 段：用 `json.dump(..., ensure_ascii=False, indent=2)` 写入 `summary.json`（部门已转 `list`），再回读原文检查 `"\\u"` 并用 `json.loads` 还原 |
