TT_NUMERO = 'NUMERO'
TT_STRING = 'STRING'
TT_MAIS = 'MAIS'
TT_MENOS = 'MENOS'
TT_MULT = 'MULT'
TT_DIV = 'DIV'
TT_APAREN = 'APAREN'
TT_FPAREN = 'FPAREN'
TT_EOF = 'EOF'

class Erro:
    def __init__(self, pos_inicio, pos_fim, fn, nome, detalhes):
        self.pos_inicio = pos_inicio
        self.pos_fim = pos_fim
        self.fn = fn
        self.nome = nome
        self.detalhes = detalhes

    def __repr__(self):
        resultado = ''
        resultado += f'Erro no arquivo: {self.fn}'
        resultado += f'{self.nome}: {self.detalhes}\n'
        resultado += f'Linha: {self.pos_inicio.linha}\n'
        resultado += f'Coluna: {self.pos_inicio.coluna}\n'
        resultado += string_com_marcacao(self.pos_inicio.texto, self.pos_inicio, self.pos_fim)

        return resultado

class ErroCaractereInvalido(Erro):
    def __init__(self, pos_inicio, pos_fim, fn, detalhes):
        super().__init__(pos_inicio, pos_fim, fn, 'Caractere inválido', detalhes)

    def to_string(self):
        return super().__repr__()

class ErroSintaxeInvalida(Erro):
    def __init__(self, pos_inicio, pos_fim, fn, detalhes):
        super().__init__(pos_inicio, pos_fim, fn, 'Sintaxe inválida', detalhes)

    def to_string(self):
        return super().__repr__()

class Posicao:
    def __init__(self, idx_geral, fn, linha, coluna, texto):
        self.idx_geral = idx_geral
        self.fn = fn
        self.linha = linha
        self.coluna = coluna
        self.texto = texto

    def avancar(self, caractere_atual = None):
        self.idx_geral+=1
        self.coluna+=1
        if(caractere_atual == '\n'):
            self.coluna=0
            self.linha+=1

    def copia(self):
        return Posicao(self.idx_geral, self.fn, self.linha, self.coluna, self.texto)


class Token:
    def __init__(self, tipo, valor = None, pos_inicio = None, pos_fim = None):
        self.tipo = tipo
        self.valor = valor
        self.pos_inicio = None
        self.pos_fim = None

        if pos_inicio:
            self.pos_inicio = pos_inicio.copia()
            self.pos_fim = pos_inicio.copia()
            self.pos_fim.avancar()

        if pos_fim:
            self.pos_fim = pos_fim.copia()
        

    def __repr__(self):
        if self.valor is not None:
            return f'{self.tipo}:{self.valor}'
        return f'{self.tipo}'
    
class Lexer:
    def __init__(self, fn, texto):
        self.fn = fn
        self.texto = texto
        self.pos = Posicao(-1,fn,0,-1,None)
        self.caractere_atual = None
        self.avancar()
        
    def avancar(self):
        self.pos.avancar(self.caractere_atual)

        if self.pos.idx_geral < len(self.texto):
            self.caractere_atual = self.texto[self.pos.idx_geral]
        else: self.caractere_atual = None
        
    def crieToken(self):
        tokens = []
        
        while self.caractere_atual != None:
            if self.caractere_atual.isspace():
                self.avancar()
            elif self.caractere_atual == '+':
                tokens.append(Token(TT_MAIS, pos_inicio = self.pos.copia()))
                self.avancar()
            elif self.caractere_atual == '-':
                tokens.append(Token(TT_MENOS, pos_inicio = self.pos.copia()))
                self.avancar()
            elif self.caractere_atual == '*':
                tokens.append(Token(TT_MULT, pos_inicio = self.pos.copia()))
                self.avancar()
            elif self.caractere_atual == '/':
                tokens.append(Token(TT_DIV, pos_inicio = self.pos.copia()))
                self.avancar()
            elif self.caractere_atual == '(':
                tokens.append(Token(TT_APAREN, pos_inicio = self.pos.copia()))
                self.avancar()
            elif self.caractere_atual == ')':
                tokens.append(Token(TT_FPAREN, pos_inicio = self.pos.copia()))
                self.avancar()
            elif self.caractere_atual.isdigit():
                tokens.append(self.criarNumero())
            elif self.caractere_atual.isalpha():
                tokens.append(self.criarString())
            else:
                pos_erro = self.pos.copia()
                char_erro = self.caractere_atual
                nome_arquivo = self.fn
                self.avancar()
                return [], ErroCaractereInvalido(pos_erro, pos_erro, char_erro, nome_arquivo, 'CARACTERE INVÁLIDO')
            
        tokens.append(Token(TT_EOF, pos_inicio = self.pos.copia()))
        return tokens, None
    
    def criarNumero(self):
        numero_str = ''
        contador_de_pontos = 0
        pos_inicio = self.pos.copia()

        while self.caractere_atual is not None and (self.caractere_atual.isdigit() or self.caractere_atual == '.'): 
            if self.caractere_atual == '.':
                if contador_de_pontos == 1:
                    break
                contador_de_pontos += 1
            numero_str += self.caractere_atual
            self.avancar()
        if contador_de_pontos == 0:
            return Token(TT_NUMERO, int(numero_str), pos_inicio, self.pos.copia())
        return Token(TT_NUMERO, float(numero_str), pos_inicio, self.pos.copia())
    
    def criarString(self):
        str = ''

        while self.caractere_atual is not None and self.caractere_atual.isalpha():
            str += self.caractere_atual
            self.avancar()
        return Token(TT_STRING, str)


