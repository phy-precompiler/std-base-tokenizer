""" These methods are strictly compatible with builtin `tokenize` module. """

# imports
from tokenize import detect_encoding, TokenError
import itertools

# local imports; pylint: disable=import-error,no-name-in-module
from phy_std_base_tokenzier._tokenize import TokenizerIter
from phy_std_base_tokenzier._token_type import tok_name
from phy_std_base_tokenizer._phy_compat import TokInfo, TokGen, StdTokType


def tokenize(readline) -> TokGen:
    """
    The tokenize() generator requires one argument, readline, which
    must be a callable object which provides the same interface as the
    readline() method of built-in file objects.  Each call to the function
    should return one line of input as bytes.  Alternatively, readline
    can be a callable function terminating with StopIteration:
        readline = open(myfile, 'rb').__next__  # Example of alternate readline

    The generator produces 5-tuples with these members: the token type; the
    token string; a 2-tuple (srow, scol) of ints specifying the row and
    column where the token begins in the source; a 2-tuple (erow, ecol) of
    ints specifying the row and column where the token ends in the source;
    and the line on which the token was found.  The line passed is the
    physical line.

    The first token sequence will always be an ENCODING token
    which tells you which encoding was used to decode the bytes stream.
    """
    encoding, consumed = detect_encoding(readline)
    rl_gen = itertools.chain(consumed, iter(readline, b""))
    if encoding is not None:
        if encoding == "utf-8-sig":
            # BOM will already have been stripped.
            encoding = "utf-8"

        yield TokInfo.new_std(
            ns_type=StdTokType.ENCODING,
            string=encoding,
            start=(0, 0),
            end=(0, 0),
            line=''
        )

    yield from _generate_tokens_from_c_tokenizer(rl_gen.__next__, encoding, extra_tokens=True)


def generate_tokens(readline) -> TokGen:
    """Tokenize a source reading Python code as unicode strings.

    This has the same API as tokenize(), except that it expects the *readline*
    callable to return str objects instead of bytes.
    """
    return _generate_tokens_from_c_tokenizer(readline, extra_tokens=True)


def _transform_msg(msg):
    """Transform error messages from the C tokenizer into the Python tokenize

    The C tokenizer is more picky than the Python one, so we need to massage
    the error messages a bit for backwards compatibility.
    """
    if "unterminated triple-quoted string literal" in msg:
        return "EOF in multi-line string"
    return msg


def _generate_tokens_from_c_tokenizer(source, encoding=None, extra_tokens=False) -> TokGen:
    """Tokenize a source reading Python code as unicode strings using the internal C tokenizer"""
    if encoding is None:
        it = TokenizerIter(source, extra_tokens=extra_tokens)
    else:
        it = TokenizerIter(source, encoding=encoding, extra_tokens=extra_tokens)
    try:
        for info in it:
            _token_type, _token_string, _start, _end, _line = tuple(info)
            _token_type_name = tok_name[_token_type]

            yield TokInfo.new_std(
                ns_type=StdTokType[_token_type_name],
                string=_token_string,
                start=_start,
                end=_end,
                line=_line,
            )

    except SyntaxError as e:
        if type(e) is not SyntaxError:
            raise e from None
        msg = _transform_msg(e.msg)
        raise TokenError(msg, (e.lineno, e.offset)) from None

