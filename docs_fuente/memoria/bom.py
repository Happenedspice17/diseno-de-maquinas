import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
info=json.load(open('/home/claude/prensa/out/piezas_info.json'))
wb=Workbook()
F=Font(name='Arial',size=10); FB=Font(name='Arial',size=10,bold=True,color='FFFFFF'); FT=Font(name='Arial',size=13,bold=True)
BLUE=Font(name='Arial',size=10,color='0000FF')
HDR=PatternFill('solid',fgColor='34495E'); YEL=PatternFill('solid',fgColor='FFF2CC'); GRY=PatternFill('solid',fgColor='EEEEEE')
th=Side(style='thin',color='BBBBBB'); BRD=Border(left=th,right=th,top=th,bottom=th)
def sheet(ws,title,headers,rows,widths,start=3):
    ws['A1']=title; ws['A1'].font=FT
    for j,h in enumerate(headers,1):
        c=ws.cell(row=start,column=j,value=h); c.font=FB; c.fill=HDR; c.alignment=Alignment(wrap_text=True,vertical='center',horizontal='center'); c.border=BRD
    for i,r in enumerate(rows):
        for j,v in enumerate(r,1):
            c=ws.cell(row=start+1+i,column=j,value=v); c.font=F; c.border=BRD
            c.alignment=Alignment(wrap_text=True,vertical='top')
    for j,w in enumerate(widths,1): ws.column_dimensions[chr(64+j)].width=w
    ws.freeze_panes=ws.cell(row=start+1,column=1)
    return start+1, start+len(rows)

# ---------- Piezas impresas
ws=wb.active; ws.title="Piezas impresas"
P=[("P01","Cabezal derecho","P01_cabezal_derecho",1,"PETG","Sobre la cara de unión X=0 (bolsa del piñón hacia arriba)",5,"40 % gyroid"),
("P02","Cabezal izquierdo (espejo, con ranuras de tuerca)","P02_cabezal_izquierdo",1,"PETG","Sobre la cara de unión X=0",5,"40 % gyroid"),
("P03","Tapa lateral derecha (balero exterior + horquilla superior)","P03_tapa_lateral_derecha",1,"PETG","Sobre la cara exterior (alojamiento del balero hacia arriba)",5,"40 % gyroid"),
("P04","Tapa lateral izquierda","P04_tapa_lateral_izquierda",1,"PETG","Sobre la cara exterior",5,"40 % gyroid"),
("P05","Placa del carro MGN9H","P05_placa_carro",1,"PETG","Plana, cara frontal abajo",5,"40 % gyroid"),
("P06","Piñón m3 z18 b25 (barreno hex 1/2\")","P06_pinon_m3z18_x2",2,"PA-GF","Plana (cara del engrane en la cama)",6,"60 % gyroid"),
("P07","Cremallera m3, 11 dientes, b25","P07_cremallera_m3_x2",2,"PA-GF","De canto: perfil del diente en el plano XY",6,"60 % gyroid"),
("P08","Deslizador","P08_deslizador",1,"PETG","Sobre la cara trasera del riel (Y=45)",5,"40 % gyroid"),
("P09","Dedo de tope","P09_dedo_tope",1,"PETG","De costado (esfuerzo de flexión en el plano de capa)",5,"40 % gyroid"),
("P10","Socket del perfil (perfil 10 mm atrás)","P10_socket_perfil",1,"PETG","De pie (bolsa del perfil hacia arriba)",5,"40 % gyroid"),
("P11","Bloque de tope de profundidad","P11_bloque_tope",1,"PETG","De costado (caja del M5 vertical)",5,"40 % gyroid"),
("P12","Collarín hex 1/2\"","P12_collarin_x3",3,"PETG","Plano",4,"30 % gyroid"),
("P13","Volante de 3 rayos R60","P13_volante",1,"PETG","Plano, cara exterior abajo (cajas de tuerca arriba)",6,"50 % gyroid"),
("P14","Perilla del volante","P14_perilla_x3",3,"PETG","De pie (redondeo arriba)",4,"30 % gyroid"),
("P15","Separador hex 1.2 mm","P15_separador_x4",4,"PETG","Plano",4,"30 % gyroid")]
H=["Código","Pieza","Archivo STL","Cant.","Material","Orientación de impresión","Perímetros","Relleno","Soportes","Tamaño de impresión X×Y×Z (mm)","Volumen sólido c/u (cm³)","Densidad (g/cm³)","Factor de llenado","Gramos c/u","Gramos total","Rendimiento (g/h)","Horas total (aprox.)","Notas"]
rows=[]
for code,name,f,q,mat,ori,per,inf in P:
    s=info[f]["size"]; v=info[f]["vol_cm3"]
    dens=1.25 if mat=="PA-GF" else 1.27
    fill=0.6 if mat=="PA-GF" else 0.5
    rate=15 if mat=="PA-GF" else 25
    note="Secar PA-GF 80 °C 8 h; boquilla endurecida (X2D). Insertos térmicos M3 en la cremallera." if mat=="PA-GF" else ""
    if code=="P06": note="Secar PA-GF 80 °C 8 h; boquilla endurecida. Marca de fase en una cara (los dos piñones iguales)."
    rows.append([code,name,f+".stl",q,mat,ori,per,inf,"No",f"{s[0]} × {s[1]} × {s[2]}",v,dens,fill,None,None,rate,None,note])
