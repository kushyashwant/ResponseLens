import sys

from app.config import load_raw, parse_config


def main(path):
    cfg = parse_config(load_raw(path))
    print(f"starting sync with timeout={cfg['timeout']}s retries={cfg['retries']}")


if __name__ == "__main__":
    main(sys.argv[1])
