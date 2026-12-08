"""中文選單。批次檔只放 ASCII，中文由這裡輸出，避免 cmd 解析 UTF-8 批次檔出錯。"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENU = """
===== 鉄道にっぽん！限定特別版 繁體中文化 =====
 1. 安裝 / 更新中文化
 2. 查看狀態
 3. 解除安裝（還原原版）
 0. 離開
請先關閉遊戲再操作。"""


def run(command, extra):
    script = os.path.join(ROOT, "twmod.py")
    return subprocess.call([sys.executable, "-I", "-X", "utf8", script, command, *extra]) == 0


def main():
    extra = sys.argv[1:]
    while True:
        print(MENU, flush=True)
        try:
            choice = input("請輸入選項：").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if choice == "0":
            return
        if choice == "1":
            print("建置中，約需一到數分鐘...", flush=True)
            ok = run("build", extra) and run("install", extra)
            print("安裝完成。" if ok else "操作失敗，請保留上方訊息。")
        elif choice in ("2", "3"):
            if not run("status" if choice == "2" else "restore", extra):
                print("操作失敗，請保留上方訊息。")


if __name__ == "__main__":
    main()
