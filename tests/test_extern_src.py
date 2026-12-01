"""batch test against external source"""

# imports
import json
import tokenize as builtin_tokenize
from io import StringIO
from pathlib import Path
from token import tok_name as builtin_tok_name_map

import polars as pl
import pytest

# constants
TEST_DIR = Path(__file__).resolve().parent
BASE_DIR = TEST_DIR.parent
SRC_DIR = BASE_DIR / 'src'
EXTERN_DIR = BASE_DIR / 'extern'
TEST_OUTPUT_DIR = TEST_DIR / 'output'


@pytest.mark.skip()
def test_tokenize_external_source():
    # this imports has to be place here for this test case may be skipped
    # pylint: disable=import-outside-toplevel
    from phy_std_base_tokenzier import StdBaseToknzer

    base_toknzer = StdBaseToknzer()

    root_dir = EXTERN_DIR / 'cpython_tests'
    # root_dir = EXTERN_DIR / 'django'

    # DO NOT repeat on succeeded files
    skipped_files = TEST_OUTPUT_DIR / 'skip_files.json'
    if not skipped_files.exists():
        with skipped_files.open('w', encoding='utf-8') as _file:
            _file.write('{}')

    with skipped_files.open('r', encoding='utf-8') as _file:
        skipped_files_dict = json.load(_file)

    # skip file in "tests/unpassed_cases"
    unpassed_case_file_stem_set = set()
    for _file in (TEST_DIR / 'unpassed_cases').iterdir():
        if _file.suffix == '.py':
            unpassed_case_file_stem_set.add(_file.stem)

    # walk directory & tokenize files
    for py_file_to_test in root_dir.rglob('*.py'):
        # print info
        print('>>>>>>>>>>>>>>> Start tokenizing: ', py_file_to_test)

        # skip succeeded
        if skipped_files_dict.get(str(py_file_to_test), None):
            print('skipped: ', py_file_to_test)
            continue

        # skip file in "tests/unpassed_cases"
        if (
            root_dir.stem == 'cpython_tests'
            and py_file_to_test.stem in unpassed_case_file_stem_set
        ):
            print('skipped: ', py_file_to_test)
            continue

        # tokenize file
        with py_file_to_test.open(encoding='utf-8') as _f:
            try:
                code_content = StringIO(_f.read())

            # cpython test cases may contains bad encoded files
            except UnicodeDecodeError as _err:
                print(_err)
                continue

            df = pl.DataFrame(
                [
                    {
                        '_i': _i,
                        'type_val': _tok.type,
                        'type_name': _tok.ns_type.name,
                        'string': _tok.string,
                        'lineno': _tok.start[0],
                        'col_offset': _tok.start[1],
                        'end_lineno': _tok.end[0],
                        'end_col_offset': _tok.end[1],
                        'line': _tok.line,
                    }
                    for _i, _tok in enumerate(base_toknzer.generate_toks(code_content.readline))
                ]
            )

        # re-tokenize with builtin tokenizer
        with py_file_to_test.open(encoding='utf-8') as _f:
            code_content = StringIO(_f.read())

            # there may be new syntax that unrecognized by current tokenizer
            try:
                builtin_df = pl.DataFrame(
                    [
                        {
                            '_i': _i,
                            'type_val': _token.type,
                            'type_name': builtin_tok_name_map.get(_token.type),
                            'string': _token.string,
                            'lineno': _token.start[0],
                            'col_offset': _token.start[1],
                            'end_lineno': _token.end[0],
                            'end_col_offset': _token.end[1],
                            'line': _token.line,
                        }
                        for _i, _token in enumerate(
                            builtin_tokenize.generate_tokens(code_content.readline)
                        )
                    ]
                )

            except Exception as err:
                print(err)
                continue

        # test whether 2 dataframes are the same
        is_identical = df.equals(builtin_df)

        # if not identical, generate diff dataframe
        if not is_identical:
            columns = [_col for _col in df.columns if _col != '_i']
            diff_df = (
                df.join(
                    builtin_df,
                    on='_i',
                    how='full',
                    coalesce=False,
                    suffix='_right',
                    validate='1:1',
                )
                .filter(
                    pl.any_horizontal(
                        pl.col(_col).ne_missing(pl.col(f'{_col}_right'))
                        for _col in ['_i', *columns]
                    )
                )
                .sort(pl.coalesce('_i', f'_i_right'))
            )

            diff_df.write_csv(TEST_OUTPUT_DIR / 'diff.csv', quote_style='necessary')
            raise ValueError(
                f'Unparsed results are different between parser & builtin for {py_file_to_test}'
            )

        # if succeeded, skip it in the future
        skipped_files_dict[str(py_file_to_test)] = True
        with skipped_files.open('w', encoding='utf-8') as _file:
            json.dump(skipped_files_dict, _file, ensure_ascii=False, indent=2)
