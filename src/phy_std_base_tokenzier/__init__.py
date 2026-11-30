""" Interfaces of module `std_base_toknzer`. 

These methods are strictly compatible with builtin `tokenize` module.
"""
__all__ = [
    'generate_toks',
]
__version__ = '0.1.0rc1'


# imports
from typing import Callable

# local imports
from phy_std_base_tokenzier._phy_compat import TokGen
from phy_std_base_tokenzier.compat import generate_tokens


def generate_toks(str_readline: Callable[[], str]) -> TokGen:
    """ conform to `BaseToknzer` protocol """
    return generate_tokens(str_readline)
