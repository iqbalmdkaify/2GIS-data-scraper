from executor import Executor, NoOpExecutor
from io_handler import IOHandler
from runner import Runner
from utils import initiate_cli_parser, initiate_logger


def main() -> None:
    args = initiate_cli_parser()
    initiate_logger(args.log)

    io_handler = IOHandler(output_path=args.output_path)

    if args.dry_run:
        runner = Runner(executor=NoOpExecutor(), io_handler=io_handler)
    else:
        runner = Runner(executor=Executor(), io_handler=io_handler)

    runner.run(city=args.city_name, query=args.query_string)


if __name__ == "__main__":
    main()
