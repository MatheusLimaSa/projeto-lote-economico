---
title: "Lote Certo: otimização do lote de compra de polpa de açaí com derivadas e SymPy"
subtitle: "Projeto 2º Bimestre — Resolução Diferencial de Problemas"
author: "Matheus Lima e Bernardo Lopes — Ciência da Computação, CESUPA — Prof. Pedro Girotto"
date: "Dezembro de 2026"
lang: pt-BR
---

# 1. Introdução e contexto

Pequenos comércios de alimentos compram insumos com frequência e, muitas vezes, decidem a quantidade de cada pedido "no olho". Comprar pouco de cada vez obriga a pagar frete muitas vezes; comprar muito de uma vez enche o estoque, prende dinheiro parado e gasta mais energia e espaço de freezer. Existe, portanto, uma **quantidade ideal por pedido** que equilibra esses dois custos — um problema clássico de otimização com uma variável, que pode ser resolvido com as ferramentas de derivada vistas na disciplina.

O objetivo deste projeto foi: (i) modelar esse problema com uma função objetivo e um domínio; (ii) usar a primeira e a segunda derivadas para achar e classificar o ponto ótimo; (iii) testar a solução com dados realísticos e com uma solução de referência; (iv) construir um sistema full stack (**Lote Certo**) que recebe os dados do cliente e recomenda a melhor decisão, explicando matematicamente o porquê.

## 1.1 Problema na literatura científica (PBL)

O problema escolhido é o **Lote Econômico de Compra** (*Economic Order Quantity*, EOQ). O modelo foi publicado por **Harris (1913)** no artigo *"How many parts to make at once"*, em que o autor mostra que o custo total de um lote é a soma de um custo que cai com o tamanho do lote (custo de preparação/pedido, dividido por mais unidades) e de um custo que cresce com ele (custo de manter estoque), e que o mínimo ocorre quando esses dois custos são iguais. **Erlenkotter (1990)** reconstitui a história desse artigo e mostra como a fórmula da raiz quadrada se tornou base de toda a teoria de estoques. Já **Andriolo et al. (2014)** fazem uma revisão de cem anos de pesquisa a partir do modelo de Harris, mostrando que ele continua sendo o ponto de partida de extensões modernas (descontos por quantidade, itens perecíveis, restrições de capacidade, sustentabilidade).

**Recorte do projeto:** usamos o modelo básico de Harris, com **um único item** (polpa de açaí congelada), **demanda constante** e **uma restrição de capacidade** de armazenagem (o freezer), que é uma das extensões citadas na revisão de Andriolo et al. (2014). Esse recorte é simples o suficiente para ser resolvido de forma analítica com derivadas, mas ainda é útil para um negócio real.

# 2. Persona e sua dor

**Raimunda Ferreira, 52 anos**, é dona da **"Açaí da Raimunda"**, um ponto de venda de açaí no bairro do Guamá, em Belém (PA).

- **O que ela faz hoje:** compra **150 kg de polpa congelada toda semana** de um distribuidor. Cada pedido tem frete e taxa de entrega de cerca de **R$ 120**, não importa a quantidade.
- **A dor:** "Todo mês eu pago frete quatro, cinco vezes. Mas se eu compro muito, o freezer fica lotado, a conta de luz sobe e tenho medo de perder produto." Ela não sabe se o jeito atual é bom ou ruim, nem quanto está perdendo.
- **Restrição:** o freezer horizontal dela comporta no máximo **600 kg** de polpa.
- **Métricas de sucesso:** (1) reduzir o gasto anual com frete + armazenagem; (2) ter uma regra simples do tipo "compre X kg a cada Y dias"; (3) nunca passar da capacidade do freezer.
- **Impacto esperado do sistema:** uma recomendação clara, com o valor da economia em reais por ano e uma explicação que ela (ou o contador dela) consiga conferir.

# 3. Modelagem matemática

## 3.1 Variável de decisão e parâmetros

| Símbolo | Significado | Valor da persona |
|---|---|---|
| $Q$ | **quantidade comprada por pedido (kg) — variável de decisão** | ? |
| $D$ | demanda anual de polpa | 7 800 kg/ano (150 kg × 52 semanas) |
| $S$ | custo fixo de cada pedido (frete + taxa + tempo) | R\$ 120/pedido |
| $H$ | custo de manter 1 kg em estoque por 1 ano | R\$ 6,00/(kg·ano) |
| $c$ | preço de compra do kg | R\$ 18,00/kg |
| $Q_{max}$ | capacidade do freezer | 600 kg |

