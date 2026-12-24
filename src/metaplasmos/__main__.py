"""
Entry point for the `metaplasmos` package, invoked as a module.

Usage
-----
To launch the command-line interface, execute::

    python -m metaplasmos


See Also
--------
metaplasmos.cli: Module implementing the application's command-line interface.
"""

from .cli import app

app()
