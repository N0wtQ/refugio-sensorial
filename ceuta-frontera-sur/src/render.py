import numpy as np, math, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1920,1080,24
DUR=450.0
TILE=(-6.33,35.11,-5.09,36.13)
DET=(-5.42,35.84,-5.20,35.97)
CEUTA=(-5.3187,35.8894)
TARAJAL=(-5.3251,35.8985)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
from functools import lru_cache
@lru_cache(None)
def F(p,s): return ImageFont.truetype(p,s)
WHITE=(242,245,246); AMBER=(255,190,85); BLUE=(46,112,206)

def stretch(a):
    lo,hi=np.percentile(a,[2,99.6])
    b=np.clip((a-lo)/(hi-lo),0,1)**(1/1.6)
    return b
PLATES={}
def plate(name):
    if name not in PLATES:
        a=stretch(np.load("plates.npz")[name])
        PLATES[name]=a
    return PLATES[name]
BOX={"overview":TILE,"d2021":DET,"dpre":DET,"dpost":DET}

def grade_grey(img, amount):
    # img float 0..1 HxWx3 -> desaturate toward cool silver
    lum=0.3*img[...,0]+0.59*img[...,1]+0.11*img[...,2]
    lum=np.clip((lum-0.5)*1.12+0.5,0,1)
    tone=np.stack([lum*0.92,lum*0.96,lum*1.0],-1)
    return img*(1-amount)+tone*amount

def view_img(name, view):
    """view=(lon0,lat0,lon1,lat1) -> 1920x1080 float array via affine sampling of plate"""
    a=plate(name); h,w=a.shape[:2]
    pl0,pa0,pl1,pa1=BOX[name]
    # output px (u,v) -> lon = lon0 + u/W*(lon1-lon0); lat = lat1 - v/H*(lat1-lat0)
    lon0,lat0,lon1,lat1=view
    sx=(lon1-lon0)/W; sy=(lat1-lat0)/H  # deg per output px
    # input px x = (lon-pl0)/(pl1-pl0)*w ; y = (pa1-lat)/(pa1-pa0)*h
    ax=sx/(pl1-pl0)*w; cx=(lon0-pl0)/(pl1-pl0)*w
    ay=sy/(pa1-pa0)*h; cy=(pa1-lat1)/(pa1-pa0)*h
    im=Image.fromarray((a*255).astype(np.uint8))
    out=im.transform((W,H),Image.AFFINE,(ax,0,cx,0,ay,cy),resample=Image.BILINEAR,fillcolor=(0,0,0))
    return np.asarray(out).astype(np.float32)/255.0

def to_px(lon,lat,view):
    lon0,lat0,lon1,lat1=view
    return ((lon-lon0)/(lon1-lon0)*W, (lat1-lat)/(lat1-lat0)*H)

def ease(x): return 0.5-0.5*math.cos(math.pi*min(max(x,0),1))
def logi(a,b,k): return math.exp(math.log(a)+(math.log(b)-math.log(a))*k)
def cam(v0,v1,k):
    """interpolate two views (lon,lat box centre + width) in log space"""
    c0=((v0[0]+v0[2])/2,(v0[1]+v0[3])/2); c1=((v1[0]+v1[2])/2,(v1[1]+v1[3])/2)
    w0=v0[2]-v0[0]; w1=v1[2]-v1[0]
    w=logi(w0,w1,k); cx=c0[0]+(c1[0]-c0[0])*k; cy=c0[1]+(c1[1]-c0[1])*k
    h=w*H/W*(90.0/111.0)
    return (cx-w/2,cy-h/2,cx+w/2,cy+h/2)
def box_from_center(c,w):
    h=w*H/W*(90.0/111.0); return (c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2)

# ---------- drawing helpers ----------
def line(d,p0,p1,col=WHITE,w=2,halo=True):
    if halo: d.line([p0,p1],fill=(6,10,13),width=w+3)
    d.line([p0,p1],fill=col,width=w)