O valor de $H$ foi estimado somando: custo de oportunidade do dinheiro parado (≈ 15% ao ano × R\$ 18 ≈ R\$ 2,70), energia extra do freezer e uma margem para perdas (descongelamento, embalagem danificada), chegando a cerca de R\$ 6,00 por kg por ano.

## 3.2 Função objetivo

Em um ano são feitos $D/Q$ pedidos, cada um custando $S$. Como o estoque cai de $Q$ até 0 de forma linear e é reposto, o estoque médio é $Q/2$, que custa $H$ por kg ao ano. Somando o valor das compras, o **custo total anual** é:

$$C(Q) = \underbrace{\frac{D\,S}{Q}}_{\text{pedidos}} + \underbrace{\frac{H\,Q}{2}}_{\text{estoque}} + \underbrace{D\,c}_{\text{compras}}$$

Com os dados da persona: $C(Q) = \dfrac{936\,000}{Q} + 3Q + 140\,400$.

## 3.3 Domínio e restrições

- $Q > 0$ (não existe pedido de 0 kg e a função não está definida em $Q = 0$);
- $Q \le Q_{max} = 600$ kg (capacidade do freezer).

Domínio: $\mathcal{D} = (0,\; Q_{max}]$.

## 3.4 Hipóteses

1. A demanda é constante ao longo do ano (≈ 150 kg por semana).
2. A reposição é imediata (o distribuidor entrega no dia; não há falta de produto).
3. O preço $c$ não depende da quantidade (sem desconto por volume).
4. Os custos $S$ e $H$ são constantes.
5. A polpa congelada tem validade bem maior do que o intervalo entre pedidos.

## 3.5 Derivadas e pontos críticos

Todas as derivadas foram calculadas com o **SymPy** (arquivo `backend/otimizacao.py`):

$$C'(Q) = -\frac{D\,S}{Q^2} + \frac{H}{2}$$

O termo $D\,c$ é constante e some na derivada — ou seja, o **preço não muda a quantidade ótima**, só o custo total. Igualando a zero:

$$C'(Q) = 0 \;\Rightarrow\; \frac{H}{2} = \frac{D\,S}{Q^2} \;\Rightarrow\; Q^{*} = \sqrt{\frac{2\,D\,S}{H}}$$

(A raiz negativa é descartada porque está fora do domínio.) Para a persona:

$$Q^{*} = \sqrt{\frac{2 \cdot 7800 \cdot 120}{6}} = \sqrt{312\,000} \approx 558{,}57 \text{ kg}$$

Note que no ponto ótimo $\dfrac{DS}{Q^*} = \dfrac{HQ^*}{2}$: o custo anual de pedidos fica igual ao custo de estoque (R\$ 1 675,71 cada), exatamente como Harris descreveu.

## 3.6 Teste da segunda derivada

$$C''(Q) = \frac{2\,D\,S}{Q^3}$$

Como $D, S > 0$ e $Q > 0$, temos $C''(Q) > 0$ **para todo $Q$ do domínio**. No ponto crítico: $C''(558{,}57) = \dfrac{1\,872\,000}{558{,}57^3} \approx 0{,}01074 > 0$. Logo, $Q^*$ é um **ponto de mínimo**. Além disso, como $C$ é convexa em todo o domínio, esse mínimo local é também o **mínimo global**.

## 3.7 Teste da primeira derivada

O sistema avalia $C'$ a 5% de cada lado do ponto crítico:

| $Q$ | $C'(Q)$ | Sinal | Comportamento de $C$ |
|---|---|---|---|
| 530,64 | −0,3241 | − | decrescente |
| 558,57 | 0 | 0 | ponto crítico |
| 586,50 | +0,2789 | + | crescente |

A derivada troca de sinal de **negativo para positivo**, confirmando o mínimo.

## 3.8 Restrição de capacidade (mínimo na fronteira)

Se $Q^* > Q_{max}$, o ponto crítico fica fora do domínio. Como $C'(Q) < 0$ para todo $Q < Q^*$, a função é **decrescente** em todo o intervalo $(0, Q_{max}]$, e o menor valor fica no extremo direito: $Q_{ótimo} = Q_{max}$. Esse caso aparece no cenário do freezer antigo de 400 kg (gráfico da Seção 5.2). Resumindo a regra implementada:

