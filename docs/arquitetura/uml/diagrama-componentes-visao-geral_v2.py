# Diagrama de Componentes (UML 2) — Somnus — Visão Geral (v2, estilo amarelo)
# Gera UML_Componentes_Somnus_Visao_Geral_v2.svg em layout de grade fixa (coordenadas à mão,
# para manter tudo alinhado e sem cruzamentos). Para o PNG, abra o SVG no navegador/Inkscape
# e exporte, ou: inkscape UML_Componentes_Somnus_Visao_Geral_v2.svg -o ..._v2.png -d 192
# Uso: python diagrama-componentes-visao-geral_v2.py  (gera o SVG na pasta atual)
import math
FILL="#FFFFCC"; INK="#000000"; FONT="Arial, 'Liberation Sans', Helvetica, sans-serif"
out=[]
def add(s): out.append(s)
def text(x,y,s,size=12,anchor="middle",weight="normal",style="normal",fill=INK):
    s=s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" font-style="{style}" fill="{fill}">{s}</text>')
def icon(x,y):  # ícone UML de componente, canto superior direito em (x,y)
    add(f'<g fill="{FILL}" stroke="{INK}" stroke-width="0.9"><rect x="{x-14}" y="{y}" width="14" height="16"/>'
        f'<rect x="{x-18}" y="{y+3}" width="8" height="3.5"/><rect x="{x-18}" y="{y+9.5}" width="8" height="3.5"/></g>')
def comp(x,y,w,h,name,desc=(),stereo=("component",),sw=1):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{FILL}" stroke="{INK}" stroke-width="{sw}"/>')
    icon(x+w-6,y+6)
    cy=y+20
    for s in stereo: text(x+w/2,cy,f"«{s}»",11); cy+=14
    text(x+w/2,cy+1,name,13,weight="bold"); cy+=19
    for d in desc: text(x+w/2,cy,d,11); cy+=14
def line(pts,dash=False,arrow=False):
    d=" ".join(f"{x},{y}" for x,y in pts)
    add(f'<polyline points="{d}" fill="none" stroke="{INK}" stroke-width="1"'+(' stroke-dasharray="6,4"' if dash else '')+(' marker-end="url(#arr)"' if arrow else '')+'/>')
R=8; RS=14
def ball(cx,cy,label,lx=None,ly=None,anchor="middle"):
    add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>')
    text(lx if lx is not None else cx, ly if ly is not None else cy-RS-6, label, 12, anchor)
def provide(cx,cy,pts):  # pts: caminho do fornecedor até a borda da bola (último ponto = direção)
    line(pts)
def require(cx,cy,pts):  # caminho do requisitante; termina no soquete
    (x0,y0)=pts[-1]; dx,dy=x0-cx,y0-cy; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
    end=(cx+ux*RS,cy+uy*RS); line(pts[:-1]+[end])
    a=math.atan2(uy,ux); a1,a2=a-math.pi/2,a+math.pi/2
    p1=(cx+RS*math.cos(a1),cy+RS*math.sin(a1)); p2=(cx+RS*math.cos(a2),cy+RS*math.sin(a2))
    add(f'<path d="M{p1[0]:.1f},{p1[1]:.1f} A{RS},{RS} 0 0 1 {p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke="{INK}" stroke-width="1"/>')
def port(cx,cy): add(f'<rect x="{cx-6}" y="{cy-6}" width="12" height="12" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>')

W,H=1230,740
# moldura UML (frame "cmp")
add(f'<rect x="6" y="6" width="{W-12}" height="{H-12}" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>')
add(f'<path d="M6,6 H300 V20 L288,30 H6 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>')
text(14,23,"cmp  Somnus — Visão Geral dos Componentes",12,"start","bold")

# Subsistema Somnus
SX,SY,SW,SH=290,60,620,650
add(f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" fill="{FILL}" stroke="{INK}" stroke-width="1"/>')
icon(SX+SW-6,SY+6)
text(SX+SW/2,SY+20,"«subsystem»",11); text(SX+SW/2,SY+37,"Somnus — Aplicação Web (Django 5.1)",13,weight="bold")

comp(420,120,360,100,"core",("questionários · coleta · escalas","dashboard · exportação Excel"))
comp(340,340,220,100,"ethics",("TCLE · aceite · revogação","do consentimento"))
comp(640,340,220,100,"accounts",("login · perfil · equipe","(Pesquisador / Assistente)"))
comp(480,580,240,100,"Persistência",("Django ORM + campos","cifrados (AES-256)"))

# Externos
comp(30,110,170,80,"Navegador Web",stereo=("component","externo"))
comp(1010,345,190,95,"Resend",("(via django-anymail)",),stereo=("component","externo"))
comp(1010,580,190,80,"PostgreSQL 14",stereo=("component","externo"))

# HTTP(S): Somnus fornece pela porta, navegador requer
port(SX,150); ball(245,150,"HTTP(S)")
require(245,150,[(200,150),(231,150)])
provide(245,150,[(SX-6,150),(245+R,150)])
line([(SX+6,150),(420,150)],dash=True,arrow=True)

# IConsentimento: ethics fornece, core requer
ball(450,285,"IConsentimento",430,281,"end")
require(450,285,[(450,220),(450,271)])
provide(450,285,[(450,340),(450,285+R)])
# IAutenticacao: accounts fornece, core e ethics requerem
ball(750,285,"IAutenticacao",766,281,"start")
require(750,285,[(750,220),(750,271)])
require(750,285,[(530,340),(530,285),(736,285)])
provide(750,285,[(750,340),(750,285+R)])
# IPersistencia: Persistência fornece; core, ethics e accounts requerem
ball(600,520,"IPersistencia",614,548,"start")
require(600,520,[(420,195),(315,195),(315,520),(586,520)])
require(600,520,[(530,440),(530,480),(600,480),(600,506)])
require(600,520,[(750,440),(750,520),(614,520)])
provide(600,520,[(600,580),(600,520+R)])

# E-mail: core e accounts delegam à porta; Resend fornece IEmail
port(SX+SW,392)
line([(780,170),(885,170),(885,392),(SX+SW-6,392)],dash=True,arrow=True)
line([(860,392),(SX+SW-6,392)],dash=True,arrow=True)
ball(960,392,"IEmail")
require(960,392,[(SX+SW+6,392),(946,392)])
provide(960,392,[(1010,392),(960+R,392)])
# SQL: Persistência delega à porta; PostgreSQL fornece SQL
port(SX+SW,630)
line([(720,630),(SX+SW-6,630)],dash=True,arrow=True)
ball(960,630,"SQL")
require(960,630,[(SX+SW+6,630),(946,630)])
provide(960,630,[(1010,630),(960+R,630)])

svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
     '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
     f'<path d="M0,0 L10,5 L0,10" fill="none" stroke="{INK}" stroke-width="1.2"/></marker></defs>'
     f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>'+"\n".join(out)+'</svg>')
open("UML_Componentes_Somnus_Visao_Geral_v2.svg","w",encoding="utf-8").write(svg)
