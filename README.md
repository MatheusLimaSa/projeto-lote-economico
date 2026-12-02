# Lote Certo — Lote Econômico de Compra com SymPy

Projeto do 2º Bimestre da disciplina **Resolução Diferencial de Problemas** (Ciência da Computação — CESUPA).

> Equipe: Matheus Lima e Bernardo Lopes · Professor: Pedro Girotto

## 1. Descrição

O **Lote Certo** é um sistema full stack que ajuda pequenos comércios a decidir **quantos quilos comprar em cada pedido** de um insumo (no nosso caso, polpa de açaí congelada), de forma a **minimizar o custo total anual** de frete + armazenagem.

O problema vem do clássico **modelo do Lote Econômico de Compra (EOQ)**, proposto por Harris (1913) e até hoje usado e estendido em pesquisas de gestão de estoques (Erlenkotter, 1990; Andriolo et al., 2014).

**Persona:** Dona Raimunda, dona da “Açaí da Raimunda”, em Belém (PA). Ela compra 150 kg de polpa toda semana e paga frete em cada pedido. Quer saber se vale a pena comprar mais de uma vez só, sem estourar o freezer.

### Modelo matemático

| Símbolo | Significado | Unidade |
|---|---|---|
| **Q** | quantidade por pedido (**variável de decisão**) | kg |
| D | demanda anual | kg/ano |
| S | custo fixo por pedido (frete, taxa) | R$/pedido |
| H | custo de manter 1 kg em estoque por 1 ano | R$/(kg·ano) |
| c | preço do kg | R$/kg |
| Qmax | capacidade do freezer | kg |

Função objetivo (custo total anual):

```
C(Q) = D·S/Q + H·Q/2 + D·c          domínio: 0 < Q ≤ Qmax
C'(Q) = −D·S/Q² + H/2
C''(Q) = 2·D·S/Q³  (> 0 para todo Q > 0 → função convexa)
C'(Q) = 0  →  Q* = √(2·D·S/H)
```

Se `Q* > Qmax`, como `C'(Q) < 0` para `Q < Q*`, o mínimo dentro do domínio é na fronteira, `Q = Qmax`.

## 2. Requisitos

- Python 3.10 ou superior
- Navegador (Chrome, Firefox, Edge…)
- Bibliotecas em `requirements.txt`: Flask, SymPy, pytest, matplotlib

Não precisa de Node, nem de internet para rodar (o Chart.js já está na pasta `frontend/`).

## 3. Instalação e execução

```bash
git clone https://github.com/SEU_USUARIO/lote-certo.git
cd lote-certo
python -m venv venv
# Windows: venv\Scripts\activate    |    Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
```

Rodar o servidor:

```bash
cd backend
python app.py
```

Abra **http://127.0.0.1:5000** no navegador.

Rodar os testes automáticos (na raiz do projeto):

```bash
pytest -v
```

## 4. Exemplos de uso

### Pelo site
1. Preencha os dados do negócio (já vem com os dados da Dona Raimunda).
2. Clique em **Calcular melhor lote**.
3. Veja a recomendação, o gráfico, a seção **“Como a solução foi escolhida”** (derivadas, testes de 1ª e 2ª derivada, conferência numérica) e a tabela de sensibilidade.
4. O cálculo fica salvo no **Histórico**, de onde pode ser reaberto, apagado ou exportado.

![Tela do sistema](relatorio/figuras/tela_sistema.png)

### Pela API (curl)

```bash
curl -X POST http://127.0.0.1:5000/api/calcular -H "Content-Type: application/json" -d '{"cliente":"Açaí da Raimunda","demanda":7800,"custo_pedido":120,"custo_estoque":6,"preco":18,"capacidade":600,"lote_atual":150}'
```

Resposta (resumida):

```json
{
  "q_otimo": 558.57,
  "pedidos_por_ano": 13.96,
  "dias_entre_pedidos": 26.1,
  "custo_total_otimo": 143751.42,
  "segunda_derivada_no_ponto": 0.010742,
  "classificacao": "minimo local (C''(Q*) > 0, concavidade para cima)",
  "comparacao": { "custo_atual": 147090.0, "economia_anual": 3338.58 },
  "justificativa": ["1. Montamos o custo total anual ...", "..."]
}
```

| Método | Rota | O que faz |
|---|---|---|
| GET | `/api/modelo` | fórmulas gerais simbólicas (SymPy) |
| POST | `/api/calcular` | calcula, salva e devolve a solução |
| GET | `/api/historico` | lista cálculos salvos |
| GET | `/api/historico/<id>` | detalhe completo de um cálculo |
| DELETE | `/api/historico/<id>` | apaga um cálculo |
| GET | `/api/exportar` | baixa o histórico em CSV |
| POST | `/api/importar` | envia CSV com vários cenários (campo `arquivo`) |