$$Q_{ótimo} = \min\left(\sqrt{\frac{2DS}{H}},\; Q_{max}\right)$$

# 4. Arquitetura do sistema

- **Front end:** HTML, CSS e JavaScript puro, com gráfico em Chart.js. Tem formulário, cartões com a recomendação, gráfico da função custo, a seção **"Como a solução foi escolhida"** (função, derivadas, testes, conferência numérica e passo a passo), tabela de sensibilidade e histórico com exportar/importar CSV.
- **Back end:** API REST em **Flask** (Python). O módulo `otimizacao.py` usa **SymPy** para montar $C(Q)$, derivar, resolver $C'(Q)=0$ e aplicar os testes.
- **Persistência:** **SQLite** (`dados/banco.db`), tabela `calculos` com as entradas, o resultado principal e o JSON completo da resposta, permitindo reabrir qualquer cálculo antigo.
- **Tratamento de erros:** validação de campos (obrigatórios, numéricos e positivos) com resposta HTTP 400 e mensagem clara; 404 para registro inexistente; handler geral para erro 500. Na importação de CSV, as linhas com erro são listadas sem interromper as outras.
- **Logs:** arquivo `logs/app.log` com cada cálculo salvo, entradas inválidas, importações, exportações e erros.

![Tela do sistema Lote Certo com o cálculo da persona.](figuras/tela_sistema.png){width=55%}

# 5. Resultados

## 5.1 Caso da persona

| Indicador | Hoje (150 kg/semana) | Recomendado |
|---|---|---|
| Lote por pedido | 150 kg | **558,57 kg** (≈ 560 kg) |
| Pedidos por ano | 52 | **13,96** |
| Intervalo entre pedidos | 7 dias | **≈ 26 dias** |
| Custo de pedidos ($DS/Q$) | R\$ 6 240,00 | R\$ 1 675,71 |
| Custo de estoque ($HQ/2$) | R\$ 450,00 | R\$ 1 675,71 |
| Custo total $C(Q)$ | R\$ 147 090,00 | **R\$ 143 751,42** |
| **Economia anual** | — | **R\$ 3 338,58** |

A economia corresponde a **49,9%** do custo de frete + estoque (a parte do custo que depende da decisão). Em linguagem da persona: **"compre cerca de 560 kg a cada 26 dias"**, que cabe no freezer de 600 kg.

![Custo anual em função do lote: a curva de custo de pedidos cai, a de estoque sobe, e o mínimo fica onde elas se cruzam.](figuras/curva_custo.png){width=80%}

Um ponto importante para a prática: a curva é bem "achatada" perto do mínimo. Comprar 500 kg, por exemplo, custa R\$ 3 372 por ano em frete + estoque, só 0,6% a mais que o ótimo. Então a Dona Raimunda pode arredondar a recomendação (ex.: 50 caixas de 10 kg = 500 kg, ou 56 caixas) sem perder quase nada.

## 5.2 Validação com outros cenários e solução de referência

Para validar, rodamos cinco cenários realísticos (`dados/cenarios.csv`, script `experimentos.py`) e comparamos a solução analítica do SymPy com uma **solução de referência por busca exaustiva** (testar todos os valores inteiros de $Q$ de 1 kg até o limite e pegar o de menor custo).

| Cenário | $Q^*$ sem restrição | $Q_{max}$ | $Q$ ótimo (SymPy) | Busca exaustiva | Economia/ano |
|---|---|---|---|---|---|
| Açaí da Raimunda (freezer 600 kg) | 558,57 | 600 | 558,57 | 559 | R\$ 3 338,58 |
| Açaí da Raimunda (freezer 400 kg) | 558,57 | 400 | **400 (fronteira)** | 400 | R\$ 3 150,00 |
| Ponto de açaí pequeno | 219,09 | 300 | 219,09 | 219 | R\$ 1 858,42 |
| Lanchonete — polpa de cupuaçu | 195,96 | 150 | **150 (fronteira)** | 150 | R\$ 1 030,00 |
| Sorveteria — base de açaí | 817,66 | 1 000 | 817,66 | 818 | R\$ 3 126,36 |

