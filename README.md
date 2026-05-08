# elf_symbol_utilities

Small utilities for working with ELF symbol information (wrappers around nm output).

Install locally for development:

```bash
pip install -e .
```

Basic usage from Python:

```py
import elf_symbol_utilities as esu
symbols = {}
esu.populate_nm_info("/path/to/elf", "arm-none-eabi-nm", symbols)
for s in esu.sort_by_size(symbols):
    print(s)
```

Command-line scripts in the package can also be run directly (they expect `nm` to be available).
