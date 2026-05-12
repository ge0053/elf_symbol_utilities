#!/usr/bin/env python3
"""


"""

import argparse
import sys
import subprocess
from collections import defaultdict
import pprint
import os.path

try:
    from  . import elf_symbol_types as elf_type
except:
    
    import elf_symbol_types as elf_type
try:
    from . import get_symbol_data as elf
except:
    import get_symbol_data as elf



def parse_args():
    p = argparse.ArgumentParser(description="Compute symbol differences between two files.")
    #p.add_argument("--elf",default="/home/georg/gitrepos/EVAL_ADIN1110-OPC_UAFX/build/zephyr/zephyr.elf", help="elf file which created the trace file")
    p.add_argument("--nm-exe",default="arm-none-eabi-nm", help="which nm to use. the value is not checked")
    p.add_argument("--elf",default="/home/georg/gitrepos/EVAL_ADIN1110-OPC_UAFX/external_tools/.cache/zephyr.elf", help="elf file which created the trace file")
    p.add_argument("--filter",default="open62541", help="elf file which created the trace file")

    view = p.add_mutually_exclusive_group()
    return p.parse_args()







def main():
    args = parse_args()
    if not os.path.isfile(args.elf):
        sys.exit('no such file')
    symbols:{elf.symbol}={}
    elf.populate_nm_info(args.elf,args.nm_exe,symbols)
    filtered_symbols:list[elf.symbol]=[]
    for sym in list(symbols.values()):
        if args.filter in sym.path:
            filtered_symbols.append(sym)
    data_symbols:list[elf.symbol]=[]
    data=0
    for sym in filtered_symbols:
        if sym.symbolType in ("D","d"):
            data_symbols.append(sym)
            data+=sym.size
    bss_symbols:list[elf.symbol]=[]
    bss=0
    for sym in filtered_symbols:
        if sym.symbolType in ("B","b"):
            bss_symbols.append(sym)
            bss+=sym.size
    text_symbols:list[elf.symbol]=[]
    text=0
    for sym in filtered_symbols:
        if sym.symbolType in ("t","T","r","R"):
            text_symbols.append(sym)
            text+=sym.size
    RAM=data+bss
    ROM=text+data
    TOTAL=RAM+ROM

    print(text, data,bss,text+data+bss,hex(text+data+bss),args.elf,ROM,RAM,TOTAL)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        # Allow piping to head, etc.
        pass