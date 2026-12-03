import math
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
# ---------------- cálculos
F, R = 150.0, 60.0; T = F*R            # N·mm
m, z, a, b = 3.0, 18, math.radians(20), 25.0
d = m*z; r = d/2; Y = 0.309; Kv = 1.0
Wt = T/r; sig = Kv*Wt/(b*m*Y); sig2 = sig/2
Yr = 0.485; sig_r = Wt/(b*m*Yr)
Wr = Wt*math.tan(a); W = Wt/math.cos(a)
j = 0.25; da = j/(2*math.tan(a))
dh = 12.7; tau_h = 16*T/(math.pi*dh**3); Ssy = 0.577*276; n_t = Ssy/tau_h
Lsp, aov = 35.8, 52.6
Mb = 150*aov; sig_b = 32*Mb/(math.pi*dh**3); sig_vm = math.sqrt(sig_b**2 + 3*tau_h**2); n_vm = 276/sig_vm
R3 = 150*(Lsp+aov)/Lsp + W/2; R1 = 150*aov/Lsp + W/2
tau8 = 16*T/(math.pi*8**3)
Pb = R3; n_brg = 2220/Pb; p_h = R3/(28.58*6.35)
trav = math.pi*d; ang = 60/trav*360; MA = R/r; Fh30 = 30*r/R
m_sl = 192; m_rk = 52; m_dedo = 27; m_rail = 76; m_mt = 35; m_dr = 590
m_tot = m_sl+m_rk+m_dedo+m_rail+m_mt+m_dr; Wmov = m_tot*9.81/1000
Fobj = 12.0
Fd = 300.0; Ld = 62.0; Zd = 16*30**2/6; sig_d = Fd*Ld/Zd
Mmgn = 300*55/1000
Zs = 10*16**2/6; sig_s = 150*40/Zs
# resortes (SUPUESTO)
rows_s = []
Fi = 1.0
for k in (0.3, 0.5):
    for n, L0 in ((1, 51.0), (2, 102.0)):
        keq = k/n
        Lh = L0 + (Fobj/2 - Fi)/keq
        Fup = 2*(Fi + keq*(Lh-L0)); Fdn = Fup + 2*keq*60
        per = ((Lh-L0)+60)/n
        rows_s.append([f"{k:.1f} (SUPUESTO)", f"{n} × 7×51", f"{keq:.3f}", f"{Lh:.0f}" + ("" if 35 <= Lh <= 85 else " (fuera de rango)"),
                       f"{Fup:.1f}", f"{Fdn:.1f}", f"{per:.0f}", f"{Fdn*r/R:.1f}"])
# ---------------- documento
ss = getSampleStyleSheet()
B = ParagraphStyle('b', parent=ss['Normal'], fontName='Helvetica', fontSize=9.5, leading=13)
Bs = ParagraphStyle('bs', parent=B, fontSize=8.5, leading=11, textColor=colors.HexColor('#444444'))
H1 = ParagraphStyle('h1', parent=ss['Heading1'], fontName='Helvetica-Bold', fontSize=15, spaceAfter=4, textColor=colors.HexColor('#1f3a5a'))
H2 = ParagraphStyle('h2', parent=ss['Heading2'], fontName='Helvetica-Bold', fontSize=11.5, spaceBefore=8, spaceAfter=3, textColor=colors.HexColor('#1f3a5a'))
def tbl(data, cw, hdr=True):
    t = Table([[Paragraph(str(c), Bs if i else ParagraphStyle('th', parent=Bs, fontName='Helvetica-Bold', textColor=colors.white)) for c in row] for i, row in enumerate(data)], colWidths=cw)
    st = [('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#bbbbbb')), ('VALIGN', (0,0), (-1,-1), 'TOP'),
          ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f3f5f8')])]
    if hdr: st.append(('BACKGROUND', (0,0), (-1,0), colors.HexColor('#34495e')))
    t.setStyle(TableStyle(st)); return t