def reticle(d,c,size,col=WHITE,ticks=True):
    x,y=c; s=size
    for dx,dy in [(-1,-1),(1,-1),(-1,1),(1,1)]:
        x0=x+dx*s; y0=y+dy*s
        line(d,(x0,y0),(x0-dx*s*0.45,y0),col); line(d,(x0,y0),(x0,y0-dy*s*0.45),col)
    if ticks:
        line(d,(x-s*1.5,y),(x-s*0.3,y),col); line(d,(x+s*0.3,y),(x+s*1.5,y),col)
        line(d,(x,y-s*1.5),(x,y-s*0.3),col); line(d,(x,y+s*0.3),(x,y+s*1.5),col)
def text(d,xy,s,font,col=WHITE,anchor="la"):
    d.text((xy[0]+2,xy[1]+2),s,font=font,fill=(6,10,13),anchor=anchor)
    d.text(xy,s,font=font,fill=col,anchor=anchor)
def card(d,x,y,title,value,src,accent=False):
    text(d,(x,y),title,F(MONO,20),(170,176,178))
    text(d,(x,y+26),value,F(FONTB,40),AMBER if accent else WHITE)
    if src: text(d,(x,y+78),src,F(MONO,18),(150,156,158))
def subtitle(d,s):
    fnt=F(FONT,30)
    tw=d.textlength(s,font=fnt)
    x=70; y=H-120
    d.rectangle([x-20,y-14,x+tw+40,y+46],fill=(7,11,14))
    d.line([(x-20,y-14),(x-20,y+46)],fill=WHITE,width=2)
    text(d,(x,y),s,fnt)
def footer(d,s):
    text(d,(70,H-40),s,F(MONO,18),(150,156,158))
def altitude(d,txt):
    text(d,(W-70,70),txt,F(MONO,22),(190,196,198),anchor="ra")
def scalebar(d,km_per_px):
    L=5.0; px=L/km_per_px
    d.line([(W-70-px,H-84),(W-70,H-84)],fill=WHITE,width=3)
    text(d,(W-70,H-74),f"{L:g} km",F(MONO,20),WHITE,anchor="ra")

# ---------- scene definitions ----------
def scene_of(t):
    if t<40: return 1
    if t<100: return 2
    if t<160: return 3
    if t<220: return 4
    if t<290: return 5
    if t<350: return 6
    if t<410: return 7
    return 8

SUBS={
1:["Ceuta es una ciudad autónoma española de unos 85.000 habitantes.","Tiene 18,5 kilómetros cuadrados y está en la costa norte de África.","Junto a Melilla, es una de las dos fronteras terrestres de España con África."],
2:["La frontera de Ceuta combina valla, espigón y mar.","El espigón del Tarajal se adentra en el agua: el mar también es camino."],
3:["Las personas que llegan a Ceuta vienen de orígenes diversos.","Ninguna de estas rutas es nueva. Cambian su volumen y su organización."],
4:["En mayo de 2021, miles de personas entraron en Ceuta en dos días.","Interior sitúa la cifra en torno a 10.000. No hay balance oficial definitivo."],
5:["El 29 de julio de 2026, el CNI detectó llamamientos en redes para entrar en Ceuta.","Los días 30 y 31 entró una cifra masiva. Las fuentes no coinciden en el total."],
6:["El rechazo en frontera permite devolver de inmediato a quien intenta cruzar.","Los menores no acompañados tienen protección específica: el Estado asume su tutela."],
7:["Detrás de las cifras hay personas. Los centros se saturan en los picos de llegada.","La convivencia en los barrios depende de la información y de los servicios."],
8:["Ceuta es un punto pequeño en el mapa y un lugar donde se cruzan frontera, derechos y geopolítica.","La investigación sigue abierta."],
}

