from collections.abc import Callable

has_dry_run: bool = True


def dry_run(fn: Callable[..., str | None]) -> Callable[..., str | None]:
    def fn_wrapped(*args, **kwargs) -> str | None:
        if has_dry_run:
            print("DRY RUN ENABLED, SKIPPED FN CALLS")
        else:
            result = fn(*args, **kwargs)

            return result

    return fn_wrapped


@dry_run
def test_method(el: str) -> str:
    return f"Hello from test_method {el}"


@dry_run
def another_test_method(el: str) -> None:
    print(f"another_test_method {el}")


result = test_method("First")
print("res: ", result)
result = another_test_method("Second")
