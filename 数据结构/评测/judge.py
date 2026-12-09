"""标准库实现的 C/C++ 数据结构本地评测器。

支持两种模式：
1. stdio：编译学生完整源程序，按 stdin/stdout 评测（对应 30% 线上编程题）。
2. harness：将学生实现的 ADT 核心函数文件与外部驱动联合编译，
   由外部黑盒驱动检验结构不变量与指针安全性（防剧透，对应 70% 纸面填空边界）。
"""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BASE_DIR = Path(__file__).resolve().parent
PROBLEMS = BASE_DIR / "题库"

COMPILER_FALLBACKS = {
    "gcc": r"C:\msys64\ucrt64\bin\gcc.exe",
    "g++": r"C:\msys64\ucrt64\bin\g++.exe",
}


def find_compiler(source_path):
    suffix = source_path.suffix.lower()
    if suffix == ".c":
        tool, std_flag = "gcc", "-std=c11"
    elif suffix in (".cpp", ".cc", ".cxx"):
        tool, std_flag = "g++", "-std=c++17"
    else:
        raise ValueError(f"不支持的源码扩展名：{source_path.suffix}（仅支持 .c / .cpp）")

    resolved = shutil.which(tool)
    if resolved is None:
        fallback = Path(COMPILER_FALLBACKS[tool])
        if fallback.is_file():
            resolved = str(fallback)
    if resolved is None:
        raise ValueError(f"未找到编译器 {tool}，请确认 MSYS2/MinGW 已加入 PATH")
    return resolved, std_flag


def outputs_match(actual, expected, comparison):
    if comparison == "tokens":
        return actual.split() == expected.split()
    return actual.replace("\r\n", "\n") == expected.replace("\r\n", "\n")


def extra_crt_flags(compiler_path):
    """MSYS2 ucrt64 环境下若缺少 libmsvcrt.a 但存在 libucrt.a，自动附加 -mcrtdll=ucrt。"""
    lib_dir = Path(compiler_path).resolve().parent.parent / "lib"
    if (lib_dir / "libucrt.a").is_file() and not (lib_dir / "libmsvcrt.a").is_file():
        return ["-mcrtdll=ucrt"]
    return []


def compile_sources(sources, include_dirs, output_exe, compiler, std_flag):
    cmd = [
        compiler,
        std_flag,
        *extra_crt_flags(compiler),
        "-O2",
        "-Wall",
        "-Wextra",
        "-Wno-unused-parameter",
        "-finput-charset=UTF-8",
    ]
    seen_dirs = set()
    for inc in include_dirs:
        inc_resolved = inc.resolve()
        if inc_resolved not in seen_dirs:
            seen_dirs.add(inc_resolved)
            cmd.extend(["-I", str(inc_resolved)])
    cmd.extend(str(src.resolve()) for src in sources)
    cmd.extend(["-o", str(output_exe)])

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return False, "编译超时（超过 20 秒）"

    if result.returncode != 0:
        err = result.stderr.decode("utf-8", errors="replace").strip()
        out = result.stdout.decode("utf-8", errors="replace").strip()
        detail = err or out or f"编译器退出码 {result.returncode}"
        return False, detail[-2000:]
    return True, ""


def run_case(exe_path, cwd, input_text, expected, timeout, comparison="tokens"):
    stdin = input_text.encode("utf-8")
    try:
        result = subprocess.run(
            [str(exe_path)],
            input=stdin,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "TLE", "detail": f"超过 {timeout:g} 秒"}

    stdout = result.stdout.decode("utf-8", errors="replace")
    stderr = result.stderr.decode("utf-8", errors="replace")
    if result.returncode != 0:
        return {"status": "RE", "detail": stderr[-1000:] or f"退出码 {result.returncode}"}
    if not outputs_match(stdout, expected, comparison):
        return {
            "status": "WA",
            "detail": f"预期：{expected[:300]!r}\n实际：{stdout[:300]!r}",
        }
    return {"status": "AC", "detail": ""}


def parse_problem_id(problem_id):
    if not problem_id.isascii() or not problem_id.isdigit():
        raise ValueError("题号应为数字，例如 1 或 01")
    return f"{int(problem_id):02d}"


