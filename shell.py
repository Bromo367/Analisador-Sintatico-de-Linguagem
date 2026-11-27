import fork 

while True:
    text = input('FORK >> ')
    tokens, erro = fork.executar("arquivo.frk", text)
    if erro is not None:
        print(erro.to_string())
    else:
        print(tokens)
