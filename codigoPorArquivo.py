import fork 

arquivo =  open("codigo.txt", "r", encoding="utf-8")
text = arquivo.read()

tokens, erro = fork.executar("arquivo.frk", text)
if erro is not None:
    print(erro)
else:
    print(tokens) 