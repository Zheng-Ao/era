#!/usr/bin/env python3
"""
era — roguelike historical generator engine

基于 H_transform 引擎（矛盾必须改变形式 + 物质约束 + 生产力驱动 + 玩家偶然选择）。

Usage:
    export ANTHROPIC_API_KEY=...

    # 单局玩家模式
    python era.py --w0 worlds/asher.md

    # 评估模式（多次纯引擎跑，无玩家输入，用于稳定性评估）
    python era.py --w0 worlds/asher.md --runs 5 --no-player \\
        --output-dir eval_runs/asher_v01/
"""

import os
import sys
import json
import argparse
import re
from datetime import datetime
from pathlib import Path

try:
    import anthropic
except ImportError:
    print("需要 anthropic SDK：pip install anthropic", file=sys.stderr)
    sys.exit(1)


REPO_ROOT = Path(__file__).parent
ENGINE_PROMPT_PATH = REPO_ROOT / "engine_prompt.md"
PLAYER_ACTION_TEMPLATE_PATH = REPO_ROOT / "player_action_template.md"


def load_prompt(path: Path) -> str:
    if not path.exists():
        print(f"错误：找不到 prompt 文件 {path}", file=sys.stderr)
        sys.exit(1)
    return path.read_text(encoding="utf-8")


def build_prompt(world_state: str, prior_actions: list, epoch_n: int) -> str:
    engine_template = load_prompt(ENGINE_PROMPT_PATH)

    if prior_actions:
        action_template = load_prompt(PLAYER_ACTION_TEMPLATE_PATH)
        action_log = "\n".join(
            f"- 第 {a['epoch']} 纪元，玩家扮演「{a['role']}」，行动：{a['action']}"
            for a in prior_actions
        )
        action_block = action_template.format(action_log=action_log)
    else:
        action_block = ""

    return engine_template.format(
        world_state=world_state,
        action_block=action_block,
        epoch_n=epoch_n,
    )