r0,r1=sheet(ws,"Prensa Dremel C2 — Piezas impresas (cama 220×220; todas caben)",H,rows,[7,34,28,6,9,34,10,11,9,18,12,10,10,10,10,11,11,40])
for r in range(r0,r1+1):
    ws[f"N{r}"]=f"=ROUND(K{r}*L{r}*M{r},0)"; ws[f"O{r}"]=f"=N{r}*D{r}"; ws[f"Q{r}"]=f"=ROUND(O{r}/P{r},1)"
    for c in "LMP": ws[f"{c}{r}"].font=BLUE
    for c in "NOQ": ws[f"{c}{r}"].font=F; ws[f"{c}{r}"].border=BRD
t=r1+1
ws[f"A{t}"]="TOTAL"; ws[f"A{t}"].font=Font(name='Arial',size=10,bold=True)
ws[f"D{t}"]=f"=SUM(D{r0}:D{r1})"
ws[f"O{t}"]=f"=SUM(O{r0}:O{r1})"; ws[f"Q{t}"]=f"=SUM(Q{r0}:Q{r1})"
ws[f"B{t+1}"]="PETG total (g)"; ws[f"O{t+1}"]=f'=SUMIF(E{r0}:E{r1},"PETG",O{r0}:O{r1})'
ws[f"B{t+2}"]="PA-GF total (g)"; ws[f"O{t+2}"]=f'=SUMIF(E{r0}:E{r1},"PA-GF",O{r0}:O{r1})'
for rr in (t,t+1,t+2):
    for c in "ABDOQ": ws[f"{c}{rr}"].font=Font(name='Arial',size=10,bold=True); ws[f"{c}{rr}"].fill=GRY
ws[f"A{t+4}"]="Supuestos (texto azul = editable): densidad PETG 1.27 y PA-GF 1.25 g/cm³; factor de llenado 0.5 (PETG 5 perímetros 40 %) y 0.6 (PA-GF 6 perímetros 60 %); rendimiento 25 g/h PETG y 15 g/h PA-GF en X2D con boquilla 0.4. Gramos y horas son estimaciones; el laminador da el valor real."
ws[f"A{t+5}"]="Ninguna pieza requiere soportes. Holguras ya incluidas en los STL: barrenos +0.3 mm, cajas +0.5 mm, insertos M3 Ø4.1, baleros Ø28.53 a presión, hex 13.0 entre caras."
for rr in (t+4,t+5): ws[f"A{rr}"].font=Font(name='Arial',size=9,italic=True)

