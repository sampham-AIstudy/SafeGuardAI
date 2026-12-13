"""Chạy một nhánh EXP-021 qua bộ chạy tích hợp đang có."""
from experiments.exp021.system import BRANCHES
from experiments.integrated import run


def register():
    run.SYSTEMS.update(BRANCHES)


def main(argv=None):
    register()
    run.main(argv)


if __name__ == "__main__":
    main()
