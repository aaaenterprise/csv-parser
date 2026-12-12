import argparse


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--some", help="Example option")
    parser.add_argument("--that", help="Example option")
    args = parser.parse_args()
    print(f"Arguments: {args}")

    if args.some is not None:
        print(f"--some: {args.some} from csv-parser!")
    if args.that is not None:
        print(f"--that: {args.that} from csv-parser!")
    else:
        print("Hello from csv-parser!")
