// Front end do Lote Certo - conversa com a API Flask usando fetch

const API = "/api";
let grafico = null;

function formatarReais(valor) {
    return valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

function lerCampo(id) {
    return document.getElementById(id).value;
}

// ---------- calcular ----------
document.getElementById("formulario").addEventListener("submit", async function (evento) {
    evento.preventDefault();
    document.getElementById("erro").textContent = "";

    const dados = {
        cliente: lerCampo("cliente"),
        demanda: lerCampo("demanda"),
        custo_pedido: lerCampo("custo_pedido"),
        custo_estoque: lerCampo("custo_estoque"),
        preco: lerCampo("preco"),
        capacidade: lerCampo("capacidade"),
        lote_atual: lerCampo("lote_atual"),
    };

    try {
        const resposta = await fetch(API + "/calcular", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dados),
        });
        const json = await resposta.json();
        if (!resposta.ok) {
            document.getElementById("erro").textContent = "Erro: " + json.erro;
            return;
        }
        mostrarResultado(json);
        carregarHistorico();
    } catch (e) {
        document.getElementById("erro").textContent = "Não foi possível falar com o servidor.";
    }
});

// ---------- mostrar resultado ----------
function mostrarResultado(r) {
    document.getElementById("secao-resultado").classList.remove("escondido");
    document.getElementById("secao-justificativa").classList.remove("escondido");

    document.getElementById("r-q").textContent = r.q_otimo.toLocaleString("pt-BR") + " kg";
    document.getElementById("r-pedidos").textContent = r.pedidos_por_ano.toLocaleString("pt-BR");
    document.getElementById("r-dias").textContent = r.dias_entre_pedidos.toLocaleString("pt-BR") + " dias";
    document.getElementById("r-custo").textContent = formatarReais(r.custo_total_otimo);

    const comp = document.getElementById("r-comparacao");
    if (r.comparacao) {
        comp.style.display = "block";
        comp.textContent =
            "Hoje você compra " + r.comparacao.lote_atual + " kg por pedido e gasta " +
            formatarReais(r.comparacao.custo_atual) + " por ano. Com o lote recomendado, a economia é de " +
            formatarReais(r.comparacao.economia_anual) + " por ano (" +
            r.comparacao.economia_percentual_custo_variavel + "% do custo de frete + estoque).";
    } else {
        comp.style.display = "none";
    }

    // formulas e testes
    document.getElementById("f-funcao").textContent = "C(Q) = " + r.funcao;
    document.getElementById("f-d1").textContent = r.derivada1;
    document.getElementById("f-d2").textContent = r.derivada2;
    document.getElementById("f-qc").textContent = r.q_critico + " kg" + (r.na_fronteira ? "  (passa do freezer → usar Qmax)" : "");
    document.getElementById("f-d2q").textContent = r.segunda_derivada_no_ponto;
    document.getElementById("f-class").textContent = r.classificacao;
    const t = r.teste_primeira_derivada;
    document.getElementById("f-teste1").textContent =
        "C'(" + t.q_antes + ") = " + t.derivada_antes + " ; C'(" + t.q_depois + ") = " + t.derivada_depois + " → " + t.conclusao;
    document.getElementById("f-busca").textContent =
        "Busca de 1 em 1 kg achou Q = " + r.verificacao_numerica.q_busca + " kg (custo " +
        formatarReais(r.verificacao_numerica.custo_busca) + ")";

    const lista = document.getElementById("passos");
    lista.innerHTML = "";
    r.justificativa.forEach(function (passo) {
        const li = document.createElement("li");
        li.textContent = passo.replace(/^\d+\.\s*/, "");
        lista.appendChild(li);
    });

    // sensibilidade
    const nomes = { demanda: "Demanda (D)", custo_pedido: "Custo do pedido (S)", custo_estoque: "Custo de estoque (H)" };
    const corpo = document.querySelector("#tabela-sens tbody");
    corpo.innerHTML = "";
    r.sensibilidade.forEach(function (linha) {
        const tr = document.createElement("tr");
        tr.innerHTML =
            "<td>" + nomes[linha.parametro] + "</td>" +
            "<td>" + (linha.variacao_percentual > 0 ? "+" : "") + linha.variacao_percentual + "%</td>" +
            "<td>" + linha.q_otimo + "</td>" +
            "<td>" + formatarReais(linha.custo_total) + "</td>";
        corpo.appendChild(tr);
    });

    desenharGrafico(r);
}

