"""
Modulo de otimizacao - Lote Economico de Compra (EOQ / modelo de Harris, 1913)

Funcao objetivo (custo total anual):
    C(Q) = D*S/Q + H*Q/2 + D*c

    Q = quantidade comprada por pedido (kg)  -> variavel de decisao
    D = demanda anual (kg/ano)
    S = custo fixo de cada pedido (R$/pedido) - frete, taxa de entrega
    H = custo de manter 1 kg em estoque por 1 ano (R$/kg/ano)
    c = preco de compra do kg (R$/kg)

Dominio: 0 < Q <= Qmax  (Qmax = capacidade do freezer)

Toda a parte de derivadas e feita com SymPy.
"""

import sympy as sp

# simbolos usados no modelo
Q = sp.symbols("Q", positive=True)
D, S, H, c = sp.symbols("D S H c", positive=True)

# funcao objetivo na forma simbolica (geral)
C_simbolica = D * S / Q + H * Q / 2 + D * c


def modelo_geral():
    """Devolve as expressoes gerais (com letras) para mostrar no front/relatorio."""
    d1 = sp.diff(C_simbolica, Q)
    d2 = sp.diff(C_simbolica, Q, 2)
    criticos = sp.solve(sp.Eq(d1, 0), Q)
    return {
        "funcao": str(C_simbolica),
        "funcao_latex": sp.latex(C_simbolica),
        "derivada1": str(d1),
        "derivada1_latex": sp.latex(d1),
        "derivada2": str(sp.simplify(d2)),
        "derivada2_latex": sp.latex(sp.simplify(d2)),
        "ponto_critico": str(criticos[0]),
        "ponto_critico_latex": sp.latex(criticos[0]),
    }


def validar_entrada(dados):
    """Confere se os dados de entrada fazem sentido. Lanca ValueError se nao."""
    obrigatorios = ["demanda", "custo_pedido", "custo_estoque", "preco"]
    for campo in obrigatorios:
        if campo not in dados or dados[campo] in (None, ""):
            raise ValueError(f"Campo obrigatorio faltando: {campo}")
        try:
            valor = float(dados[campo])
        except (TypeError, ValueError):
            raise ValueError(f"Campo '{campo}' precisa ser um numero")
        if valor <= 0:
            raise ValueError(f"Campo '{campo}' precisa ser maior que zero")

    for campo in ["capacidade", "lote_atual"]:
        if dados.get(campo) not in (None, ""):
            try:
                valor = float(dados[campo])
            except (TypeError, ValueError):
                raise ValueError(f"Campo '{campo}' precisa ser um numero")
            if valor <= 0:
                raise ValueError(f"Campo '{campo}' precisa ser maior que zero")


def custo_total(q, demanda, custo_pedido, custo_estoque, preco):
    """Calcula C(q) numericamente (usado na curva, comparacoes e testes)."""
    return demanda * custo_pedido / q + custo_estoque * q / 2 + demanda * preco


