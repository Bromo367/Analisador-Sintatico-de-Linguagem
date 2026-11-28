import fork 

while True:
    texto = input('FORK >> ')
    if texto != '':
        tokens, erro = fork.executar("<stdin>", texto)
        
        if erro is not None:
            print(erro)
        else:
            print(tokens)
