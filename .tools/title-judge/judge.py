#!/usr/bin/env python3
"""零成本标题评估工具：读取 prompt.txt + article.md，调用 agy -p（或输出组装好的 prompt）生成 10 条候选标题并打分。"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent


def clean_article(path: pathlib.Path, max_chars: int = 3000) -> str:
    raw = path.read_text(encoding="utf-8")
    lines = []
    for ln in raw.splitlines():
        s = ln.strip()
        if re.match(r"^#\s", s):
            continue
        if s.startswith("<!--") or s.startswith("<img") or re.match(r"^!\[", s):
            continue
        if s == "---":
            continue
        lines.append(ln)
    return "\n".join(lines).strip()[:max_chars]


def build_prompt(article_path: pathlib.Path, max_chars: int = 3000) -> str:
    tpl = (HERE / "prompt.txt").read_text(encoding="utf-8")
    body = clean_article(article_path, max_chars=max_chars)
    return tpl.replace("{{article}}", body)


def main() -> int:
    parser = argparse.ArgumentParser(description="免费 title-judge（agy CLI / 本地直跑，无外部 API 费用）")
    parser.add_argument("article", type=pathlib.Path, help="目标 article.md 路径")
    parser.add_argument("--max-chars", type=int, default=3000, help="截取正文前 N 字（默认 3000）")
    parser.add_argument("--print-prompt", action="store_true", help="只输出组装好的 prompt，不调子进程")
    parser.add_argument("--out", type=pathlib.Path, help="把评估结果同时写入指定文件")
    args = parser.parse_args()

    if not args.article.exists():
        print(f"找不到文章文件: {args.article}", file=sys.stderr)
        return 1

    prompt = build_prompt(args.article, max_chars=args.max_chars)
    if args.print_prompt:
        print(prompt)
        return 0

    agy_bin = shutil.which("agy")
    if not agy_bin:
        print("未找到 agy CLI，已退回输出 prompt（可直接交给当前 AI 会话执行）：\n", file=sys.stderr)
        print(prompt)
        return 2

    res = subprocess.run(
        [agy_bin, "-p", prompt, "--output-format", "text", "--disable-slash-commands"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=90,
    )
    if res.returncode != 0:
        print(res.stderr or res.stdout, file=sys.stderr)
        return res.returncode

    output = res.stdout.strip()
    print(output)
    if args.out:
        args.out.write_text(output + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
