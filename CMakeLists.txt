cmake_minimum_required(VERSION 3.15...3.26)
project(${SKBUILD_PROJECT_NAME} LANGUAGES C)

find_package(
  Python
  COMPONENTS Development.Module
  REQUIRED)

python_add_library(
  _tokenize MODULE 
  src/phy_std_base_tokenzier/_tokenize/_tokenize_module.c 
  src/phy_std_base_tokenzier/_tokenize/_tokenize.c
  src/phy_std_base_tokenzier/_tokenize/lexer/buffer.c
  src/phy_std_base_tokenzier/_tokenize/lexer/lexer.c
  src/phy_std_base_tokenzier/_tokenize/lexer/state.c
  src/phy_std_base_tokenzier/_tokenize/tokenizer/helpers.c
  src/phy_std_base_tokenzier/_tokenize/tokenizer/readline_tokenizer.c
  src/phy_std_base_tokenzier/_tokenize/tokenizer/string_tokenizer.c
  src/phy_std_base_tokenzier/_tokenize/tokenizer/utf8_tokenizer.c
  WITH_SOABI
)

install(TARGETS _tokenize DESTINATION phy_std_base_tokenzier)
install(
  FILES src/phy_std_base_tokenzier/__init__.py
        src/phy_std_base_tokenzier/_tokenize.pyi
        src/phy_std_base_tokenzier/_token_type.py
        src/phy_std_base_tokenzier/_phy_compat.py
        src/phy_std_base_tokenzier/compat.py
  DESTINATION phy_std_base_tokenzier
)
