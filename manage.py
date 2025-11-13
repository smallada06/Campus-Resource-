#!/usr/bin/env python3
"""
Simple manage script to run Flask commands with the application's factory.

Usage:
  ./manage.py db upgrade
  ./manage.py run

This script sets `FLASK_APP=src.app:create_app` and execs the `flask` CLI with
the provided arguments so you can run `flask db` commands from project root.
"""
import os
import sys


def main():
    # Default FLASK_APP to the factory callable
    os.environ.setdefault('FLASK_APP', 'src.app:create_app')

    if len(sys.argv) == 1:
        print('Usage: manage.py <flask-args>')
        print('Example: manage.py db upgrade')
        sys.exit(1)

    # Proxy to `flask` executable (assumes it's installed in PATH)
    cmd = ['flask'] + sys.argv[1:]
    os.execvp('flask', cmd)


if __name__ == '__main__':
    main()
