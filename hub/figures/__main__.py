import argparse
import sys

from hub import figures, spec as specmod


def main(argv=None):
    ap = argparse.ArgumentParser(description="The figures of the full report")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, out, kp = figures.run(a.spec, a.out)
    except specmod.SpecError as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for fid, al, p in out:
        print(f"{fid} {al or ''}: {p}")
    print(f"keys: {kp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