Em todos os casos a busca exaustiva encontrou o mesmo ótimo (diferença menor que 1 kg, que é o passo da busca), e o custo bate até a segunda casa decimal. Isso confirma que a derivação e o tratamento da fronteira estão corretos. Esses testes também estão automatizados no `pytest` (21 testes passando).

![Cenário com freezer de 400 kg: o ponto crítico (558,57 kg) está fora do domínio, então o ótimo fica na fronteira Q = 400 kg.](figuras/fronteira.png){width=78%}

## 5.3 Análise de sensibilidade

O sistema varia $D$, $S$ e $H$ em ±10% e ±20%. Como $Q^* = \sqrt{2DS/H}$, o lote ótimo cresce com a raiz da demanda e do frete e diminui com a raiz do custo de estoque. Assim, um erro de 20% em um parâmetro muda $Q^*$ em apenas cerca de 9–12% — o modelo é **robusto** a erros de estimativa. Com demanda 20% maior, o ótimo (611,9 kg) passaria do freezer e a recomendação vira 600 kg.

![Sensibilidade do lote ótimo à variação dos parâmetros.](figuras/sensibilidade.png){width=72%}

## 5.4 Interpretação

O resultado mostra que a prática atual (comprar toda semana) está muito à esquerda do ótimo: a Dona Raimunda paga frete demais e quase não usa o freezer. A matemática confirma a intuição de Harris: o melhor lote é aquele em que o gasto anual com pedidos e com estoque se igualam. A seção "Como a solução foi escolhida" no sistema mostra cada passo dessa justificativa para o usuário.

# 6. Limitações e trabalhos futuros

**Limitações**

- **Dados:** os valores de $D$, $S$, $H$ e $c$ são **realísticos, mas estimados** (faixas de preço de polpa e frete na região). Uma validação mais forte exige coletar notas fiscais e contas de energia de um negócio real durante alguns meses.
- **Demanda constante:** a venda de açaí varia (safra/entressafra, fim de semana). O modelo usa a média.
- **Sem desconto por quantidade:** distribuidores às vezes dão preço menor para pedidos grandes, o que muda o problema (a função passa a ser definida por partes).
- **Perecibilidade simplificada:** a perda está embutida em $H$ de forma aproximada.
- **Estimativa de H:** é o parâmetro mais difícil de medir; por isso incluímos a análise de sensibilidade.

**Trabalhos futuros**

1. Incluir desconto por quantidade (preço por faixas) e comparar os mínimos de cada faixa.
2. Modelo com demanda sazonal (calcular um lote para a safra e outro para a entressafra).
3. Vários produtos dividindo o mesmo freezer (otimização com várias variáveis e multiplicadores de Lagrange).
4. Estoque de segurança para atrasos na entrega.
5. Coletar dados reais de vendas e integrar com a planilha do caixa do cliente.

# 7. Conclusão

O projeto mostrou que um problema real de um pequeno negócio pode ser modelado por uma função de uma variável e resolvido com os critérios da primeira e segunda derivadas. O SymPy permitiu derivar e resolver a equação de forma simbólica e confiável, e a busca exaustiva confirmou os resultados. O sistema Lote Certo transforma essa matemática em uma recomendação simples — **"compre cerca de 560 kg a cada 26 dias"** — com economia estimada de **R\$ 3,3 mil por ano** para a persona, e explica ao usuário como a solução foi escolhida.

# Referências

ANDRIOLO, A.; BATTINI, D.; GRUBBSTRÖM, R. W.; PERSONA, A.; SGARBOSSA, F. A century of evolution from Harris's basic lot size model: survey and research agenda. *International Journal of Production Economics*, v. 155, p. 16–38, 2014.

ERLENKOTTER, D. Ford Whitman Harris and the economic order quantity model. *Operations Research*, v. 38, n. 6, p. 937–946, 1990.

HARRIS, F. W. How many parts to make at once. *Factory, The Magazine of Management*, v. 10, n. 2, p. 135–136, 1913. Reimpresso em: *Operations Research*, v. 38, n. 6, p. 947–950, 1990.

MEURER, A. et al. SymPy: symbolic computing in Python. *PeerJ Computer Science*, v. 3, e103, 2017.

STEWART, J. *Cálculo*. v. 1. 8. ed. São Paulo: Cengage Learning, 2017.