def load_problem(problem_id):
    norm_id = parse_problem_id(problem_id)
    manifest = PROBLEMS / f"{norm_id}.json"
    if not manifest.is_file():
        manifest_plain = PROBLEMS / f"{int(problem_id)}.json"
        if manifest_plain.is_file():
            manifest = manifest_plain
        else:
            raise ValueError(f"找不到题库配置：{manifest}")

    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    mode = data.get("mode", "stdio")
    if mode not in ("stdio", "harness"):
        raise ValueError("mode 应为 stdio 或 harness")
    if data.get("comparison") not in ("tokens", "exact"):
        raise ValueError("comparison 应为 tokens 或 exact")
    timeout = float(data["timeout_seconds"])
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("每个测试点的时间限制必须大于 0")
    if not isinstance(data.get("cases"), list) or not data["cases"]:
        raise ValueError("测试点列表不能为空")

    solution = (manifest.parent / data["solution"]).resolve()
    harness = None
    if mode == "harness":
        if not isinstance(data.get("harness"), str) or not data["harness"].strip():
            raise ValueError("harness 模式必须指定 harness 驱动文件路径")
        harness = (manifest.parent / data["harness"]).resolve()
        if not harness.is_file():
            raise ValueError(f"找不到外部驱动文件：{harness}")

    include_dirs = [
        (manifest.parent / item).resolve()
        for item in data.get("include_dirs", [])
        if isinstance(item, str)
    ]

    cases = []
    for entry in data["cases"]:
        if not all(isinstance(entry.get(key), str) for key in ("name", "input", "expected")):
            raise ValueError("测试点的 name、input、expected 必须是字符串")
        cases.append((entry["name"], entry["input"], entry["expected"]))
    return data, mode, solution, harness, include_dirs, cases, timeout


def find_problem_for_file(current_file):
    current_file = current_file.resolve()
    if not current_file.is_file():
        raise ValueError("当前文件不存在或已移动，请重新打开题目文件并保存")
    matches = []
    for manifest in sorted(PROBLEMS.glob("*.json")):
        data = json.loads(manifest.read_text(encoding="utf-8-sig"))
        solution = (manifest.parent / data["solution"]).resolve()
        if solution == current_file:
            matches.append(manifest.stem)
    if not matches:
        raise ValueError("当前文件尚未接入评测。请打开 03_核心代码 下的已接入题目，或用 --list 查看题号")
    if len(matches) != 1:
        raise ValueError("当前文件对应多个题号，请检查 评测/题库 配置")
    return matches[0]


def list_problems():
    if not PROBLEMS.is_dir():
        return 0
    manifests = sorted(
        PROBLEMS.glob("*.json"),
        key=lambda item: (0, int(item.stem)) if item.stem.isdigit() else (1, item.stem),
    )
    if not manifests:
        print("（当前题库为空，尚未生成具体模块代码题）")
        return 0
    for manifest in manifests:
        data = json.loads(manifest.read_text(encoding="utf-8-sig"))
        mode = data.get("mode", "stdio")
        print(f"{manifest.stem} [{mode}]: {data['title']}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="数据结构 C/C++ 本地评测器")
    parser.add_argument("problem", nargs="?", help="题号，例如 01 或 1")
    parser.add_argument("--list", action="store_true", help="列出已接入的题目")
    parser.add_argument("--solution", type=Path, help="评测指定代码文件，默认使用题库配置路径")
    parser.add_argument("--file", type=Path, help="根据当前作答文件自动识别题号（VS Code 使用）")
    args = parser.parse_args(argv)
    try:
        if args.file is not None and (args.problem is not None or args.solution is not None or args.list):
            raise ValueError("--file 不能与题号、--solution 或 --list 同时使用")
        if args.list:
            return list_problems()

        problem_id = find_problem_for_file(args.file) if args.file is not None else args.problem
        if problem_id is None:
            parser.print_help()
            return 2

        data, mode, solution, harness, include_dirs, cases, timeout = load_problem(problem_id)
        if args.solution is not None:
            solution = args.solution.resolve()
        if not solution.is_file():
            raise ValueError(f"找不到作答文件：{solution}")

        compiler, std_flag = find_compiler(solution)
        sources = [solution]
        inc = [solution.parent, *include_dirs]
        if mode == "harness":
            harness_compiler, _ = find_compiler(harness)
            if harness_compiler != compiler:
                raise ValueError("学生源码与驱动文件语言不一致（请统一为 .c 或 .cpp）")
            sources.append(harness)
            inc.append(harness.parent)

        with tempfile.TemporaryDirectory(prefix="ds_judge_", ignore_cleanup_errors=True) as tmpdir:
            exe_path = Path(tmpdir) / "solution.exe"
            ok, compile_err = compile_sources(sources, inc, exe_path, compiler, std_flag)
            if not ok:
                print(f"[CE] 编译失败：\n{compile_err}")
                return 1

            print(f"题目 {problem_id} [{mode}]：{data['title']}")
            print(f"作答文件：{solution}")
            passed = 0
            for name, input_text, expected in cases:
                result = run_case(exe_path, solution.parent, input_text, expected, timeout, data["comparison"])
                print(f"[{result['status']}] {name}")
                if result["status"] == "AC":
                    passed += 1
                else:
                    print(result["detail"])
            print(f"结果：{passed}/{len(cases)} 通过")
            return 0 if passed == len(cases) else 1
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as error:
        print(f"评测配置或运行环境错误：{error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