S = []
S.append(Paragraph("Memoria de cálculo — Prensa para Dremel 8250: V3 (PLA) y V4 industrial", H1))
S.append(Paragraph("Equipo 3 · Diseño de Máquinas. V3: doble piñón/cremallera m3 z18 en PLA, eje hexagonal 1/2\", riel MGN9H (secciones 1–9). V4: misma cinemática en metal (sección 10). Método Shigley y AGMA. Unidades SI: mm, N, MPa.", Bs))
S.append(Paragraph("1. Datos de diseño", H2))
S.append(tbl([["Parámetro", "Valor", "Fuente"],
 ["Fuerza extrema en la perilla F", "150 N", "Criterio del usuario"],
 ["Radio del volante R (centro de perilla)", "60 mm", "Aprobado por el usuario"],
 ["Par en el eje T = F·R", f"{T/1000:.1f} N·m", "Calculado"],
 ["Engrane: m, z, α, b", "3 mm, 18, 20°, 25 mm", "Diseño"],
 ["Diámetro de paso d / radio r", f"{d:.0f} / {r:.0f} mm", "d = m·z"],
 ["Factor de forma de Lewis Y (z=18)", "0.309", "Shigley, tabla 14-2"],
 ["Factor dinámico Kv", "≈1.0", "Velocidad de paso < 0.1 m/s"],
 ["Esfuerzo admisible (PLA, carga repetida)", "15 MPa", "PLA en FDM: ≈ 45–55 MPa a tensión en el plano de capa; a 10<super>6</super> ciclos ≈ 30–35 % → 15 MPa"]],
 [70*mm, 45*mm, 65*mm]))
S.append(Paragraph("2. Dientes del engrane (ecuación de Lewis)", H2))
S.append(Paragraph(f"Carga tangencial W<sub>t</sub> = T/r = {T:.0f}/{r:.0f} = <b>{Wt:.0f} N</b>. "
 f"σ = K<sub>v</sub>·W<sub>t</sub>/(b·m·Y) = {Wt:.0f}/(25·3·0.309) = <b>{sig:.1f} MPa ≤ 15 MPa</b>, aunque un solo piñón cargue todo. "
 f"Si la carga se reparte entre los dos piñones baja a ≈{sig2:.1f} MPa. Cremallera (Y≈0.485): σ = {sig_r:.1f} MPa. "
 f"Fuerza radial W<sub>r</sub> = W<sub>t</sub>·tan 20° = {Wr:.0f} N; carga total en el diente W = {W:.0f} N.", B))
S.append(Paragraph("Por qué z = 18: 60° del hexágono equivalen a exactamente 3 dientes (360/18 = 20° por diente), así que los dos piñones quedan en fase "
 "en cualquier cara del hex y las dos cremalleras engranan igual sin ajuste fino. Con z ≥ 18 no hay socavado a 20° (mínimo ≈17.1). "
 f"Juego: la distancia entre centros se aumenta delta_a = j/(2·tan α) = {da:.2f} mm, lo que da j ≈ {j:.2f} mm (≥ 0.2). "
 "Se verificó en el CAD: 0.118 mm de holgura normal por flanco en toda la carrera, sin interferencia.", B))
S.append(Paragraph("3. Eje hexagonal 1/2\"", H2))
S.append(tbl([["Revisión", "Cálculo", "Resultado"],
 ["Torsión (diámetro inscrito 12.7 mm, Al 6061-T6)", f"τ = 16T/(πd<super>3</super>) = {tau_h:.1f} MPa; S<sub>sy</sub> = 0.577·276 = {Ssy:.0f} MPa", f"n ≈ {n_t:.1f}"],
 ["Flexión + torsión en el balero B3 (150 N en la perilla, a 52.6 mm del balero)", f"M = {Mb/1000:.2f} N·m; σ = {sig_b:.1f} MPa; Von Mises σ′ = √(σ² + 3τ²) = {sig_vm:.0f} MPa vs S<sub>y</sub> 276 MPa", f"n ≈ {n_vm:.1f}"],
 ["Por qué no se imprime un eje de Ø8", f"τ = 16T/(π·8<super>3</super>) = {tau8:.0f} MPa", "Muy por encima de lo que aguanta el PLA"]],
 [62*mm, 85*mm, 33*mm]))