function desenharGrafico(r) {
    const contexto = document.getElementById("grafico");
    if (grafico) grafico.destroy();

    const conjuntos = [
        {
            label: "Custo de frete + estoque (R$/ano)",
            data: r.curva.map(p => ({ x: p.q, y: p.custo })),
            borderColor: "#4a1a5c",
            pointRadius: 0,
            showLine: true,
        },
        {
            label: "Lote recomendado",
            data: [{ x: r.q_otimo, y: r.custo_variavel_otimo }],
            backgroundColor: "#27ae60",
            pointRadius: 8,
        },
    ];
    if (r.comparacao) {
        conjuntos.push({
            label: "Lote atual",
            data: [{ x: r.comparacao.lote_atual, y: r.comparacao.custo_atual - r.entrada.demanda * r.entrada.preco }],
            backgroundColor: "#c0392b",
            pointRadius: 8,
        });
    }
    if (r.entrada.capacidade) {
        const ys = r.curva.map(p => p.custo);
        conjuntos.push({
            label: "Capacidade do freezer",
            data: [{ x: r.entrada.capacidade, y: Math.min(...ys) * 0.9 }, { x: r.entrada.capacidade, y: Math.max(...ys) }],
            borderColor: "#e67e22",
            borderDash: [6, 4],
            pointRadius: 0,
            showLine: true,
        });
    }

    grafico = new Chart(contexto, {
        type: "scatter",
        data: { datasets: conjuntos },
        options: {
            scales: {
                x: { title: { display: true, text: "Q = kg por pedido" } },
                y: { title: { display: true, text: "R$ por ano" } },
            },
        },
    });
}

// ---------- historico ----------
async function carregarHistorico() {
    const resposta = await fetch(API + "/historico");
    const lista = await resposta.json();
    const corpo = document.querySelector("#tabela-historico tbody");
    corpo.innerHTML = "";
    lista.forEach(function (c) {
        const tr = document.createElement("tr");
        tr.innerHTML =
            "<td>" + c.id + "</td>" +
            "<td>" + c.data_hora + "</td>" +
            "<td>" + (c.cliente || "") + "</td>" +
            "<td>" + c.demanda + "</td>" +
            "<td>" + c.custo_pedido + "</td>" +
            "<td>" + c.custo_estoque + "</td>" +
            "<td>" + c.q_otimo + (c.na_fronteira ? " *" : "") + "</td>" +
            "<td>" + formatarReais(c.custo_total) + "</td>" +
            "<td><span class='link' onclick='abrir(" + c.id + ")'>ver</span> | " +
            "<span class='link' onclick='apagar(" + c.id + ")'>apagar</span></td>";
        corpo.appendChild(tr);
    });
}

async function abrir(id) {
    const resposta = await fetch(API + "/historico/" + id);
    const json = await resposta.json();
    mostrarResultado(json.resultado);
    window.scrollTo({ top: document.getElementById("secao-resultado").offsetTop, behavior: "smooth" });
}

async function apagar(id) {
    if (!confirm("Apagar o cálculo #" + id + "?")) return;
    await fetch(API + "/historico/" + id, { method: "DELETE" });
    carregarHistorico();
}

document.getElementById("btn-atualizar").addEventListener("click", carregarHistorico);

// ---------- importar CSV ----------
document.getElementById("arquivo-csv").addEventListener("change", async function () {
    if (!this.files.length) return;
    const form = new FormData();
    form.append("arquivo", this.files[0]);
    const resposta = await fetch(API + "/importar", { method: "POST", body: form });
    const json = await resposta.json();
    const msg = document.getElementById("msg-importacao");
    if (!resposta.ok) {
        msg.textContent = "Erro: " + json.erro;
    } else {
        msg.textContent = json.importados.length + " cenário(s) importado(s), " + json.erros.length + " com erro.";
    }
    this.value = "";
    carregarHistorico();
});

carregarHistorico();