def resolver(demanda, custo_pedido, custo_estoque, preco, capacidade=None, lote_atual=None):
    """
    Resolve o problema de otimizacao para os dados do cliente.
    Retorna um dicionario com o ponto otimo e toda a justificativa.
    """
    valores = {D: demanda, S: custo_pedido, H: custo_estoque, c: preco}

    # 1) funcao com os numeros do cliente
    C_num = C_simbolica.subs(valores)

    # 2) derivadas com SymPy
    d1 = sp.diff(C_num, Q)
    d2 = sp.diff(C_num, Q, 2)

    # 3) ponto critico: C'(Q) = 0  (como Q e positivo, sobra so a raiz positiva)
    solucoes = sp.solve(sp.Eq(d1, 0), Q)
    q_critico = float(solucoes[0])

    # 4) teste da segunda derivada
    d2_no_ponto = float(d2.subs(Q, q_critico))
    if d2_no_ponto > 0:
        classificacao = "minimo local (C''(Q*) > 0, concavidade para cima)"
    elif d2_no_ponto < 0:
        classificacao = "maximo local (C''(Q*) < 0)"
    else:
        classificacao = "teste inconclusivo (C''(Q*) = 0)"

    # 5) teste da primeira derivada (sinal antes e depois do ponto)
    delta = q_critico * 0.05
    sinal_antes = float(d1.subs(Q, q_critico - delta))
    sinal_depois = float(d1.subs(Q, q_critico + delta))
    teste_primeira = {
        "q_antes": round(q_critico - delta, 2),
        "derivada_antes": round(sinal_antes, 4),
        "q_depois": round(q_critico + delta, 2),
        "derivada_depois": round(sinal_depois, 4),
        "conclusao": "C' muda de negativo para positivo -> minimo"
        if sinal_antes < 0 < sinal_depois
        else "nao houve troca de sinal (-) para (+)",
    }

    # 6) restricao de dominio (capacidade do freezer)
    #    Se Q* passar da capacidade, como C'(Q) < 0 para Q < Q*, a funcao
    #    e decrescente ate Qmax e o minimo no dominio fica na fronteira.
    na_fronteira = False
    q_otimo = q_critico
    if capacidade is not None and q_critico > capacidade:
        q_otimo = float(capacidade)
        na_fronteira = True

    custo_otimo = custo_total(q_otimo, demanda, custo_pedido, custo_estoque, preco)
    pedidos_ano = demanda / q_otimo
    dias_entre_pedidos = 365 / pedidos_ano

    # parte do custo que depende de Q (sem a compra D*c, que e constante)
    custo_variavel = custo_otimo - demanda * preco

    resultado = {
        "entrada": {
            "demanda": demanda,
            "custo_pedido": custo_pedido,
            "custo_estoque": custo_estoque,
            "preco": preco,
            "capacidade": capacidade,
            "lote_atual": lote_atual,
        },
        "funcao": str(C_num),
        "funcao_latex": sp.latex(C_num),
        "derivada1": str(d1),
        "derivada1_latex": sp.latex(d1),
        "derivada2": str(d2),
        "derivada2_latex": sp.latex(d2),
        "q_critico": round(q_critico, 2),
        "q_otimo": round(q_otimo, 2),
        "na_fronteira": na_fronteira,
        "segunda_derivada_no_ponto": round(d2_no_ponto, 6),
        "classificacao": classificacao,
        "teste_primeira_derivada": teste_primeira,
        "custo_total_otimo": round(custo_otimo, 2),
        "custo_variavel_otimo": round(custo_variavel, 2),
        "pedidos_por_ano": round(pedidos_ano, 2),
        "dias_entre_pedidos": round(dias_entre_pedidos, 1),
        "justificativa": montar_justificativa(q_critico, q_otimo, d2_no_ponto, na_fronteira, capacidade),
        "sensibilidade": analise_sensibilidade(demanda, custo_pedido, custo_estoque, preco, capacidade),
        "curva": gerar_curva(demanda, custo_pedido, custo_estoque, preco, q_otimo, capacidade),
        "verificacao_numerica": verificar_por_busca(demanda, custo_pedido, custo_estoque, preco, capacidade),
    }

    # comparacao com o que o cliente faz hoje
    if lote_atual is not None:
        custo_atual = custo_total(lote_atual, demanda, custo_pedido, custo_estoque, preco)
        economia = custo_atual - custo_otimo
        resultado["comparacao"] = {
            "lote_atual": lote_atual,
            "custo_atual": round(custo_atual, 2),
            "economia_anual": round(economia, 2),
            "economia_percentual_custo_variavel": round(
                100 * economia / (custo_atual - demanda * preco), 1
            ),
        }

    return resultado