Erros de entrada retornam **HTTP 400** com `{"erro": "mensagem"}`; id inexistente retorna **404**. Tudo é registrado em `logs/app.log`.

## 5. Como reproduzir os experimentos com SymPy

```bash
python experimentos.py
```

O script:
1. mostra a função objetivo, as derivadas e o ponto crítico **na forma simbólica** (SymPy);
2. resolve os 5 cenários de `dados/cenarios.csv`;
3. compara cada resultado com uma **busca exaustiva** (testa Q de 1 em 1 kg) — a solução de referência;
4. salva a tabela em `relatorio/resultados.csv` e os gráficos em `relatorio/figuras/`.

Para testar direto no Python:

```python
import sympy as sp
Q, D, S, H, c = sp.symbols("Q D S H c", positive=True)
C = D*S/Q + H*Q/2 + D*c
dC = sp.diff(C, Q)              # -D*S/Q**2 + H/2
sp.solve(sp.Eq(dC, 0), Q)       # [sqrt(2)*sqrt(D)*sqrt(S)/sqrt(H)]
sp.diff(C, Q, 2)                # 2*D*S/Q**3
```

## 6. Como importar / exportar os dados

- **Exportar:** botão **Exportar CSV** no site, ou `GET /api/exportar`. Gera `historico_lote_certo.csv`.
- **Importar:** botão **Importar CSV** no site, ou:

```bash
curl -F "arquivo=@dados/cenarios.csv" http://127.0.0.1:5000/api/importar
```

O CSV de importação precisa deste cabeçalho (capacidade e lote_atual podem ficar vazios):

```
cliente,demanda,custo_pedido,custo_estoque,preco,capacidade,lote_atual
```

Linhas com erro não travam a importação: elas voltam na lista `erros` com o número da linha (teste com `dados/exemplo_com_erro.csv`).

## 7. Estrutura do banco e dos arquivos

Banco SQLite em `dados/banco.db` (criado sozinho ao iniciar o servidor). Tabela `calculos`:

| Coluna | Tipo | Descrição |
|---|---|---|
| id | INTEGER PK | identificador |
| data_hora | TEXT | quando foi calculado |
| cliente | TEXT | nome do cliente |
| demanda, custo_pedido, custo_estoque, preco | REAL | entradas D, S, H, c |
| capacidade, lote_atual | REAL (pode ser nulo) | Qmax e lote usado hoje |
| q_otimo | REAL | lote recomendado |
| custo_total | REAL | C(Q*) |
| na_fronteira | INTEGER (0/1) | 1 se o ótimo ficou na capacidade |
| resultado_json | TEXT | resposta completa (derivadas, sensibilidade, curva…) |

```
lote-certo/
├── backend/
│   ├── app.py            # API Flask (rotas, logs, erros)
│   ├── otimizacao.py     # modelo matemático com SymPy
│   └── banco.py          # persistência SQLite
├── frontend/
│   ├── index.html        # tela
│   ├── script.js         # chamadas à API e gráfico
│   ├── style.css
│   └── chart.umd.min.js  # Chart.js 4.4.1 (MIT)
├── dados/
│   ├── cenarios.csv          # cenários de teste
│   └── exemplo_com_erro.csv  # para testar a validação
├── tests/                # pytest (modelo + API)
├── relatorio/            # relatório (md/pdf), figuras e resultados
├── slides/               # apresentação
├── logs/                 # app.log
├── experimentos.py
├── requirements.txt
└── LICENSE
```

## 8. Licença

Distribuído sob a licença **MIT** — veja [LICENSE](LICENSE).

## Referências

- HARRIS, F. W. How many parts to make at once. *Factory, The Magazine of Management*, v. 10, n. 2, p. 135–136, 1913. Reimpresso em *Operations Research*, v. 38, n. 6, p. 947–950, 1990.
- ERLENKOTTER, D. Ford Whitman Harris and the economic order quantity model. *Operations Research*, v. 38, n. 6, p. 937–946, 1990.
- ANDRIOLO, A. et al. A century of evolution from Harris's basic lot size model: survey and research agenda. *International Journal of Production Economics*, v. 155, p. 16–38, 2014.
- MEURER, A. et al. SymPy: symbolic computing in Python. *PeerJ Computer Science*, 3:e103, 2017.