def frame(t):
    s=scene_of(t)
    img=None; d=None
    if s==1:
        k=ease(min(t/35,1))
        v=cam(box_from_center((-5.71,35.62),1.0),box_from_center(CEUTA,0.22),k)
        img=view_img("overview",v); img=grade_grey(img,0.0)
        if t>=35:  # scanner swap to detail plate
            sc=min((t-35)/5,1); v2=box_from_center(CEUTA,0.22)
            imgD=view_img("dpost",v2)
            y=int(sc*H); img=np.concatenate([imgD[:y],img[y:]],0)
            if y>0: img[max(y-2,0):y]=img[max(y-2,0):y]*0.6+0.4
        v_end=cam(box_from_center((-5.71,35.62),1.0),box_from_center(CEUTA,0.22),1.0)
    elif s==2:
        k=ease((t-40)/60)
        v=cam(box_from_center(CEUTA,0.22),box_from_center(TARAJAL,0.06),k)
        img=view_img("dpost",v); img=grade_grey(img,0.0)
    elif s==3:
        k=ease((t-100)/60)
        v=cam(box_from_center(TARAJAL,0.06),box_from_center(CEUTA,0.45),k)
        img=view_img("overview",v); img=grade_grey(img,0.55)
    elif s==4:
        ph=t-160
        if ph<28: name,vw="d2021",box_from_center(CEUTA,0.22)
        else: name,vw="dpre",box_from_center(CEUTA,0.22)
        img=view_img(name,vw); img=grade_grey(img,0.8)
    elif s==5:
        ph=t-220
        img=view_img("dpost",box_from_center(CEUTA,0.22)); img=grade_grey(img,0.0)
    elif s==6:
        img=view_img("overview",box_from_center(CEUTA,0.6)); img=grade_grey(img,0.95)
    elif s==7:
        img=view_img("dpost",box_from_center(CEUTA,0.16)); img=grade_grey(img,0.9)
    else:
        k=ease((t-410)/40)
        v=cam(box_from_center(CEUTA,0.16),box_from_center((-5.71,35.62),1.0),k)
        img=view_img("overview",v); img=grade_grey(img,0.4*(1-k))
    base=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8))
    d=ImageDraw.Draw(base)
    if s==1:
        k=ease(min(t/35,1)); v=cam(box_from_center((-5.71,35.62),1.0),box_from_center(CEUTA,0.22),k)
        altitude(d,f"ALT {int(max(1,(1-k)*1300+ 30))} KM"); scalebar(d,0.5*(1-k)+0.02)
        v=cam(box_from_center((-5.71,35.62),1.0),box_from_center(CEUTA,0.22),k)
        text(d,(70,70),"ESTRECHO DE GIBRALTAR",F(FONTB,44),WHITE)
        text(d,(70,122),"VISTA CENITAL · SENTINEL-2",F(MONO,20),(170,176,178))
        if t>=20:
            x,y=to_px(*CEUTA,box_from_center(CEUTA,0.22)) if False else (W/2,H/2)
            cp=to_px(*CEUTA,v)
            reticle(d,cp,60,AMBER)
            card(d,cp[0]+120,cp[1]-90,"CEUTA · 35°53′N 5°19′W","POBLACIÓN ≈ 85.000","INE · pendiente de confirmar")
        if t>=30:
            card(d,cp[0]+120,cp[1]+60,"SUPERFICIE","18,5 km²","INE · pendiente de confirmar")
    elif s==2:
        k=ease((t-40)/60); v=cam(box_from_center(CEUTA,0.22),box_from_center(TARAJAL,0.06),k)
        px=to_px(*TARAJAL,v); altitude(d,"ALT 6 KM"); scalebar(d,0.02)
        text(d,(70,70),"EL TARAJAL",F(FONTB,60),WHITE); text(d,(70,140),"FRONTERA CON MARRUECOS · POSICIÓN APROXIMADA",F(MONO,20),(170,176,178))
        # perimeter line (approx), on land
        a=to_px(-5.3251,35.8985,v); b=to_px(-5.3420,35.8800,v)
        if t>=50: line(d,a,b,WHITE,2)
        if t>=55: text(d,(b[0]-260,b[1]+10),"valla (trazado aproximado)",F(MONO,20),WHITE)
        if t>=60: reticle(d,px,36,AMBER)
        if t>=65: card(d,W*0.60,H*0.22,"PERÍMETRO","valla · espigón · mar","Tres capas de control")
        if t>=75: text(d,(px[0]+60,px[1]-50),"espigón del Tarajal",F(MONO,20),AMBER)
    elif s==3:
        k=ease((t-100)/60); v=cam(box_from_center(TARAJAL,0.06),box_from_center(CEUTA,0.45),k)
        altitude(d,"ALT 40 KM"); scalebar(d,0.05)
        text(d,(70,70),"RUTAS MIGRATORIAS",F(FONTB,52),WHITE)
        text(d,(70,128),"Flechas ilustrativas · no representan volúmenes",F(MONO,20),(170,176,178))
        c=to_px(*TARAJAL,v)
        routes=[((-0.2,0.95),"MARRUECOS (NORTE)"),((-0.05,-0.2),"ÁFRICA SUBSAHARIANA · VÍA MARRUECOS"),((1.1,0.4),"ARGELIA")]
        for i,(p,lab) in enumerate(routes):
            if t>=105+i*12:
                tgt=c
                start=(W*(p[0]+0.5)/1.0 if False else W*(0.5+p[0]*0.5), H*(0.5-p[1]*0.5))
                line(d,start,(tgt[0],tgt[1]),AMBER if i==0 else WHITE,3)
                text(d,(start[0]+10,start[1]-30),lab,F(MONO,22),WHITE)
        if t>=125: reticle(d,c,30,WHITE,False)
        if t>=140: card(d,70,H-300,"RUTA MARÍTIMA DEL ESTRECHO","una de las más mortales del Mediterráneo occidental","fuente pendiente: OIM o Caminando Fronteras")
    elif s==4:
        ph=t-160
        if ph<28:
            lab="13 MAY 2021 · SENTINEL-2"; sub="Antes de la entrada del 17–18 de mayo: la imagen no muestra la entrada"
            card(d,W*0.62,H*0.25,"ENTRADAS (MAYO 2021)","~10.000","Interior, citado por El Faro de Ceuta · rango 8.000–12.000+")
            if ph>12: card(d,W*0.62,H*0.25+150,"APDHA","14.288","Ceuta y Melilla, 2021 · El Faro de Ceuta")
        else:
            lab="16 JUL 2026 · SENTINEL-2"; sub="Antes del asalto del 30–31 de julio"
        # scan line from previous to current frame
        text(d,(70,70),lab,F(MONO,30),WHITE); text(d,(70,114),sub,F(MONO,20),(170,176,178))
        if 26<=ph<=32:
            y=int((ph-26)/6*H); line(d,(0,y),(W,y),AMBER,3,False)
    elif s==5:
        ph=t-220
        altitude(d,"ALT 6 KM"); scalebar(d,0.02)
        text(d,(70,70),"2 AGO 2026 · SENTINEL-2",F(MONO,28),WHITE)
        text(d,(70,108),"Imagen posterior al asalto. Cifras según la fuente indicada.",F(MONO,20),(170,176,178))
        cards=[("29 JUL · ALERTA","CNI · dos grupos, 180.000 seguidores","Diario de Tarragona"),
               ("30–31 JUL · ENTRADA","50.000 en una noche","Interior, citado por Maldita"),
               ("RETORNOS · 1 AGO","~69.500 a Marruecos","EFE"),
               ("FALLECIDOS","18 · portavoz de Interior (31 JUL)","Maldita"),
               ("FALLECIDOS","72 · delegado del Gobierno (2 AGO)","Maldita"),
               ("DESPLIEGUE","2 fragatas + refuerzo de efectivos","Euronews · 7 AGO"),
               ("JUDICIAL","Audiencia Nacional · posible ataque a la integridad territorial","Poder Judicial")]
        for i,(a,b,c) in enumerate(cards):
            if ph>=4+i*8:
                x=W*0.56; y=H*0.2+i*100
                text(d,(x,y),a,F(MONO,17),(170,176,178))
                text(d,(x,y+22),b,F(FONTB,27),AMBER if i in (1,4) else WHITE)
                text(d,(x,y+56),c,F(MONO,16),(150,156,158))
        if ph>=50: text(d,(W*0.56,H*0.2+7*100),"Cifras de 72.000 y 60.000 no localizadas en fuentes primarias.",F(MONO,16),(150,156,158))
        if ph>=60:
            reticle(d,(W*0.30,H*0.52),80,AMBER)
    elif s==6:
        text(d,(70,70),"MARCO LEGAL Y HUMANITARIO",F(FONTB,52),WHITE)
        cards=[("RECHAZO EN FRONTERA","LO 4/2015, art. 23","Ley vigente · revisión jurídica pendiente"),
               ("TEDH · N.D. Y N.T. C. ESPAÑA","Sentencia de 2020","En ese caso no apreció violación · debate abierto"),
               ("MENORES NO ACOMPAÑADOS","LO 1/1996 de protección del menor","El Estado asume la tutela"),
               ("CETI","capacidad 512 plazas","Dato sin verificar · Min. Inclusión"),
               ("DESCLASIFICACIÓN","15 días desde 27 OCT 2026","Euronews · estado por verificar")]
        for i,(a,b,c) in enumerate(cards):
            if t-290>=4+i*8:
                x=70; y=H*0.22+i*120
                text(d,(x,y),a,F(MONO,20),(170,176,178)); text(d,(x,y+26),b,F(FONTB,38),WHITE); text(d,(x,y+72),c,F(MONO,18),(150,156,158))
    elif s==7:
        text(d,(70,70),"IMPACTO HUMANO Y CONVIVENCIA",F(FONTB,52),WHITE)
        card(d,70,H*0.25,"CIUDAD","85.000 habitantes","INE · pendiente de confirmar")
        card(d,70,H*0.25+150,"CENTROS","saturación en los picos de llegada","Sin datos de archivo aún · material pendiente")
        card(d,70,H*0.25+300,"CONVIVENCIA","pendiente de entrevistas","No se incluyen testimonios inventados")
    else:
        ph=t-410
        text(d,(70,70),"CEUTA · FRONTERA, DERECHOS Y GEOPOLÍTICA",F(FONTB,54),WHITE)
        if ph>=12: text(d,(70,140),"La investigación sigue abierta.",F(MONO,26),AMBER)
        if ph>=20:
            text(d,(70,H-170),"Contains modified Copernicus Sentinel data (2021, 2026) · Sentinel-2 L2A, AWS open data",F(MONO,18),(170,176,178))
            text(d,(70,H-140),"Fuentes: Poder Judicial · Diario de Tarragona · Maldita · Euronews · EFE · El Faro de Ceuta · Demócrata",F(MONO,16),(150,156,158))
    # subtitles
    sub_list=SUBS.get(s,[])
    if sub_list:
        s0={1:0,2:40,3:100,4:160,5:220,6:290,7:350,8:410}[s]; span={1:40,2:60,3:60,4:60,5:70,6:60,7:60,8:40}[s]
        idx=min(int((t-s0)/(span/len(sub_list))),len(sub_list)-1)
        subtitle(d,sub_list[idx])
    footer(d,"Satellite Briefing · fuentes en pantalla · cifras no verificadas marcadas")
    return np.asarray(base)

if __name__=="__main__":
    n=int(sys.argv[1]) if len(sys.argv)>1 else 1
    if n>0:
        for i,tt in enumerate([5,20,50,100,130,180,240,300,380,430]):
            Image.fromarray(frame(tt)).save(f"f_{tt}.png")
        print("stills ok")