class NoNumero:
    def __init__(self, token):
        self.token = token
        self.pos_inicio = token.pos_inicio
        self.pos_fim = token.pos_fim

    def __repr__(self):
        return f'{self.token}'


class NoOperadorBinario:
    def __init__(self, filho_esquerda, token, filho_direita):
        self.filho_esquerda = filho_esquerda
        self.token = token
        self.filho_direita = filho_direita
        self.pos_inicio = token.pos_inicio
        self.pos_fim = token.pos_fim

    def __repr__(self):
        return f'({self.filho_esquerda}, {self.token}, {self.filho_direita})'

class NoOperadorUnario:
    def __init__(self, token, filho):
        self.filho = filho
        self.token = token
        self.pos_inicio = token.pos_inicio
        self.pos_fim = token.pos_fim

    def __repr__(self):
        return f'( {self.token}, {self.filho})'


class ResultadoParse:
    def __init__(self):
        self.erro = None
        self.no = None

    def registrar(self, resultado):
        if resultado.erro:
            self.erro = resultado.erro
        return resultado.no

    def sucesso(self, no):
        self.no = no
        return self

    def falha(self, erro):
        self.erro = erro
        return self


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.token_idx = -1
        self.avancar()

    def avancar(self):
        self.token_idx += 1
        if self.token_idx < len(self.tokens):
            self.token_atual = self.tokens[self.token_idx]
        return self.token_atual

    def parse(self):
        resultado = self.expr()
        if not resultado.erro and self.token_atual.tipo != TT_EOF:
            return resultado.falha(ErroSintaxeInvalida(self.token_atual.pos_inicio, self.token_atual.pos_fim,
                                                        self.token_atual.pos_inicio.fn, "Esperado um operador"))
        return resultado

    def expr(self):
        return self.op_bin(self.term, (TT_MAIS, TT_MENOS))

    def term(self):
        return self.op_bin(self.factor, (TT_MULT, TT_DIV))

    def factor(self):
        resultado = ResultadoParse()
        token = self.token_atual

        if token.tipo in (TT_MAIS, TT_MENOS):
            self.avancar()
            factor = resultado.registrar(self.factor())
            if resultado.erro: 
                return resultado
            return resultado.sucesso(NoOperadorUnario(token, factor))

        elif token.tipo == TT_NUMERO:
            self.avancar()
            return resultado.sucesso(NoNumero(token))

        elif token.tipo == TT_APAREN:
            self.avancar()
            expr = resultado.register(self.expr)
            if resultado.erro:
                return resultado
            if self.token_atual.tipo == TT_FPAREN:
                self.avancar()
                return resultado.sucesso(expr)
            return resultado.falha(ErroSintaxeInvalida(self.token_atual.pos_inicio, self.token_atual.pos_fim,
                                                       self.token_atual.pos_inicio.fn, "Esperado ')'"))  

        return resultado.falha(ErroSintaxeInvalida(self.token_atual.pos_inicio, self.token_atual.pos_fim,
                                                       self.token_atual.pos_inicio.fn, "Esperado número, '+', '-' ou '('"))

    def op_bin(self, funcao_operandos, operadores):
        resultado = ResultadoParse()
        esquerda = resultado.registrar(funcao_operandos())
        if resultado.erro:
            resultado

        while self.token_atual.tipo in operadores:
            token_operacao = self.token_atual
            self.avancar()
            direita = resultado.registrar(funcao_operandos())
            if resultado.erro:
                return resultado
            esquerda = NoOperadorBinario(esquerda, token_operacao, direita)

        return resultado.sucesso(esquerda)


        

def executar(fn, texto):
    lexer = Lexer(fn, texto)
    tokens, erro = lexer.crieToken()
    if erro:
        return None, erro

    parser = Parser(tokens)
    arvore_sintatica = parser.parse()
    return arvore_sintatica.no, arvore_sintatica.erro

        

def string_com_marcacao(texto, pos_inicio, pos_fim):
    linha = texto.split('\n')[pos_inicio.linha]
    coluna_inicio = pos_inicio.coluna
    if pos_fim.linha == pos_inicio.linha:
        coluna_fim = pos_fim.coluna
    else:
        coluna_fim = len(linha)
    marcacao = '^' * max(coluna_fim - coluna_inicio, 1)
    return linha + '\n' + ' ' * coluna_inicio + marcacao