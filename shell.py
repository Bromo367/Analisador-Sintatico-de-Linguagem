import fork 

while True:
    text = input('FORK >> ')
    tokens, erro = fork.executar("<stdin>", text)
    if erro is not None:
        print(erro.detalhes)
    else:
        print(tokens)
