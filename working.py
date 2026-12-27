"""Project entry point. Run the same stages as action_make_all.py."""
from action_make_all import cli, main


def make_readme(**kwargs):
    import working_readmes
    working_readmes.main(**kwargs)


if __name__ == "__main__":
    cli()
