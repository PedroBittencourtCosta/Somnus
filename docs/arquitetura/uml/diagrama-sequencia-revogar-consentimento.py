# Diagrama de Sequência (UML 2) — Somnus — "Revogar Consentimento" (estilo Astah, amarelo)
# Reflete o fluxo real de ethics/views.py::revogar_consentimento (RF-014).
# Gera diagrama_uml_sequencia_revogar_consentimento.svg na pasta img/. Para o PNG, abra o SVG no navegador e exporte, ou:
#   msedge --headless --screenshot=img/diagrama_uml_sequencia_revogar_consentimento.png --window-size=W,H img/diagrama_uml_sequencia_revogar_consentimento.svg
# Uso: python diagrama-sequencia-revogar-consentimento.py
import os

FILL = "#FFFFCC"; INK = "#000000"; BAR = "#FFFFFF"
FONT = "Arial, 'Liberation Sans', Helvetica, sans-serif"
W = 1420
back, front = [], []          # back: fragmentos/linhas de vida; front: barras, mensagens, textos


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=12, anchor="middle", weight="normal", style="normal", out=None, halo=False):
    h = ' paint-order="stroke" stroke="#FFFFFF" stroke-width="4" stroke-linejoin="round"' if halo else ""
    (front if out is None else out).append(
        f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
        f'font-style="{style}" fill="{INK}"{h}>{esc(s)}</text>')


# ---------------------------------------------------------------- linhas de vida
# Ícones de robustez do Astah: actor, boundary, control, entity
L = {
    "ator": dict(x=110,  icon="actor",    name="Pesquisador / Assistente", sub=None),
    "tela": dict(x=390,  icon="boundary", name=":TelaRevogacao",  sub="(revogar_consentimento.html)"),
    "view": dict(x=640,  icon="control",  name=":revogar_consentimento", sub="(ethics/views.py)"),
    "bd":   dict(x=1060, icon="entity",   name=":Banco de Dados", sub="(PostgreSQL)"),
}
ICON_Y = 78   # centro dos ícones
HEAD_BOTTOM = 140


def draw_icon(kind, cx, cy):
    r = 17
    g = f'fill="{FILL}" stroke="{INK}" stroke-width="1.2"'
    if kind == "actor":
        front.append(f'<circle cx="{cx}" cy="{cy-20}" r="8" {g}/>')
        front.append(f'<path d="M{cx},{cy-12} L{cx},{cy+10} M{cx-14},{cy-4} L{cx+14},{cy-4} '
                     f'M{cx},{cy+10} L{cx-11},{cy+26} M{cx},{cy+10} L{cx+11},{cy+26}" '
                     f'fill="none" stroke="{INK}" stroke-width="1.2"/>')
    elif kind == "boundary":
        front.append(f'<path d="M{cx-r-12},{cy-r} L{cx-r-12},{cy+r} M{cx-r-12},{cy} L{cx-r},{cy}" '
                     f'fill="none" stroke="{INK}" stroke-width="1.2"/>')
        front.append(f'<circle cx="{cx+4}" cy="{cy}" r="{r}" {g}/>')
    elif kind == "control":
        front.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" {g}/>')
        front.append(f'<path d="M{cx+2},{cy-r} L{cx+9},{cy-r-6} M{cx+2},{cy-r} L{cx+9},{cy-r+6}" '
                     f'fill="none" stroke="{INK}" stroke-width="1.2"/>')
    elif kind == "entity":
        front.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" {g}/>')
        front.append(f'<line x1="{cx-r}" y1="{cy+r}" x2="{cx+r}" y2="{cy+r}" stroke="{INK}" stroke-width="1.2"/>')


# ---------------------------------------------------------------- ativações
BW = 12                       # largura da barra de ativação
stack = {k: [] for k in L}    # pilha de y iniciais (permite ativações aninhadas)
bars = []


def act(k, y):
    stack[k].append(y)


def deact(k, y):
    y0 = stack[k].pop()
    bars.append((k, len(stack[k]), y0, y))


def edge(k, toward_right):
    """x da borda da barra ativa mais interna, do lado da mensagem."""
    d = max(len(stack[k]) - 1, 0)
    cx = L[k]["x"] + d * 6
    return cx + BW / 2 if toward_right else cx - BW / 2


# ---------------------------------------------------------------- mensagens
n = [0]
y = [HEAD_BOTTOM + 40]
STEP = 38


def numbered(label):
    n[0] += 1
    return f"{n[0]}: {label}"


def msg(a, b, label, ret=False, gap=STEP):
    yy = y[0]
    right = L[b]["x"] > L[a]["x"]
    x1 = edge(a, right)
    x2 = edge(b, not right)
    if ret:
        front.append(f'<line x1="{x1}" y1="{yy}" x2="{x2}" y2="{yy}" stroke="{INK}" stroke-width="1" '
                     f'stroke-dasharray="6,4" marker-end="url(#open)"/>')
    else:
        front.append(f'<line x1="{x1}" y1="{yy}" x2="{x2}" y2="{yy}" stroke="{INK}" stroke-width="1" '
                     f'marker-end="url(#filled)"/>')
        label = numbered(label)
    text((x1 + x2) / 2, yy - 6, label, 12, halo=True)
    y[0] += gap
    return yy