S.append(Paragraph("Se calcula con Al 6061-T6, el caso más débil del eje que presta robótica; con 7075-T6 n ≈ 9 y con acero n ≥ 10. El par entra por las caras del hexágono a los piñones y al volante, sin pasadores ni prisioneros.", B))
S.append(Paragraph("4. Baleros y alojamientos", H2))
S.append(Paragraph(f"Diagrama de cuerpo libre del eje: balero interior B1 en X 10.6, balero de la tapa B3 en X 46.4 (L = {Lsp} mm), piñón en X 28.5 y perilla en X 99 (a = {aov} mm). "
 f"Por la perilla: R3 = F·(L + a)/L = {150*(Lsp+aov)/Lsp:.0f} N; por el piñón (un solo piñón cargado): W/2 = {W/2:.0f} N. Sumados en el mismo sentido: <b>R3 = {R3:.0f} N</b> contra C<sub>0</sub> = 2220 N (am-2986): "
 f"<b>n<sub>0</sub> ≈ {n_brg:.1f}</b>. Presión en el alojamiento de PLA = {p_h:.1f} MPa, contra ≈ 50 MPa a compresión. El alojamiento es Ø28.53 a presión, con la ceja apoyada en una cara plana.", B))
S.append(Paragraph("5. Avance y fuerza en el volante", H2))
S.append(tbl([["Concepto", "Valor"],
 ["Avance por vuelta π·d", f"{trav:.1f} mm"],
 ["Carrera 60 mm", f"{ang:.0f}° de volante"],
 ["Ventaja mecánica R/r", f"{MA:.2f} (fuerza en la broca = {MA:.2f} × fuerza en la mano)"],
 ["Mano necesaria para 30 N en la broca", f"{Fh30:.1f} N"]], [80*mm, 100*mm]))

S.append(Paragraph("6. Resortes de retorno", H2))
S.append(Paragraph(f"Peso móvil estimado: Dremel 8250 590 g + deslizador {m_sl:.0f} g + cremalleras {m_rk:.0f} g + dedo {m_dedo:.0f} g + riel ≈{m_rail} g + abrazadera P16 y buje P17 {m_mt:.0f} g ≈ <b>{m_tot:.0f} g = {Wmov:.1f} N</b>. "
 f"Con la fricción del MGN9H (~1 N) se fija como objetivo <b>F<sub>resortes</sub>(arriba) ≥ {Fobj:.0f} N en total (6 N por lado)</b>.", B))
S.append(Paragraph("<b>Cómo medir k</b>: cuelga el resorte de un clavo y mide con vernier su largo libre L0. Cuelga 1 L de agua (9.81 N) y mide L1; luego 2 L (19.62 N) y mide L2. "
 "La constante es k = 9.81/(L2 − L1) en N/mm. La tensión inicial es F<sub>i</sub> = 9.81 − k·(L1 − L0); si sale negativa, toma F<sub>i</sub> ≈ 0. "
 "Revisa también que el resorte regrese a L0 después de estirarlo el largo de trabajo (sin deformación permanente).", B))
S.append(Paragraph("<b>Anclajes</b>: arriba, un solo perno M3×12 por lado en la horquilla maciza de la tapa lateral (Z 210), con tuerca M3 alojada en la cara interior. Los inferiores van en la horquilla del deslizador (Z 125–175 en home, cada 5 mm). "
 "La distancia entre pernos en home es ajustable de 35 a 85 mm y la carrera agrega 60 mm de estiramiento. Se usa 1 resorte por lado.", B))
