TT_NUMERO = 'NUMERO'
TT_STRING = 'STRING'
TT_MAIS = 'MAIS'
TT_MENOS = 'MENOS'
TT_MULT = 'MULT'
TT_DIV = 'DIV'
TT_APAREN = 'APAREN'
TT_FPAREN = 'FPAREN'
TT_FDA = 'FDA'

class Erro:
    def __init__(self, pos, caractereErro, fn, detalhes):
        self.pos=pos
        self.caractereErro = caractereErro
        self.fn = fn
        self.detalhes = detalhes

    def to_string(self):
        resultado = ''
        resultado += f'Erro no arquivo {self.fn}\n'
        resultado += f'Posição: {self.pos}\n'
        resultado += f'{self.caractereErro}:{self.detalhes}'
        return resultado

class ErroCaractereInvalido(Erro):
    def __init__(self, pos, caractereErro, fn, detalhes):
        super().__init__(pos, caractereErro, fn, detalhes)

    def to_string(self):
        return super().to_string()

class Token:
    def __init__(self, tipo, valor = None):
        self.tipo = tipo
        self.valor = valor

    def __repr__(self):
        if self.valor is not None:
            return f'{self.tipo}:{self.valor}'
        return f'{self.tipo}'
    
class Lexer:
    def __init__(self, fn, texto):
        self.fn = fn
        self.texto = texto
        self.pos = - 1
        self.caractereAtual = None
        self.avancar()
        
    def avancar(self):
        self.pos+=1
        if self.pos < len(self.texto):
            self.caractereAtual = self.texto[self.pos]
        else: self.caractereAtual = None
        
    def crieToken(self):
        tokens = []
        
        while self.caractereAtual != None:
            if self.caractereAtual.isspace():
                self.avancar()
            elif self.caractereAtual == '+':
                tokens.append(Token(TT_MAIS))
                self.avancar()
            elif self.caractereAtual == '-':
                tokens.append(Token(TT_MENOS))
                self.avancar()
            elif self.caractereAtual == '*':
                tokens.append(Token(TT_MULT))
                self.avancar()
            elif self.caractereAtual == '/':
                tokens.append(Token(TT_DIV))
                self.avancar()
            elif self.caractereAtual == '(':
                tokens.append(Token(TT_APAREN))
                self.avancar()
            elif self.caractereAtual == ')':
                tokens.append(Token(TT_FPAREN))
                self.avancar()
            elif self.caractereAtual.isdigit():
                tokens.append(self.criarNumero())
            elif self.caractereAtual.isalpha():
                tokens.append(self.criarString())
            else:
                pos_erro = self.pos
                char_erro = self.caractereAtual
                nome_arquivo = self.fn
                self.avancar()
                return [], ErroCaractereInvalido(pos_erro, char_erro, nome_arquivo, 'CARACTERE INVÁLIDO')
            
        tokens.append(Token(TT_FDA))
        return tokens, None
    
    def criarNumero(self):
        numero_str = ''
        contador_de_pontos = 0

        while self.caractereAtual is not None and (self.caractereAtual.isdigit() or self.caractereAtual == '.'): 
            if self.caractereAtual == '.':
                if contador_de_pontos == 1:
                    break
                contador_de_pontos += 1
            numero_str += self.caractereAtual
            self.avancar()
        if contador_de_pontos == 0:
            return Token(TT_NUMERO, int(numero_str))
        return Token(TT_NUMERO, float(numero_str))
    
    def criarString(self):
        str = ''

        while self.caractereAtual is not None and self.caractereAtual.isalpha():
            str += self.caractereAtual
            self.avancar()
        return Token(TT_STRING, str)



def executar(fn, texto):
    lexer = Lexer(fn,texto)
    return lexer.crieToken()


        