def self_msg(k, label, gap=STEP + 22):
    """Mensagem reflexiva: cria ativação aninhada na própria linha de vida."""
    yy = y[0]
    x1 = edge(k, True)
    act(k, yy + 16)
    x2 = edge(k, True)
    front.append(f'<polyline points="{x1},{yy} {x1+38},{yy} {x1+38},{yy+16} {x2},{yy+16}" fill="none" '
                 f'stroke="{INK}" stroke-width="1" marker-end="url(#filled)"/>')
    text(x1 + 8, yy - 6, numbered(label), 12, anchor="start", halo=True)
    deact(k, yy + 36)
    y[0] += gap
    return yy


# ---------------------------------------------------------------- fragmentos combinados
def fragment(op, x1, x2, y1, y2, sections):
    """sections: lista de (y_inicio, guarda). A primeira começa em y1."""
    back.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" fill="none" stroke="{INK}" stroke-width="1"/>')
    pw = 16 + 7.5 * len(op)
    back.append(f'<path d="M{x1},{y1} L{x1+pw},{y1} L{x1+pw},{y1+12} L{x1+pw-8},{y1+20} L{x1},{y1+20} Z" '
                f'fill="{FILL}" stroke="{INK}" stroke-width="1"/>')
    text(x1 + 6, y1 + 14, op, 12, anchor="start", weight="bold", out=back)
    for i, (ys, guard) in enumerate(sections):
        if i > 0:
            back.append(f'<line x1="{x1}" y1="{ys}" x2="{x2}" y2="{ys}" stroke="{INK}" stroke-width="1" stroke-dasharray="8,5"/>')
        gy = y1 + 36 if i == 0 else ys + 16
        gx = x1 + pw + 8 if i == 0 else x1 + 8
        text(gx, gy if i else y1 + 14, guard, 12, anchor="start", halo=True)


def note(x, yy, w, lines, attach=None):
    h = 14 + 15 * len(lines)
    f = 12
    back.append(f'<path d="M{x},{yy} L{x+w-f},{yy} L{x+w},{yy+f} L{x+w},{yy+h} L{x},{yy+h} Z" '
                f'fill="{FILL}" stroke="{INK}" stroke-width="1"/>')
    back.append(f'<path d="M{x+w-f},{yy} L{x+w-f},{yy+f} L{x+w},{yy+f}" fill="none" stroke="{INK}" stroke-width="1"/>')
    for i, s in enumerate(lines):
        text(x + 8, yy + 18 + 15 * i, s, 11, anchor="start", out=back)
    if attach:
        ax, ay = attach
        back.append(f'<line x1="{x}" y1="{yy+h/2}" x2="{ax}" y2="{ay}" stroke="{INK}" stroke-width="1" stroke-dasharray="4,3"/>')
    return h


# ================================================================= FLUXO (revogar_consentimento)
def call(a, b, label):
    yy = msg(a, b, label)
    act(b, yy - 2)


def reply(b, a, label):
    yy = msg(b, a, label, ret=True)
    deact(b, yy + 4)


def gap(h):
    y[0] += h


X1, X2 = 30, 1160          # largura dos fragmentos externos

# ---- 1ª parte: localizar a coleta (GET)
act("ator", y[0] - 10)
msg("ator", "tela", "buscarColeta(codigo)")
act("tela", y[0] - STEP - 2)
call("tela", "view", "GET /tcle/revogacao/?codigo=codigo")
self_msg("view", "_pode_acessar_tcle(user)")

brk_top = y[0] - 10
gap(34)
self_msg("view", 'messages.error("Acesso restrito à equipe de pesquisa.")')
msg("view", "tela", "HTTP 302 redirect('home')", ret=True)
msg("tela", "ator", "exibir página inicial com o erro", ret=True)
brk_bot = y[0] - 14
fragment("break", X1, X2, brk_top, brk_bot, [(brk_top, "[usuário não é Pesquisador, Assistente nem Staff]")])
gap(14)

call("view", "bd", "RespostaQuestionario.filter(codigo_paciente=codigo)")
reply("bd", "view", "resposta | None")

opt_top = y[0] - 10
gap(34)
call("view", "bd", "AceiteTCLE.filter(resposta_questionario=resposta)")
reply("bd", "view", "aceite | None")
opt_bot = y[0] - 14
fragment("opt", 480, X2 - 20, opt_top, opt_bot, [(opt_top, "[resposta encontrada]")])
gap(14)

call("view", "bd", "RevogacaoConsentimento (histórico paginado)")
reply("bd", "view", "revogacoes")
yy = msg("view", "tela", "render(template, resposta, aceite)", ret=True)
deact("view", yy + 4)
msg("tela", "ator", "exibir resumo da coleta", ret=True)