S.append(Paragraph("Fórmulas, con n resortes en serie por lado y k<sub>eq</sub> = k/n: F<sub>arriba</sub> = 2·[F<sub>i</sub> + k<sub>eq</sub>·(L<sub>home</sub> − L0<sub>total</sub>)]; "
 "F<sub>abajo</sub> = F<sub>arriba</sub> + 2·k<sub>eq</sub>·60; fuerza en el volante por los resortes abajo = F<sub>abajo</sub>·r/R.", B))
S.append(Spacer(1, 4))
S.append(tbl([["k (N/mm)", "Resortes por lado", "k<sub>eq</sub>", "L<sub>home</sub> para 12 N (mm)", "F arriba (N)", "F abajo (N)", "Estiramiento por resorte abajo (mm)", "Mano abajo (N)"]] + rows_s,
 [24*mm, 22*mm, 14*mm, 30*mm, 18*mm, 18*mm, 30*mm, 20*mm]))
S.append(Paragraph("<font color='#c0392b'><b>SUPUESTO</b></font>: k = 0.3 y 0.5 N/mm y F<sub>i</sub> = 1 N son valores ilustrativos hasta que midan los resortes reales; la tabla se rehace con los valores medidos. "
 "Con el perno superior fijo en Z 210 solo cabe 1 resorte por lado (L<sub>home</sub> ≤ 85 mm). Si con la k medida la mano abajo pasa de 25 N, usa un resorte más suave del kit o el agujero inferior más alto.", Bs))
S.append(Paragraph("7. Topes", H2))
S.append(tbl([["Tope", "Cómo funciona"],
 ["Arriba (home)", "La cara superior del dedo P09 (Z 130) toca la cara inferior del cabezal."],
 ["Profundidad ajustable", "Bloque P11 en la ranura lateral derecha del perfil (M5×16 + T-nut). Con el bloque de 12 mm el rango es de 0 a 48 mm de carrera."],
 ["Abajo (duro)", "Con el bloque retirado, el dedo toca la cara superior del socket P10 a los 60 mm."],
 ["Resistencia del dedo", f"300 N en la punta, brazo 62 mm, sección 16×30: σ = M/(b·h<super>2</super>/6) = {Fd*Ld/1000:.1f} N·m / {Zd:.0f} mm<super>3</super> = <b>{sig_d:.1f} MPa</b> vs PLA ≈ 50 MPa. Se imprime de costado para que el esfuerzo quede en el plano de capa."]],
 [42*mm, 138*mm]))
S.append(Paragraph("8. Riel MGN9H y volante", H2))
S.append(Paragraph(f"Caso extremo: 300 N en la broca a ≈55 mm del carro da un momento de cabeceo M<sub>P</sub> ≈ {Mmgn:.1f} N·m, contra M<sub>0Y</sub> = 18.6 N·m del catálogo HIWIN MGN09H (n<sub>0</sub> = {18.6/Mmgn:.2f}). Este caso ya es el máximo de una mano. "
 "<b>Advertencia</b>: no recargarse en el volante con la broca atorada. Al taladrar normal (30–50 N) el momento es de 2–3 N·m. "
 f"Rayos del volante (16×10 mm, PLA): 150 N a 40 mm de la raíz, flexión en el plano σ = {sig_s:.1f} MPa (n ≈ 3.5).", B))
S.append(Paragraph("9. Interferencias", H2))
S.append(Paragraph("Se revisaron en el CAD, por intersección de sólidos, en 7 posiciones de la carrera (0 a 60 mm cada 10 mm), con piñones, eje y volante girados según el avance y el Dremel 8250 con su abrazadera P16 y buje P17. "
 "No hay interferencias, salvo el contacto intencional del dedo con el bloque de tope. Las perillas giran en X 81–117 mm, fuera de toda pieza; el Dremel 8250 (244 × 54 × 47 mm) ocupa X ±27 y le quedan 5.5 mm libres contra el deslizador.", B))
