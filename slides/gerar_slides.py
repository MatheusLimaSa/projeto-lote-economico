"""Gera slides/apresentacao.pptx (rodar: python slides/gerar_slides.py)"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FIG = os.path.join(RAIZ, "relatorio", "figuras")
ROXO = RGBColor(0x4A, 0x1A, 0x5C)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BRANCO = prs.slide_layouts[6]


def titulo(slide, texto):
    caixa = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12), Inches(1))
    p = caixa.text_frame.paragraphs[0]
    p.text = texto
    p.font.size, p.font.bold, p.font.color.rgb = Pt(34), True, ROXO
    barra = slide.shapes.add_shape(1, Inches(0.6), Inches(1.25), Inches(1.5), Inches(0.08))
    barra.fill.solid(); barra.fill.fore_color.rgb = ROXO; barra.line.fill.background()


def topicos(slide, itens, x=0.6, y=1.6, w=12, tam=22):
    tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(5.5)).text_frame
    tf.word_wrap = True
    for i, item in enumerate(itens):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ("• " if not item.startswith("   ") else "") + item
        p.font.size = Pt(tam if not item.startswith("   ") else tam - 2)
        p.space_after = Pt(8)


def slide(texto_titulo, itens=None, imagem=None, notas="", img_x=6.6, img_w=6.3, w_texto=5.8):
    s = prs.slides.add_slide(BRANCO)
    titulo(s, texto_titulo)
    if itens:
        topicos(s, itens, w=w_texto if imagem else 12)
    if imagem:
        s.shapes.add_picture(os.path.join(FIG, imagem), Inches(img_x), Inches(1.6), width=Inches(img_w))
    s.notes_slide.notes_text_frame.text = notas
    return s


# 1 capa
s = prs.slides.add_slide(BRANCO)
fundo = s.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
fundo.fill.solid(); fundo.fill.fore_color.rgb = ROXO; fundo.line.fill.background()
tf = s.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(3)).text_frame
tf.word_wrap = True
for i, (txt, tam, neg) in enumerate([
    ("Lote Certo", 54, True),
    ("Quanto comprar por pedido? Otimização com derivadas e SymPy", 26, False),
    ("Matheus Lima e Bernardo Lopes · Resolução Diferencial de Problemas · Prof. Pedro Girotto · CESUPA", 16, False),
]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text, p.font.size, p.font.bold = txt, Pt(tam), neg
    p.font.color.rgb = RGBColor(255, 255, 255)
s.notes_slide.notes_text_frame.text = "Apresentar a dupla e o tema em uma frase: achar o lote de compra que minimiza o custo anual."

slide("O problema", [
    "Pequenos comércios compram insumos “no olho”",
    "Comprar pouco → muitos fretes",
    "Comprar muito → estoque parado, energia, perdas",
    "Existe um ponto de equilíbrio: o lote ótimo",
], notas="Mostrar o trade-off: um custo cai com Q e outro sobe com Q.")

slide("Base científica", [
    "Harris (1913) — “How many parts to make at once”: modelo do Lote Econômico (EOQ)",
    "Erlenkotter (1990) — história e importância da fórmula da raiz quadrada",
    "Andriolo et al. (2014) — 100 anos de extensões do modelo de Harris",
    "Recorte: 1 produto, demanda constante, restrição de capacidade (freezer)",
], notas="Explicar por que esse recorte é adequado para resolver com derivadas de uma variável.")

slide("Persona: Dona Raimunda", [
    "Dona da “Açaí da Raimunda”, Guamá – Belém (PA)",
    "Compra 150 kg de polpa toda semana; frete ≈ R$ 120 por pedido",
    "Freezer de 600 kg",
    "Dor: “pago frete 4–5 vezes por mês, mas tenho medo de lotar o freezer”",
    "Sucesso = gastar menos + regra simples “X kg a cada Y dias”",
])

slide("Modelagem", [
    "Variável de decisão: Q (kg por pedido)",
    "C(Q) = D·S/Q + H·Q/2 + D·c",
    "   D = 7800 kg/ano · S = R$ 120 · H = R$ 6/kg·ano · c = R$ 18/kg",
    "Domínio: 0 < Q ≤ Qmax = 600 kg",
    "Hipóteses: demanda constante, reposição imediata, sem desconto por volume",
], notas="Explicar de onde vem cada termo: D/Q pedidos por ano; estoque médio Q/2.")

slide("Derivadas (SymPy)", [
    "C'(Q) = −D·S/Q² + H/2",
    "C'(Q) = 0  →  Q* = √(2DS/H) = √312000 ≈ 558,57 kg",
    "C''(Q) = 2DS/Q³ > 0 para todo Q > 0  →  MÍNIMO (global, função convexa)",
    "1ª derivada: C'(530,6) = −0,32  e  C'(586,5) = +0,28  → troca − para +",
    "Se Q* > Qmax: C' < 0 no domínio → ótimo na fronteira Q = Qmax",
], notas="Destacar que D·c some na derivada: o preço não muda o lote ótimo.")

slide("Arquitetura", [
    "Front: HTML + CSS + JavaScript + Chart.js",
    "Back: API REST em Flask + SymPy",
    "Banco: SQLite (histórico recuperável)",
    "Importar / exportar CSV",
    "Validação (400/404/500) e logs em logs/app.log",
    "Seção “Como a solução foi escolhida”",
])

slide("Demo do sistema", ["Abrir http://127.0.0.1:5000", "Calcular caso da persona", "Mostrar justificativa e histórico", "Importar dados/cenarios.csv"],
      imagem="tela_sistema.png", img_x=8.4, img_w=2.6, w_texto=7.5,
      notas="DEMO AO VIVO: rodar python backend/app.py, calcular, abrir 'Como a solução foi escolhida', importar CSV, exportar.")

slide("Resultado da persona", [
    "Hoje: 150 kg/semana → R$ 6 690/ano em frete+estoque",
    "Ótimo: ≈ 560 kg a cada 26 dias",
    "→ R$ 3 351/ano",
    "Economia: R$ 3 338,58/ano (−49,9%)",
    "Curva achatada: 500 kg custa só +0,6%",
], imagem="curva_custo.png")

slide("Validação", [
    "5 cenários realísticos",
    "Comparação com busca exaustiva (1 em 1 kg)",
    "Mesmo ótimo em todos (< 1 kg de diferença)",
    "2 cenários com ótimo na fronteira",
    "21 testes automáticos (pytest)",
], imagem="fronteira.png")

slide("Sensibilidade", [
    "Q* = √(2DS/H)",
    "±20% num parâmetro → Q* muda só ~9–12%",
    "Modelo robusto a erro de estimativa",
    "Demanda +20% → ótimo passa do freezer → 600 kg",
], imagem="sensibilidade.png")

slide("Limitações e trabalhos futuros", [
    "Dados estimados → coletar notas fiscais reais",
    "Demanda varia (safra/entressafra)",
    "Sem desconto por quantidade",
    "Futuro: preço por faixas, vários produtos no freezer (Lagrange), estoque de segurança",
])

slide("Conclusão", [
    "Problema real → função de 1 variável → derivadas",
    "SymPy + busca exaustiva confirmam o mínimo",
    "Recomendação simples: “compre ~560 kg a cada 26 dias”",
    "Economia estimada de R$ 3,3 mil/ano",
    "Obrigado! Perguntas?",
])

saida = os.path.join(RAIZ, "slides", "apresentacao.pptx")
prs.save(saida)
print("Slides salvos em", saida)
