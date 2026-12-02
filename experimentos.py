"""
Reproduz os experimentos do relatorio:
  - le dados/cenarios.csv
  - resolve cada cenario com SymPy (backend/otimizacao.py)
  - compara com a busca exaustiva (solucao de referencia)
  - salva tabela em relatorio/resultados.csv e graficos em relatorio/figuras/

Rodar:  python experimentos.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
import otimizacao  # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_FIG = os.path.join(PASTA, "relatorio", "figuras")
os.makedirs(PASTA_FIG, exist_ok=True)


def num(v):
    return float(v) if v not in (None, "") else None


def main():
    print("Modelo geral (SymPy):")
    m = otimizacao.modelo_geral()
    print("  C(Q)   =", m["funcao"])
    print("  C'(Q)  =", m["derivada1"])
    print("  C''(Q) =", m["derivada2"])
    print("  Q*     =", m["ponto_critico"])
    print()

    linhas = []
    with open(os.path.join(PASTA, "dados", "cenarios.csv"), encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            r = otimizacao.resolver(
                num(linha["demanda"]), num(linha["custo_pedido"]), num(linha["custo_estoque"]),
                num(linha["preco"]), num(linha["capacidade"]), num(linha["lote_atual"]),
            )
            linhas.append({
                "cliente": linha["cliente"],
                "q_critico": r["q_critico"],
                "q_otimo": r["q_otimo"],
                "fronteira": "sim" if r["na_fronteira"] else "nao",
                "c2_no_ponto": r["segunda_derivada_no_ponto"],
                "q_busca": r["verificacao_numerica"]["q_busca"],
                "custo_otimo": r["custo_total_otimo"],
                "custo_atual": r["comparacao"]["custo_atual"],
                "economia": r["comparacao"]["economia_anual"],
                "pedidos_ano": r["pedidos_por_ano"],
            })
            if linha["cliente"].startswith("Açaí da Raimunda (freezer 600"):
                grafico_principal(r)
                grafico_sensibilidade(r)
            if "400" in linha["cliente"]:
                grafico_fronteira(r)

    print(f"{'Cenario':45s} {'Q*crit':>8s} {'Q*':>8s} {'busca':>6s} {'C(Q*)':>11s} {'C(atual)':>11s} {'economia':>9s}")
    for l in linhas:
        print(f"{l['cliente'][:45]:45s} {l['q_critico']:8.2f} {l['q_otimo']:8.2f} {l['q_busca']:6d} "
              f"{l['custo_otimo']:11.2f} {l['custo_atual']:11.2f} {l['economia']:9.2f}")

    with open(os.path.join(PASTA, "relatorio", "resultados.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        w.writeheader()
        w.writerows(linhas)
    print("\nTabela salva em relatorio/resultados.csv e figuras em relatorio/figuras/")


def grafico_principal(r):
    qs = [p["q"] for p in r["curva"]]
    e = r["entrada"]
    custo_var = [p["custo"] for p in r["curva"]]
    pedido = [e["demanda"] * e["custo_pedido"] / q for q in qs]
    estoque = [e["custo_estoque"] * q / 2 for q in qs]

    plt.figure(figsize=(7, 4))
    plt.plot(qs, custo_var, label="Custo total variável C(Q) − D·c", linewidth=2)
    plt.plot(qs, pedido, "--", label="Custo de pedidos D·S/Q")
    plt.plot(qs, estoque, "--", label="Custo de estoque H·Q/2")
    plt.scatter([r["q_otimo"]], [r["custo_variavel_otimo"]], color="green", zorder=5, label=f"Q* = {r['q_otimo']} kg")
    lote = r["comparacao"]["lote_atual"]
    plt.scatter([lote], [r["comparacao"]["custo_atual"] - e["demanda"] * e["preco"]], color="red", zorder=5,
                label=f"Lote atual = {lote:.0f} kg")
    plt.axvline(e["capacidade"], color="orange", linestyle=":", label="Capacidade do freezer")
    plt.ylim(0, 10000)
    plt.xlabel("Q (kg por pedido)")
    plt.ylabel("R$ por ano")
    plt.title("Açaí da Raimunda — custo anual em função do lote")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(PASTA_FIG, "curva_custo.png"), dpi=150)
    plt.close()


def grafico_fronteira(r):
    qs = [p["q"] for p in r["curva"]]
    plt.figure(figsize=(7, 3.6))
    plt.plot(qs, [p["custo"] for p in r["curva"]], linewidth=2, label="C(Q) − D·c")
    cap = r["entrada"]["capacidade"]
    plt.axvspan(cap, max(qs), color="gray", alpha=0.2, label="Fora do domínio (Q > Qmax)")
    plt.scatter([r["q_critico"]], [otimizacao.custo_total(r["q_critico"], **{k: r["entrada"][k] for k in ("demanda", "custo_pedido", "custo_estoque", "preco")}) - r["entrada"]["demanda"] * r["entrada"]["preco"]],
                color="gray", label=f"Q* sem restrição = {r['q_critico']} kg")
    plt.scatter([r["q_otimo"]], [r["custo_variavel_otimo"]], color="green", zorder=5, label=f"Ótimo no domínio = {r['q_otimo']:.0f} kg")
    plt.ylim(0, 10000)
    plt.xlabel("Q (kg por pedido)")
    plt.ylabel("R$ por ano")
    plt.title("Freezer de 400 kg — mínimo na fronteira do domínio")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(PASTA_FIG, "fronteira.png"), dpi=150)
    plt.close()


def grafico_sensibilidade(r):
    nomes = {"demanda": "D", "custo_pedido": "S", "custo_estoque": "H"}
    plt.figure(figsize=(7, 3.6))
    for param, letra in nomes.items():
        dados = [x for x in r["sensibilidade"] if x["parametro"] == param]
        xs = [x["variacao_percentual"] for x in dados]
        ys = [x["q_otimo"] for x in dados]
        xs.insert(2, 0)
        ys.insert(2, r["q_otimo"])
        plt.plot(xs, ys, marker="o", label=letra)
    plt.axhline(r["entrada"]["capacidade"], color="orange", linestyle=":", label="Capacidade (600 kg)")
    plt.xlabel("Variação do parâmetro (%)")
    plt.ylabel("Q* (kg)")
    plt.title("Sensibilidade do lote ótimo")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(PASTA_FIG, "sensibilidade.png"), dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
