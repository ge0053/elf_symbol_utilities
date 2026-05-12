#!/usr/bin/env python3
"""
Compare two symbol lists and print differences.

File A (counts):
    <count> <symbol>
    e.g., "2385 gpio_pin_set"

File B (map):
    <addr> <type> <symbol>
    e.g., "080036f8 t zvfs_fdtable_call_ioctl"

Default behavior:
- Case-sensitive compare
- Deduplicate symbols within each file
- Prints:
  * Only-in-A (with counts)
  * Only-in-B (just symbol names)
  * Symmetric difference

Usage:
    python symdiff_symbols.py A.txt B.txt
Options:
    --case-insensitive    Compare symbols case-insensitively
    --only-a              Print only symbols in A but not in B (with counts)
    --only-b              Print only symbols in B but not in A
    --symdiff             Print symmetric difference (symbols present in exactly one file)
    --csv                 Output CSV format for selected view(s)
    --quiet               Suppress section headers
"""

import argparse
import sys
import subprocess
from collections import defaultdict
import pprint
try:
    from . import elf_symbol_types as elf
except:
    import elf_symbol_types as elf




def parse_args():
    p = argparse.ArgumentParser(description="Compute symbol differences between two files.")
    #p.add_argument("--elf",default="/home/georg/gitrepos/EVAL_ADIN1110-OPC_UAFX/build/zephyr/zephyr.elf", help="elf file which created the trace file")
    p.add_argument("--nm-exe",default="arm-none-eabi-nm", help="which nm to use. the value is not checked")
    p.add_argument("--elf",default="/home/georg/gitrepos/EVAL_ADIN1110-OPC_UAFX/external_tools/.cache/zephyr.elf", help="elf file which created the trace file")
    view = p.add_mutually_exclusive_group()
    return p.parse_args()

def populate_nm_info(elf_file,nm_exe,symbols:elf.Symbol):
    """
    Returns:
        sym_set: set[key]
        key_to_orig: dict[key] -> orig_symbol (preserve original case)
    """
    result=subprocess.run([nm_exe, elf_file, "-lS", "--format=posix"],capture_output=True,text=True)
    # output is a space seperated list:
    #name symbolType address size path:lineNumber
    #name symbolType and address is always present. the rest may be missing

    for  line in result.stdout.splitlines():
        if ("__start" in line):
            stop=1
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 3:
            continue
        try:
            parts[3]=int(parts[3],16) #change to number
        except:
            parts.insert(3,0) # if it fails, insert 0

        if len(parts) >= 5: #symbol location not found
            location=parts[4].split(sep=":")
            parts[4]=location[0]
            parts.append(location[1])
        if len(parts) <6:
            for i in range(6-len(parts)):
                parts.append("")
        # Symbol = last field, to handle extra columns safely
        sym = parts[0]

        if sym not in symbols:
            symbols[sym] = elf.Symbol(name=parts[0],
                                          symbolType=parts[1],
                                          address=parts[2],
                                          size=parts[3],
                                          path=parts[4],
                                          lineNumber=parts[5],
                                          stack=0,
                                          callees={},
                                          callers={},
                                          )
        else:
            symbols[sym].name=parts[0]
            symbols[sym].symbolType=parts[1]
            symbols[sym].address=parts[2]
            symbols[sym].size=parts[3]
            symbols[sym].path=parts[4]
            symbols[sym].lineNumber=parts[5]



def sort_by_size(func_dict: dict):
    def size_as_int(func):
        # handle empty string: treat as zero
        if func.size=="" or func.size is None:
            return 0
        try:
            return int(func.size,16)
        except Exception:
            # if size is already an int
            return int(func.size)

    # returns a list of the function_sym objects sorted by size
    return sorted(func_dict.values(), key=size_as_int)


def main():
    args = parse_args()
    symbols:{elf.symbol}={}
    populate_nm_info(args.elf,args.nm_exe,symbols)
    tmp_dict={}
    for symbol in symbols:
        if (len(symbols[symbol].callees)==0):
            tmp_dict[symbol]=symbols[symbol]
            #print(b_key_to_orig[symbol])
    sorted_symbols=sort_by_size(tmp_dict)
    for i in sorted_symbols:
        print(i)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        # Allow piping to head, etc.
        pass