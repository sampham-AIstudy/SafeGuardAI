"""Run one EXP-021 branch through the existing integrated runner."""
from experiments.exp021.system import BRANCHES
from experiments.integrated import run


def register():
    run.SYSTEMS.update(BRANCHES)


def main(argv=None):
    register()
    run.main(argv)


if __name__ == "__main__":
    main()
