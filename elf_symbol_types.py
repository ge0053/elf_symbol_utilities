
class Symbol:
    def __init__(self, name,size,path,address,lineNumber,symbolType,stack,callees,callers ):
        self.name = name
        self.size= size
        self.path=path
        self.address=address
        self.lineNumber=lineNumber
        self.symbolType=symbolType
        self.stack=stack
        self.callees=callees
        self.callers=callers

    def __repr__(self):
        return f"<Symbol {self.name}>"

    def __str__(self):
        size=self.size
        if(self.size==""):
            size="0"
        return (
            f"{self.name} 0x{self.address} {size}B\
                {self.path}:{self.lineNumber} ({self.callees})"
                )