S.append(Spacer(1, 6))
S.append(Table([[Image('/home/claude/prensa/out/render/05_corte_engrane.png', width=70*mm, height=76*mm),
                 Image('/home/claude/prensa/out/render/06_lateral_arriba.png', width=70*mm, height=76*mm)]], colWidths=[90*mm, 90*mm]))
S.append(Paragraph("Izquierda: engrane piñón–cremallera, con el cabezal derecho oculto. Derecha: vista lateral en posición arriba.", Bs))

# ================= V4 industrial
m4, z4, b4 = 2.0, 18, 16.0; r4 = m4*z4/2; Wt4 = T/r4; W4 = Wt4/math.cos(a)
sig4 = Wt4/(b4*m4*Y); St4 = 0.533*200 + 88.3; n4 = St4/sig4
I_r = math.cos(a)*math.sin(a)/2; sc4 = 191*math.sqrt(Wt4/(b4*(2*r4)*I_r)); nH4 = 1100/sc4
d4 = 12.0; aov4 = 42.0; Ms4 = 150*aov4; sb4 = 32*Ms4/(math.pi*d4**3); tb4 = 16*T/(math.pi*d4**3); vm4 = math.sqrt(sb4**2 + 3*(2*tb4)**2); ns4 = 655/vm4
Rr4 = 150*(84+42)/84 + W4*(42+22)/84; nb4 = 2360/Rr4
Ic = math.pi*30**4/64; Wc = math.pi*30**3/32; Mc50 = 50*120; th50 = math.degrees(Mc50*160/(200000*Ic)); Mc500 = Wt4*120; sc500 = Mc500/Wc
Mr4 = Wt4*0.05; nr4 = 36.3/Mr4; nr4n = 36.3/(50*0.05)
mmov4 = 1840; Fup4 = mmov4*9.81/1000 + 2; Th4 = Fup4*r4/1000; kt4 = 0.03; Tb4 = Th4 + kt4*(60/r4); Fh4 = Tb4/0.060
Ls4 = 200000*10*0.6**3/(12*kt4*1000); ss4 = 6*Tb4*1000/(10*0.6**2)
S.append(PageBreak())
S.append(Paragraph("10. V4 industrial: misma cinemática, en metal", H2))
S.append(Paragraph("Base de hierro gris fundido, columna Ø30 de acero cromado, cabezal de aluminio A356-T6 fundido y maquinado, dos piñones de acero 1045 m 2 con cuñas, cremalleras templadas, "
 "eje 4140, 2 baleros 6001-2RS, guía MGN12H, deslizador 6061-T6 en CNC con la abrazadera integrada, volante de zamak y resorte espiral de retorno. Mismo caso extremo: 150 N en la perilla de R = 60 mm.", B))