# ---- 2ª parte: confirmar a revogação (POST)
gap(10)
msg("ator", "tela", "revogarEExcluirDados()")
self_msg("tela", "exibirModalConfirmacao()")
msg("ator", "tela", "confirmarRevogacao()")
call("tela", "view", "POST /tcle/revogacao/ (codigo)")
y_note1 = self_msg("view", "_pode_acessar_tcle(user)")
call("view", "bd", "RespostaQuestionario.filter(codigo_paciente=codigo)")
reply("bd", "view", "resposta | None")

alt_top = y[0] - 10
gap(34)
self_msg("view", 'messages.error("Nenhuma coleta encontrada...")')
msg("view", "tela", "HTTP 302 redirect('revogar_consentimento')", ret=True)
msg("tela", "ator", "exibir mensagem de erro", ret=True)
alt_else = y[0] - 14
gap(22)
call("view", "bd", "AceiteTCLE.filter(resposta_questionario=resposta)")
reply("bd", "view", "aceite | None")

crit_top = y[0] - 10
gap(34)
call("view", "bd", "RevogacaoConsentimento.objects.create(...)")
reply("bd", "view", "registro de auditoria")
call("view", "bd", "resposta.delete()")
y_note2 = self_msg("bd", "excluirEmCascata()")
reply("bd", "view", "")
crit_bot = y[0] - 14
fragment("critical", 480, X2 - 20, crit_top, crit_bot, [(crit_top, "[transaction.atomic()]")])
gap(14)

self_msg("view", 'messages.success("Consentimento revogado...")')
msg("view", "tela", "HTTP 302 redirect('revogar_consentimento')", ret=True)
msg("tela", "ator", "exibir confirmação da exclusão", ret=True)
alt_bot = y[0] - 14
fragment("alt", X1, X2, alt_top, alt_bot,
         [(alt_top, "[resposta is None]  — código não encontrado"),
          (alt_else, "[else]  — coleta encontrada")])

end = alt_bot + 26
deact("view", end - 10)
deact("tela", end - 6)
deact("ator", end - 2)

note(1180, y_note1 - 40, 215,
     ["Mesma verificação de",
      "permissão da busca (GET);",
      "sem permissão, o fluxo é",
      "interrompido como no",
      "fragmento break acima."],
     attach=(L["view"]["x"] + 50, y_note1 + 8))

note(1180, y_note2 - 150, 215,
     ["create(...) grava só o mínimo",
      "para auditoria: codigo_paciente,",
      "questionario_titulo, tcle_versao,",
      "data_coleta e revogado_por.",
      "",
      "delete() remove em cascata:",
      "RespostaPergunta, ResultadoEscala",
      "e AceiteTCLE (on_delete=CASCADE)."],
     attach=(L["bd"]["x"] + 18, y_note2 + 8))

H = end + 40

# ---------------------------------------------------------------- linhas de vida + cabeçalhos
for k, v in L.items():
    back.append(f'<line x1="{v["x"]}" y1="{HEAD_BOTTOM - 8 if v["icon"] != "actor" else HEAD_BOTTOM - 8}" '
                f'x2="{v["x"]}" y2="{end + 6}" stroke="{INK}" stroke-width="1" stroke-dasharray="6,4"/>')
    draw_icon(v["icon"], v["x"], ICON_Y)
    ny = ICON_Y + 44 if v["icon"] == "actor" else ICON_Y + 34
    text(v["x"], ny, v["name"], 12, weight="bold")
    if v["sub"]:
        text(v["x"], ny + 14, v["sub"], 10)

bar_svg = [f'<rect x="{L[k]["x"] + d*6 - BW/2}" y="{y0}" width="{BW}" height="{y1-y0}" fill="{BAR}" '
           f'stroke="{INK}" stroke-width="1"/>' for k, d, y0, y1 in sorted(bars, key=lambda b: b[1])]

# moldura sd
frame = [f'<rect x="12" y="12" width="{W-24}" height="{H-24}" fill="none" stroke="{INK}" stroke-width="1"/>',
         f'<path d="M12,12 L262,12 L262,26 L252,36 L12,36 Z" fill="{FILL}" stroke="{INK}" stroke-width="1"/>']
text(20, 29, "sd Revogar Consentimento", 13, anchor="start", weight="bold", out=frame)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="{FONT}">\n'
       '<defs>'
       '<marker id="filled" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
       f'<path d="M0,0 L10,5 L0,10 Z" fill="{INK}"/></marker>'
       '<marker id="open" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
       f'<path d="M0,0 L10,5 L0,10" fill="none" stroke="{INK}" stroke-width="1.2"/></marker>'
       '</defs>\n'
       f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>\n'
       + "\n".join(frame + back + bar_svg + front) + "\n</svg>\n")

dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "diagrama_uml_sequencia_revogar_consentimento.svg")
with open(dst, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(dst, W, H)
