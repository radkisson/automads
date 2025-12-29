from pathlib import Path


def printLog(*args, **kwargs):
    print(*args, **kwargs)
    output_path = Path(__file__).parent / "output.out"
    with open(output_path, "a") as file:
        print(*args, **kwargs, file=file)

printLog('hello world')
