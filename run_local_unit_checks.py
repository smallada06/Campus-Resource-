"""
Very small test runner to execute a subset of unit tests without invoking pytest
to avoid loading project-wide conftest and heavy C-extensions during CI in this env.

This runner imports the test files directly and runs any functions that start with
`test_` and reports failures.
"""
import importlib.util
import sys
import traceback


def run_test_file(path):
    spec = importlib.util.spec_from_file_location('temp_tests', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    failures = 0
    for name in dir(mod):
        if name.startswith('test_'):
            fn = getattr(mod, name)
            if callable(fn):
                try:
                    fn()
                    print(f'OK: {name}')
                except AssertionError:
                    failures += 1
                    print(f'FAIL: {name}')
                    traceback.print_exc()
                except Exception:
                    failures += 1
                    print(f'ERROR: {name}')
                    traceback.print_exc()
    return failures


def main():
    paths = [
        'tests/test_utils_ics.py',
        'tests/test_pagination.py',
    ]

    total_failures = 0
    for p in paths:
        print('Running:', p)
        total_failures += run_test_file(p)

    if total_failures:
        print(f'Completed with {total_failures} failures')
        sys.exit(1)
    else:
        print('All local unit checks passed')


if __name__ == '__main__':
    main()