def call_engine(prompt: str, model: str) -> str:
    client = anthropic.Anthropic()
    message = client.messages.create(
        model=model,
        max_tokens=8192,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def parse_roles(epoch_output: str) -> list[tuple[str, str]]:
    """Extract role options from the engine's 可扮演角色 section."""
    match = re.search(r"\*\*可扮演角色\*\*[：:]?\s*(.+?)(?=\n\n\*\*|\Z)", epoch_output, re.DOTALL)
    if not match:
        match = re.search(r"可扮演角色[：:]?\s*(.+?)(?=\n\n\S+\s*[：:]|\Z)", epoch_output, re.DOTALL)
    if not match:
        return []

    section = match.group(1)
    roles = []
    for line in section.split("\n"):
        line = line.strip()
        if line.startswith(("- ", "• ", "* ", "1.", "2.", "3.", "4.", "5.")):
            content = re.sub(r"^[-•*\d.]+\s*", "", line)
            for sep in ["——", "—", "：", ":"]:
                if sep in content:
                    name, desc = content.split(sep, 1)
                    roles.append((name.strip(), desc.strip()))
                    break
            else:
                roles.append((content, ""))
    return roles


def extract_world_state(epoch_output: str) -> str:
    """Extract the 新世界状态 section as the next epoch's input."""
    match = re.search(r"\*\*新世界状态\*\*[：:]?\s*(.+?)(?=\n\n\*\*可扮演角色|\Z)", epoch_output, re.DOTALL)
    if not match:
        match = re.search(r"新世界状态[：:]?\s*(.+?)(?=可扮演角色|\Z)", epoch_output, re.DOTALL)
    if not match:
        return epoch_output  # fallback
    return match.group(1).strip()


def prompt_user_for_role(roles: list[tuple[str, str]]) -> tuple[str, str] | None:
    print()
    print("─" * 60)
    print("可扮演角色：")
    for i, (name, desc) in enumerate(roles, 1):
        print(f"  {i}. {name} — {desc}")
    print("  0. 自定义（你自己描述要扮演谁）")
    print("  s. 跳过此纪元")

    choice = input("\n选哪个？(数字 / s)：").strip().lower()
    if choice == "s":
        return None

    if choice == "0":
        role = input("你想扮演什么样的角色？> ").strip()
    else:
        try:
            idx = int(choice) - 1
            if not (0 <= idx < len(roles)):
                print("无效选择，跳过。")
                return None
            name, desc = roles[idx]
            role = f"{name}（{desc}）" if desc else name
        except ValueError:
            print("无效输入，跳过。")
            return None

    action = input(f"\n作为「{role}」，下一纪元期间你要做什么？\n> ").strip()
    return (role, action)


def run_game(w0: str, w0_path: str, num_epochs: int, model: str, no_player: bool, verbose: bool = True) -> dict:
    """Single run. Returns state dict with markdown summary."""
    state = {
        "w0_file": w0_path,
        "w0_text": w0,
        "model": model,
        "no_player": no_player,
        "num_epochs": num_epochs,
        "start_time": datetime.now().isoformat(),
        "epochs": [],
        "player_actions": [],
    }

    current_world = w0
    md_parts = [f"# era run\n\n- W0: `{w0_path}`\n- model: `{model}`\n- no_player: `{no_player}`\n- date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n## W0\n\n{w0}\n"]

    for epoch_n in range(1, num_epochs + 1):
        if verbose:
            print(f"  纪元 {epoch_n}/{num_epochs} 生成中…", file=sys.stderr)

        prompt = build_prompt(current_world, state["player_actions"], epoch_n)
        output = call_engine(prompt, model)

        if not no_player:
            print(output)

        state["epochs"].append({
            "n": epoch_n,
            "input_world_state": current_world,
            "output": output,
        })

        md_parts.append(f"\n## Epoch {epoch_n}\n\n{output}\n")

        current_world = extract_world_state(output)

        if not no_player and epoch_n < num_epochs:
            roles = parse_roles(output)
            if roles:
                action = prompt_user_for_role(roles)
                if action:
                    state["player_actions"].append({
                        "epoch": epoch_n,
                        "role": action[0],
                        "action": action[1],
                    })

    state["final_world_state"] = current_world
    state["end_time"] = datetime.now().isoformat()
    state["markdown"] = "\n".join(md_parts)
    return state


def play(w0_path: str, num_epochs: int, model: str, no_player: bool, num_runs: int, output_dir: str | None):
    w0 = Path(w0_path).read_text(encoding="utf-8")

    if output_dir:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
    else:
        out = None

    if not no_player and num_runs == 1:
        print("\n" + "═" * 60)
        print("起始世界状态（W0）")
        print("═" * 60)
        print(w0)

    for run_n in range(1, num_runs + 1):
        if num_runs > 1:
            print(f"\n  ── Run {run_n}/{num_runs} ──", file=sys.stderr)

        state = run_game(w0, w0_path, num_epochs, model, no_player)

        if out:
            run_id = f"run_{run_n:02d}"
            (out / f"{run_id}.md").write_text(state["markdown"], encoding="utf-8")
            (out / f"{run_id}.json").write_text(
                json.dumps({k: v for k, v in state.items() if k != "markdown"}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print(f"  存档：{out}/{run_id}.{{md,json}}", file=sys.stderr)
        else:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            Path(f"era_save_{ts}.json").write_text(
                json.dumps({k: v for k, v in state.items() if k != "markdown"}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            Path(f"era_save_{ts}.md").write_text(state["markdown"], encoding="utf-8")
            print(f"  存档：era_save_{ts}.{{md,json}}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="era — roguelike historical generator engine")
    parser.add_argument("--w0", default="worlds/asher.md", help="W0 文件（默认 worlds/asher.md）")
    parser.add_argument("--epochs", type=int, default=3, help="纪元数（默认 3）")
    parser.add_argument("--runs", type=int, default=1, help="跑几次（>1 用于评估）")
    parser.add_argument("--no-player", action="store_true", help="纯引擎模式，跳过玩家输入")
    parser.add_argument("--output-dir", default=None, help="输出目录（默认按时间戳存到 cwd）")
    parser.add_argument("--model", default="claude-opus-4-5", help="模型名（默认 claude-opus-4-5）")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("错误：需要设置 ANTHROPIC_API_KEY 环境变量", file=sys.stderr)
        print("例：export ANTHROPIC_API_KEY=sk-ant-...", file=sys.stderr)
        sys.exit(1)

    play(args.w0, args.epochs, args.model, args.no_player, args.runs, args.output_dir)


if __name__ == "__main__":
    main()