# ---------- Tornillería
ws=wb.create_sheet("Tornillería")
T=[("Socket P10 → perfil 2020","M5×16",2,"T-nut M5",2,"","Pared 10 + labio 1.8 + T-nut 4.2 = 16"),
("Socket P10 → base","Originales",4,"—",0,"","Mismos barrenos Ø4.6 que el socket anterior"),
("Cabezal → perfil (ranura frontal)","M5×12",2,"T-nut M5",2,"","Pared 6 + 1.8 + 4.2 = 12; acceso por canal Ø10 desde el frente"),
("Cabezal → perfil (ranuras laterales)","M5×12",4,"T-nut M5",4,"","Pared 6 + 1.8 + 4.2 = 12; canal Ø10 desde el costado"),
("Unión mitades del cabezal","M3×20",4,"Tuerca M3",4,"","16 de plástico + tuerca 2.4; tuerca en ranura abierta arriba/abajo"),
("Placa del carro P05 → carro MGN9H","M3×8",4,"Rosca del carro",0,"","Placa 5 bajo cabeza + 3 en rosca del carro"),
("Placa del carro P05 → cabezal","M3×12",4,"Inserto M3",4,"","4.8 placa + 7.2 en inserto (barreno 9 prof.)"),
("Tapas laterales → cabezal","M3×16",8,"Inserto M3",8,"","7 tapa + 9 en inserto (barreno 10 prof.)"),
("Riel MGN9 → deslizador","M3×8",10,"Inserto M3",10,"","3 del riel + 5 en inserto (verificar caja del riel con vernier)"),
("Cremalleras P07 → deslizador","M3×20",8,"Inserto M3 (en cremallera)",8,"","13 deslizador + 7; ranura ±2 mm para sincronizar"),
("Dedo de tope P09 → deslizador","M4×20",3,"Tuerca M4",3,"","10 + 10; tuerca en ranura lateral"),
("Montaje Dremel 05 → deslizador","M5×20",2,"Tuerca M5",2,"","Brida 10 + 5; tuerca en ranura frontal"),
("Perillas P14 → volante","M5×20",3,"Tuerca M5",3,"","6 + 10 + tuerca 4"),
("Collarines P12 (prisionero)","M3×8",3,"Tuerca M3",3,"","Aprieta sobre una cara plana del hex"),
("Pernos de resortes","M3×16",4,"Tuerca M3",4,"","Horquilla 11 + tuerca 2.4; se mueven de barreno para ajustar precarga"),
("Bloque de tope P11","M5×16",1,"T-nut M5",1,"","Pared 10 + 1.8 + 4.2")]
H=["Unión","Tornillo","Cant.","Tuerca / inserto","Cant.","Largo (mm)","Verificación de largo (≤ 20 mm)"]
rows=[[a,b,c,d,e,None,g] for a,b,c,d,e,_,g in T]
r0,r1=sheet(ws,"Tornillería exacta (Allen cabeza cilíndrica; ningún tornillo > 20 mm)",H,rows,[36,12,7,24,7,11,62])
for r in range(r0,r1+1):
    ws[f"F{r}"]=f'=IFERROR(VALUE(MID(B{r},FIND("×",B{r})+1,3)),"—")'
sr=r1+3
ws[f"A{sr}"]="Totales por medida"; ws[f"A{sr}"].font=Font(name='Arial',size=11,bold=True)
items=[("M3×8","B"),("M3×12","B"),("M3×16","B"),("M3×20","B"),("M4×20","B"),("M5×12","B"),("M5×16","B"),("M5×20","B"),("Tuerca M3","D"),("Tuerca M4","D"),("Tuerca M5","D"),("Inserto M3","D"),("T-nut M5","D")]
for j,h in enumerate(["Elemento","Total"],1):
    c=ws.cell(row=sr+1,column=j,value=h); c.font=FB; c.fill=HDR
for i,(it,col) in enumerate(items):
    r=sr+2+i; ws[f"A{r}"]=it; ws[f"A{r}"].font=F
    if col=="B": ws[f"B{r}"]=f'=SUMIF($B${r0}:$B${r1},A{r},$C${r0}:$C${r1})'
    else: ws[f"B{r}"]=f'=SUMIF($D${r0}:$D${r1},A{r}&"*",$E${r0}:$E${r1})'
    ws[f"B{r}"].font=F
tot_rows={it:sr+2+i for i,(it,_) in enumerate(items)}

