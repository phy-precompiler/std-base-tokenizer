""" Interfaces of module `std_base_toknzer`. 

These methods are strictly compatible with builtin `tokenize` module.
"""
__all__ = [
    'StdBaseToknzer',
]
__version__ = '0.1.0rc1'


# imports
from typing import Callable

# local imports
from phy_std_base_tokenzier._phy_compat import TokGen
from phy_std_base_tokenzier.compat import generate_tokens


class StdBaseToknzer:
    """ class that conform to `BaseToknzer` protocol """

    def generate_toks(self, str_readline: Callable[[], str]) -> TokGen:
        """ rename method name from `generate_tokens` (builtin tokenize module compatible) 
        to `generate_toks` (base tokenizer protocol) 
        """
        return generate_tokens(str_readline)