def montar_justificativa(q_critico, q_otimo, d2_no_ponto, na_fronteira, capacidade):
    """Texto da secao 'Como a solucao foi escolhida'."""
    passos = [
        "1. Montamos o custo total anual C(Q) = D*S/Q + H*Q/2 + D*c.",
        "2. Derivamos: C'(Q) = -D*S/Q^2 + H/2 (o termo D*c some, pois nao depende de Q).",
        f"3. Igualando C'(Q) = 0 obtemos Q* = raiz(2*D*S/H) = {q_critico:.2f} kg.",
        f"4. Segunda derivada: C''(Q) = 2*D*S/Q^3. Em Q*, C'' = {d2_no_ponto:.6f} > 0, entao e ponto de MINIMO.",
        "5. Como C''(Q) > 0 para todo Q > 0, a funcao e convexa e esse minimo e GLOBAL no dominio Q > 0.",
    ]
    if na_fronteira:
        passos.append(
            f"6. Porem Q* = {q_critico:.2f} kg passa da capacidade do freezer ({capacidade:g} kg). "
            f"Como C'(Q) < 0 antes de Q*, o custo so diminui ate a capacidade, entao o melhor "
            f"lote possivel e Q = {q_otimo:.2f} kg (minimo na fronteira do dominio)."
        )
    else:
        if capacidade is not None:
            passos.append(f"6. Q* = {q_critico:.2f} kg cabe no freezer (capacidade {capacidade:g} kg), entao ele e a recomendacao.")
    return passos


def analise_sensibilidade(demanda, custo_pedido, custo_estoque, preco, capacidade):
    """Varia D, S e H em -20%, -10%, +10%, +20% e mostra o novo Q* e custo."""
    variacoes = [-0.2, -0.1, 0.1, 0.2]
    tabela = []
    base = {"demanda": demanda, "custo_pedido": custo_pedido, "custo_estoque": custo_estoque}
    for nome in base:
        for v in variacoes:
            p = dict(base)
            p[nome] = base[nome] * (1 + v)
            q = (2 * p["demanda"] * p["custo_pedido"] / p["custo_estoque"]) ** 0.5
            if capacidade is not None and q > capacidade:
                q = capacidade
            custo = custo_total(q, p["demanda"], p["custo_pedido"], p["custo_estoque"], preco)
            tabela.append({
                "parametro": nome,
                "variacao_percentual": int(v * 100),
                "q_otimo": round(q, 2),
                "custo_total": round(custo, 2),
            })
    return tabela


def gerar_curva(demanda, custo_pedido, custo_estoque, preco, q_otimo, capacidade, pontos=60):
    """Pontos (Q, C(Q)) para o grafico do front (so a parte variavel do custo)."""
    q_fim = q_otimo * 2.5
    if capacidade is not None:
        q_fim = max(q_fim, capacidade * 1.2)
    q_ini = q_otimo * 0.15
    passo = (q_fim - q_ini) / (pontos - 1)
    curva = []
    for i in range(pontos):
        q = q_ini + i * passo
        cv = custo_total(q, demanda, custo_pedido, custo_estoque, preco) - demanda * preco
        curva.append({"q": round(q, 2), "custo": round(cv, 2)})
    return curva


def verificar_por_busca(demanda, custo_pedido, custo_estoque, preco, capacidade):
    """
    Solucao de referencia: busca exaustiva de 1 em 1 kg.
    Serve para comparar com o resultado analitico do SymPy.
    """
    limite = int(capacidade) if capacidade is not None else int(10 * (2 * demanda * custo_pedido / custo_estoque) ** 0.5) + 1
    melhor_q = 1
    melhor_custo = custo_total(1, demanda, custo_pedido, custo_estoque, preco)
    for q in range(1, limite + 1):
        custo = custo_total(q, demanda, custo_pedido, custo_estoque, preco)
        if custo < melhor_custo:
            melhor_custo = custo
            melhor_q = q
    return {"q_busca": melhor_q, "custo_busca": round(melhor_custo, 2)}