# ---------- Componentes
ws=wb.create_sheet("Componentes")
C=[("Eje hexagonal 1/2\" (FRC, aluminio o acero)","1 pza cortada a 185 mm",1,"Tienes","Cortar a 185 mm y desbarbar; ambas puntas iguales (volante izquierdo o derecho)"),
("Balero hex 1/2\" bridado (REV-21-1915 / AndyMark am-2986 / WCP)","OD 28.58, ancho 7.94, ceja Ø31.12 × 1.59",4,"Tienes","2 en el bloque central (ceja hacia fuera), 2 en las tapas laterales (ceja hacia dentro)"),
("Riel MGN9 200 mm + carro MGN9H","Riel 9×6.5, paso 20; carro 20×39.9, H 10, M3 15×16",1,"Tienes (comprado)","Verificar medidas con vernier"),
("Perfil 2020 × 295 mm","—",1,"Conservado","Se recorre 10 mm hacia atrás en el socket nuevo P10"),
("Base de triplay","—",1,"Conservada","Sin cambios"),
("Montaje Dremel 3/4\"-12 (pieza 05)","—",1,"Conservado","Mismos 2 barrenos M5 a X ±18, Y 32"),
("Resortes de extensión del kit","7×51, 8.5×47, 8×44.5, 8×28.5, 4×79.5",4,"Tienes","2 a 4 piezas (1 o 2 en serie por lado). Medir constante k antes de elegir"),
("Dremel 3000","190 × 50 × 45 mm, 550 g",1,"Tienes","—")]
sheet(ws,"Componentes comprados / conservados",["Componente","Especificación","Cant.","Estado","Nota"],[list(c) for c in C],[48,40,7,18,60])

# ---------- Inventario vs compra
ws=wb.create_sheet("Inventario vs compra")
INV=[("M3×8",20),("M3×12",20),("M3×16",20),("M3×20",20),("M4×20",12),("M5×12",8),("M5×16",8),("M5×20",8),("Tuerca M3",90),("Tuerca M4",50),("Tuerca M5",40),("Inserto M3",None),("T-nut M5",None)]
H=["Elemento","Necesario","Tengo (kit)","Faltante","Acción"]
rows=[[it,None,have,None,None] for it,have in INV]
r0,r1=sheet(ws,"Inventario vs compra (texto azul = cantidad que tienes; editar)",H,rows,[16,12,14,12,52])
for i,(it,have) in enumerate(INV):
    r=r0+i
    ws[f"B{r}"]=f"='Tornillería'!B{tot_rows[it]}"; ws[f"B{r}"].font=Font(name='Arial',size=10,color='008000')
    ws[f"C{r}"].font=BLUE
    if have is None:
        ws[f"C{r}"].fill=YEL
        ws[f"C{r}"].comment=Comment("Verificar cuántos tienes y escribir aquí.","Claude")
        ws[f"D{r}"]=f'=IF(C{r}="","?",MAX(0,B{r}-C{r}))'
        ws[f"E{r}"]=f'=IF(C{r}="","Verificar cantidad que tienes (se necesitan "&B{r}&")",IF(D{r}>0,"Comprar "&D{r},"OK"))'
    else:
        ws[f"D{r}"]=f"=MAX(0,B{r}-C{r})"; ws[f"E{r}"]=f'=IF(D{r}>0,"Comprar "&D{r},"OK")'
    for c in "DE": ws[f"{c}{r}"].font=F
n=r1+2
notes=["Conclusión: no hay que comprar nada, salvo que falten insertos M3 o T-nuts M5.",
"Los 608ZZ ya no se usan: se sustituyeron por baleros hex 1/2\" (aprobado por el usuario) porque un eje impreso Ø8 no aguanta el par.",
"Cantidades del kit tomadas del inventario que indicó el usuario (kit AIMUNOK M2–M5 en 8/12/16/20 mm)."]
for i,t_ in enumerate(notes): ws[f"A{n+i}"]=t_; ws[f"A{n+i}"].font=Font(name='Arial',size=10,bold=(i==0))

# ---------- Piezas retiradas
ws=wb.create_sheet("Piezas retiradas")
R=[("02","Soporte del perfil (con carro MGN12H)","Lo sustituyen el cabezal P01/P02, las tapas P03/P04 y la placa P05"),
("03","Deslizador anterior","Lo sustituye el deslizador P08 (con cremalleras P07)"),
("04","Tapa portacable","No se usa"),
("01","Socket del perfil","Se reimprime como P10, con el perfil 10 mm más atrás"),
("09","Mango, empuñaduras, rodillos 608 y resortes viejos","Los sustituyen el volante P13, las perillas P14 y los anclajes nuevos")]
sheet(ws,"Piezas del diseño anterior que se retiran",["Pieza ant.","Descripción","Sustituida por / motivo"],[list(r) for r in R],[10,46,64])
wb.save('/home/claude/prensa/out/BOM_Prensa_Dremel_C2.xlsx')
print("ok")
