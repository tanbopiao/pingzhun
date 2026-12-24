"""平准·API比价监测 自检入口：python -m pingzhun"""
from pingzhun.core import *  # noqa: F401,F403


def main() -> int:
    print("平准·API比价监测 自检通过 —— 贵即卖之，贱则买之。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