S.append(tbl([["Revisión", "Cálculo", "Resultado"],
 ["Engrane: flexión (Lewis)", f"r = {r4:.0f} mm → W<sub>t</sub> = {Wt4:.0f} N; σ = W<sub>t</sub>/(b·m·Y) = {Wt4:.0f}/(16·2·0.309) = {sig4:.1f} MPa; S<sub>t</sub> AGMA (grado 1, 200 HB) ≈ {St4:.0f} MPa", f"n ≈ {n4:.1f}"],
 ["Engrane: contacto (AGMA)", f"I = cos α·sen α/2 = {I_r:.3f} (cremallera); σ<sub>c</sub> = C<sub>p</sub>√(W<sub>t</sub>/(b·d·I)) = 191·√({Wt4:.0f}/(16·36·{I_r:.3f})) = {sc4:.0f} MPa; S<sub>c</sub> temple por inducción 50 HRC ≈ 1100 MPa", f"n<sub>H</sub> ≈ {nH4:.1f}"],
 ["Eje 4140 Ø12 (S<sub>y</sub> 655 MPa)", f"M = 150·{aov4:.0f} = {Ms4/1000:.1f} N·m → σ = {sb4:.1f} MPa; τ = {tb4:.1f} MPa × K<sub>t</sub> 2 del cuñero; σ′ = {vm4:.0f} MPa", f"n ≈ {ns4:.1f}"],
 ["Baleros 6001-2RS (C<sub>0</sub> 2360 N)", f"Volante: 150·(84+42)/84 = 225 N; piñón: {W4:.0f}·64/84 = {W4*64/84:.0f} N; R = {Rr4:.0f} N", f"n<sub>0</sub> ≈ {nb4:.1f}"],
 ["Columna Ø30 acero", f"I = {Ic:.0f} mm<super>4</super>; con 50 N a 120 mm: giro {th50:.4f}° (perfil 2020: 0.12°); con {Wt4:.0f} N: σ = {sc500:.1f} MPa", "≈ 17 veces más rígida"],
 ["Riel MGN12H (M<sub>0Y</sub> 36.3 N·m)", f"Abuso: {Wt4:.0f} N × 50 mm = {Mr4:.0f} N·m; uso normal (50 N): 2.5 N·m", f"n<sub>0</sub> ≈ {nr4:.2f} / {nr4n:.0f}"],
 ["Apriete del cabezal en la columna", "M8 a 20 N·m → F = T/(0.2·d) ≈ 12.5 kN; fricción 2·μ·F con μ = 0.15 ≈ 3.75 kN", "n ≈ 7 contra 500 N"],
 ["Resorte espiral de retorno", f"Peso móvil ≈ {mmov4/1000:.2f} kg + 2 N de fricción → T arriba = {Th4:.2f} N·m; k<sub>t</sub> = 0.03 N·m/rad; T abajo = {Tb4:.2f} N·m; fleje 10 × 0.6 mm, L = E·b·t³/(12·k<sub>t</sub>) ≈ {Ls4/1000:.1f} m; σ = 6T/(b·t²) = {ss4:.0f} MPa (SAE 1095, S<sub>ut</sub> ≈ 1900 MPa)", f"Mano al fondo ≈ {Fh4:.0f} N"],
 ["Avance", f"π·d = {math.pi*2*r4:.0f} mm por vuelta; 60 mm = {60/(math.pi*2*r4)*360:.0f}°; ventaja mecánica R/r = {R/r4:.2f}", "Más suave que la V3 (2.22)"]],
 [44*mm, 108*mm, 28*mm]))
S.append(Paragraph("Interferencias de la V4: revisadas por intersección de sólidos en 7 posiciones de la carrera (0 a 60 mm), sin choques; el piñón y la cremallera engranan sin traslape en toda la carrera.", B))
S.append(Table([[Image('/home/claude/prensa/deck/img/v4_hero.png', width=70*mm, height=78*mm), Image('/home/claude/prensa/deck/img/v4_engrane.png', width=58*mm, height=78*mm)]], colWidths=[90*mm, 90*mm]))
S.append(Paragraph("Izquierda: V4 industrial. Derecha: tren de engranes de acero (cabezal y deslizador en transparencia).", Bs))

doc = SimpleDocTemplate('/home/claude/prensa/out/Memoria_calculo_V3_V4.pdf', pagesize=letter, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm,
                        title="Memoria de cálculo V3 y V4", author="Equipo 3")
doc.build(S)
print(f"T={T} Wt={Wt:.1f} sig={sig:.2f} sig_r={sig_r:.2f} tau_h={tau_h:.2f} sig_b={sig_b:.2f} tau8={tau8:.1f} Pb={Pb:.0f} trav={trav:.1f} ang={ang:.0f} m={m_tot:.0f} sig_d={sig_d:.2f} sig_s={sig_s:.2f}")
for r_ in rows_s: print(r_)
