"""Generate the Claude Slides deck files (project/deck.json, deck.css, slides/*.html)
and presentation/endsem/SPEAKER_NOTES.md from one content list."""
import json, math, os, html

import os
ROOT = os.path.dirname(os.path.abspath(__file__))  # writes ./project/
REPO = "/home/user/fyp-mimo-antenna-metasurface"
os.makedirs(ROOT + "/project/slides", exist_ok=True)

B = {  # uploaded assets
 "logo":"9b6bb15c3ebe7ec4922a3cacb72ec8fe","concept":"5b344db694af610756f728c44d8959c2",
 "geometry":"81e96112b69b7b5814dbab708aa08067","final":"367f2ba7fc7e84cb69eb71cafc8b3a17",
 "lg":"acd5f1d6600410e769682d960e5672be","r":"acb926422f545f58ddd35fa729975704",
 "mstop":"21a28a0b48d84e0afcf0b980c89fbb8d","mscell":"751ffc306c4f28a0d8956723e5abdc03",
 "phase":"330e18f67ff0017db8bd4cfe846ac42b","stackup":"66f227f099039c7a801bb96868cb6e84",
 "s11single":"52d7a0819fe99e32b1d0fa51eeccf154","dirsingle":"3c096c6de766bf3fa6781d894a9a4c9c",
 "gap":"af26fdb9c15f024373434b8506a0f467","p2s11":"649b9cb6252304d22a71a01199453b60",
 "p2s21":"d3077584b1676b420c223e8c647dbe4c","p2ecc":"fe338b8867219e32fa0a1ad96a3af9bf",
 "assembled":"3e116dc05b2870b583efbcfc7b0c5856","board":"ecb64b63c6c042512080e285ffd15a94",
 "meta":"0fe4a8bd931d13d23f4bf7478f8bf4c0","patwo":"7124ad9d64dfce70ce3cda338c8d1424",
 "patw":"603fe6d0f9591c8b89f48b55c888fe8a","gain":"d26ba744d42107a6ee4c86979275e9a7",
 "page1":"e2df83e1a5ac4e6a46d9787d7ee0576c",
}
def src(k): return f"/_blob/{B[k]}"

PAPER="#F3F1EA"; INK="#15171C"; BLUE="#2340D9"; ORANGE="#C8431D"; NIGHT="#0B1638"

# ---------- shared pieces ----------
def motif():
    paths=[]
    for k in range(1,7):
        a=80*k; d=[]
        for i in range(0,361,6):
            t=math.radians(i); r=a*(0.55+0.45*math.cos(t))**1.6+a*0.18
            d.append(f"{'L' if i else 'M'}{r*math.sin(t):.0f} {-r*math.cos(t):.0f}")
        paths.append(f'<path d="{" ".join(d)}Z"/>')
    circ="".join(f'<circle r="{100*k}" stroke-dasharray="3 9"/>' for k in range(1,6))
    return ('<svg class="motif" aria-label="" viewBox="-550 -550 1100 1100" width="1100" height="1100">'
            f'<g fill="none" stroke="{BLUE}" stroke-width="2">{"".join(paths)}{circ}</g></svg>')

def ruler(band, label, width=1664, dark=False):
    a,b=band; F0,F1=1,15
    x=lambda f:(min(max(f,F0),F1)-F0)/(F1-F0)*width
    ink="#EEF0F7" if dark else INK; mut="#9AA6C8" if dark else "#5E6472"; bc="#8FA3FF" if dark else BLUE
    s=[f'<svg aria-label="frequency ruler, {html.escape(label)}" viewBox="0 0 {width} 30" width="{width}" height="30">']
    s.append(f'<rect x="{x(3.1):.1f}" y="2" width="{x(10.6)-x(3.1):.1f}" height="12" rx="3" fill="none" stroke="{mut}" stroke-dasharray="4 4"/>')
    s.append(f'<rect x="{x(a):.1f}" y="2" width="{max(x(b)-x(a),6):.1f}" height="12" rx="3" fill="{bc}"/>')
    s.append(f'<line x1="0" y1="20" x2="{width}" y2="20" stroke="{ink}" stroke-width="1.5"/>')
    f=1.0
    while f<=15.001:
        maj=abs(f-round(f))<1e-6
        s.append(f'<line x1="{x(f):.1f}" y1="20" x2="{x(f):.1f}" y2="{30 if maj else 25}" stroke="{ink if maj else mut}" stroke-width="{1.5 if maj else 1}"/>')
        f+=0.5
    s.append('</svg>')
    labs="".join(f'<p class="rl" style="left:{x(v)-20:.0f}px">{v}</p>' for v in (1,5,10,15))
    return (f'<div class="ruler{" rdark" if dark else ""}" style="width:{width}px">{"".join(s)}{labs}'
            f'<p class="rlab" style="width:{width-160}px">{html.escape(label)}</p><p class="rghz">GHz</p></div>')

def card(k, w, h, alt, cap=None, fit="contain", pad=0, extra=""):
    c=f'<p class="cap">{cap}</p>' if cap else ""
    return (f'<div class="card" style="width:{w}px;height:{h}px{extra}">'
            f'<img src="{src(k)}" alt="{html.escape(alt)}" style="position:absolute;left:{pad}px;top:{pad}px;width:{w-2*pad}px;height:{h-2*pad}px;object-fit:{fit}">{c}</div>')

def stat(big, small, cls=""):
    return f'<div class="stat"><p class="sb {cls}">{big}</p><p class="ss">{small}</p></div>'
def ft(a,b): return f'<span class="was">{a}</span> → <span class="now">{b}</span>'

def finds(rows, size=30):
    out=[]
    for k,t,o in rows:
        out.append(f'<div class="frow"><p class="fk{" fo" if o else ""}">{k}</p><p class="ft" style="font-size:{size}px">{t}</p></div>')
    return '<div class="finds">'+"".join(out)+'</div>'

SLIDES=[]
def add(id, cls, body, band, label, notes, section=None, ruler_w=1664, dark=False, motif_on=True):
    SLIDES.append(dict(id=id,cls=cls,body=body,band=band,label=label,notes=notes,section=section,rw=ruler_w,dark=dark,motif=motif_on))

# ---------- slides ----------
add("cover","dark split",f'''
<div class="art"><img src="{src('assembled')}" alt="CST model of the two-port antenna behind the patch metasurface" style="width:860px;height:1080px;object-fit:cover"></div>
<div class="tl">
<img src="{src('logo')}" alt="NIT Silchar logo" style="width:112px;height:112px;border-radius:56px;background:{PAPER}">
<h1 class="title">Wideband MIMO antenna with <i class="hl">metasurface</i></h1>
<p class="sub">B.Tech final-year project · end-semester review · 2026–27</p>
<div class="team"><p class="tm">Chanswarang Boro 2314143<br>Nishit Baishya 2314088<br>Anushka Dam 2314115<br>Sanjana 2314060</p>
<p class="tm">Dr. Ujjal Chakraborty, supervisor<br>Associate Professor<br>Mr. Sovan Bhattacharya, co-guide<br>PhD Scholar</p></div>
</div>''',(1.74,15),"two-port MIMO, 1.74–15 GHz",
"Good morning. We are presenting our final-year project, a wideband MIMO antenna with a metasurface. In the next ten minutes we cover the single antenna we designed in phase one, what went wrong with the first metasurface, and the two-port MIMO antenna of paper two. All results are simulations in CST Studio Suite.",
section="Why we did this and how", ruler_w=808, dark=True, motif_on=False)

add("why","",f'''
<h2>A printed monopole radiates both ways. <i class="hl">A surface behind it</i> can change that.</h2>
<div class="row" style="gap:64px;align-items:center">
{card('concept',600,520,'Sketch: a monopole alone radiates front and back; with a reflector the back lobe turns forward','concept sketch',pad=16)}
<div class="col" style="width:960px;gap:36px">
{stat('Wideband','One antenna for the whole UWB range, 3.1–10.6 GHz and beyond.')}
{stat('MIMO','Several antennas on one board carry more data with no extra power, if they stay matched and weakly coupled.')}
{stat('Metasurface','A board of small repeated metal cells. A plain metal plate must sit about λ/4 away; a metasurface is meant to work much closer.')}
</div></div>''',(3.1,10.6),"UWB 3.1–10.6 GHz",
"Three words explain the project. Wideband means one antenna covers the whole UWB range. MIMO means two or more antennas on one board, which gives more data without more power, as long as they stay matched and do not couple. The problem is that a printed monopole radiates to the front and the back, so its gain is low. A metal plate behind it fixes that only when it is about a quarter wavelength away, which makes the antenna thick. A metasurface is supposed to do the same job from much closer.")

def lit_row(name,small,a,b,gap,us=False):
    W=980; l=(a-1)/19*W; w=(b-a)/19*W
    return (f'<div class="lrow"><div class="lname"><p class="ln{" us" if us else ""}">{name}</p><p class="ls">{small}</p></div>'
            f'<div class="ltrack" style="width:{W}px"><div class="lbar{" lus" if us else ""}" style="left:{l:.0f}px;width:{w:.0f}px"></div></div>'
            f'<p class="lgap{" us" if us else ""}">{gap}</p></div>')
axis='<div class="lrow"><div class="lname"></div><div class="ltrack" style="width:980px;height:30px;background:none">'+"".join(f'<p class="lax" style="left:{(f-1)/19*980-20:.0f}px">{f}</p>' for f in (1,5,10,15,20))+'</div><p class="lgap" style="font-size:24px;color:#5E6472">spacing</p></div>'
add("literature","",f'''
<h2>Most reported surfaces sit <i class="hl">9–20 mm</i> behind the antenna. We wanted a few millimetres.</h2>
<div class="col" style="gap:8px">{axis}
{lit_row('Al-Gburi et al. 2022','CPW ring monopole, 19 × 19 FSS',2.2,11.9,'10 mm*')}
{lit_row('Hussain et al. 2023','CPW hexagon, 5 × 5 FSS',3,18,'9 mm')}
{lit_row('Hammache et al. 2024','CPW hexagon, 7 × 7 FSS',3.1,10.6,'20 mm')}
{lit_row('Hasan et al. 2022','4-port, 10 × 10 SRR',3.08,7.75,'12 mm')}
{lit_row('This work, phase I','single antenna, 6 × 5 SRR',2.16,15.73,'2 mm',True)}
{lit_row('This work, paper 2','2-port, 11 × 10 patches',1.74,15,'3.4 mm',True)}
<p class="small">Bands in GHz. *Al-Gburi: whole structure 10 mm thick.</p>
</div>''',(3.1,10.6),"most reported work sits inside UWB",
"This is where our idea came from. Each bar is the band one paper covers, and the number on the right is how far the reflector sits behind the antenna. Most groups use 9 to 20 millimetres. For Hammache we only know it is a UWB antenna, so that bar shows the UWB band. We wanted to put the surface only a few millimetres away and still cover a wider band. The blue rows are our two designs: 2 millimetres in phase one and 3.4 millimetres in paper two.")

flow_pts=[(40,110),(300,110),(560,110),(820,110),(1080,110),(1180,250),(1380,390)]
flow_svg=(f'<svg aria-label="design path drawn as a line through seven stations" viewBox="0 0 1664 460" width="1664" height="460" style="position:absolute;left:0;top:0">'
 f'<path d="M20 110 H1080 L1180 210 V290 L1280 390 H1640" fill="none" stroke="{BLUE}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
 f'<path d="M1470 390 H1640" fill="none" stroke="{PAPER}" stroke-width="6" stroke-dasharray="14 12"/>'
 + "".join(f'<circle cx="{x}" cy="{y}" r="18" fill="#FBFAF6" stroke="{BLUE}" stroke-width="6"/>' for x,y in flow_pts)
 + f'<circle cx="1610" cy="390" r="18" fill="#FBFAF6" stroke="{ORANGE}" stroke-width="6"/></svg>')
def st(n,t,l,tp,w,al="left",todo=False):
    return f'<div class="st" style="left:{l}px;top:{tp}px;width:{w}px;text-align:{al}"><p class="stn{" todo" if todo else ""}">{n}</p><p class="stt">{t}</p></div>'
add("flow","",f'''
<h2>One parameter at a time, then a <i class="hl">different surface</i> when the first one failed</h2>
<div class="host" style="width:1664px;height:460px">{flow_svg}
{st('01','Initial antenna, R = 15, Lg = −20 mm',0,150,230)}
{st('02','Ground position sweep, Lg',260,150,230)}
{st('03','Patch size sweep, R',520,150,230)}
{st('04','SRR metasurface at 2 mm',780,150,240)}
{st('05','Air-gap study: 2 mm shorts the low band',1040,0,560)}
{st('06','Two-port MIMO, patch surface at 3.4 mm',870,225,280,'right')}
{st('07','Paper 2 written',1290,425,260)}
{st('next','Fabricate and measure',1440,250,224,'right',True)}
</div>''',(1.74,15),"design path",
"This is the order we worked in. We changed one parameter at a time because each CST run took long on our PC. First the ground position, then the patch size. Then we added the split-ring metasurface at 2 millimetres. The air-gap study showed that this surface breaks the low band, so we moved to a two-port MIMO antenna with a different surface made of rectangular patches. That became paper two. Fabrication is next.")

def divider(id,num,title,sub,img,alt,band,label,notes,fit="cover",section=None):
    bg=f"background:{'#F7F6F1'}"
    add(id,"dark split divider",f'''
<div class="art" style="{bg}"><img src="{src(img)}" alt="{alt}" style="position:absolute;left:{50 if fit=='contain' else 0}px;top:{60 if fit=='contain' else 0}px;width:{760 if fit=='contain' else 860}px;height:{960 if fit=='contain' else 1080}px;object-fit:{fit}"></div>
<p class="dnum">{num}</p><h2 class="dtt">{title}</h2><p class="dsub">{sub}</p>''',band,label,notes,section=section,ruler_w=808,dark=True,motif_on=False)

divider("d1","01","The single antenna","A CPW-fed decagon on FR-4, tuned in two sweeps.","geometry","CST model of the single antenna, front and back",(2.16,15),"single antenna: 2.16–15.73 GHz",
"Part one is the single antenna from phase one.",fit="contain",section="Phase I: the single antenna")

add("geometry","",f'''
<h2>A ten-sided patch fed by a <i class="hl">coplanar waveguide</i></h2>
<div class="row" style="gap:56px;align-items:center">
<div class="card host" style="width:720px;height:600px">
<img src="{src('final')}" alt="Optimised single antenna, front view" style="position:absolute;left:60px;top:0;width:600px;height:600px;object-fit:contain">
<svg aria-label="" viewBox="0 0 720 600" width="720" height="600" style="position:absolute;left:0;top:0"><g stroke="{INK}" stroke-width="1.5"><line x1="470" y1="140" x2="560" y2="80"/><line x1="368" y1="388" x2="520" y2="430"/><line x1="220" y1="500" x2="150" y2="548"/></g><g fill="{ORANGE}"><circle cx="470" cy="140" r="6"/><circle cx="368" cy="388" r="6"/><circle cx="220" cy="500" r="6"/></g></svg>
<p class="call" style="left:520px;top:40px">R = 15 mm</p>
<p class="call" style="left:470px;top:430px">gap ≈ 0.73 mm</p>
<p class="call" style="left:20px;top:530px">Lg = −7 mm</p>
</div>
<div style="width:880px">{finds([('sub','FR-4, εr 4.3, 50 × 50 × 1.6 mm',0),('feed','CPW: 3.0 mm strip, 0.5 mm slots, ground on the same face, so no vias',0),('patch','Regular decagon, centre fixed 8 mm along the feed axis',0),('why','A flat polygon has several close resonances that merge into one wide band',0)])}</div>
</div>''',(2.16,15),"target band",
"The antenna is a regular ten-sided patch on a 50 by 50 millimetre FR-4 board, 1.6 millimetres thick. It is fed by a coplanar waveguide, so the feed line and the ground are on the same side and we need no vias. A flat polygon has several resonances close together, and when they merge we get one wide band. R is the patch size and Lg is where the ground edge sits.")

add("sweeps","",f'''
<h2>Move the ground first, then grow the patch</h2>
<div class="row" style="gap:48px">
<div class="col" style="width:808px;gap:20px">{card('lg',808,430,'S11 sweep of ground position Lg, best value highlighted','Lg sweep, R = 15 mm')}
<div class="row" style="gap:14px"><p class="tag">Lg −20 → −7 mm</p><p class="tag g">10 runs</p></div>
<p class="body">Only <b>Lg = −7 mm</b> keeps S11 below −10 dB across the band. A closer ground couples better at low frequency.</p></div>
<div class="col" style="width:808px;gap:20px">{card('r',808,430,'S11 sweep of patch size R, best value highlighted','R sweep, Lg = −7 mm')}
<div class="row" style="gap:14px"><p class="tag">R 4 → 15 mm</p><p class="tag g">13 runs</p></div>
<p class="body">Smaller patches leave 3–12 GHz at −3 to −9 dB. Only <b>R = 15 mm</b> joins the resonances into one band.</p></div>
</div>''',(2.16,15),"sweeps 0–18 GHz",
"We swept the ground position first, from minus 20 to minus 7 millimetres in ten runs. Only minus 7 kept S11 below minus 10 dB over the band, because a closer ground couples better with the patch at low frequency. Then with that ground we swept the patch size from 4 to 15 millimetres in thirteen runs. Small patches left most of the band poorly matched. Only 15 millimetres joined the resonances into one band.")

add("s11","",f'''
<h2>The optimised antenna is matched over <i class="hl">13.6 GHz</i></h2>
<div class="row" style="gap:56px;align-items:center">
{card('s11single',1100,560,'S11 of the optimised antenna, below −10 dB from 2.16 to 15.73 GHz','CST, digitised')}
<div class="col" style="width:508px;gap:36px">
{stat('<span class="now">2.16–15.73</span>','GHz below −10 dB')}
{stat('−32.65 dB','deepest dip, at 2.73 GHz')}
{stat('<span class="warn">−10.3 dB</span>','thin margin at 6.45 GHz, and −10.5 dB at 12.2 GHz')}
</div></div>''',(2.16,15),"2.16–15.73 GHz below −10 dB",
"With R equal to 15 and Lg equal to minus 7, S11 stays below minus 10 dB from 2.16 to 15.73 gigahertz, about 13.6 gigahertz of bandwidth. The deepest dip is minus 32.65 dB at 2.73 gigahertz. Two points are only just matched, 6.45 and 12.2 gigahertz, so a small fabrication error could push them over the line.")

divider("d2","02","Metasurface and air gap","What a split-ring surface did at 2 mm, and why we changed it.","mstop","CST model of the split-ring metasurface",(2,4.3),"where the trouble was",
"Part two is the metasurface, and the problem we found with it.",fit="contain",section="The split-ring metasurface and the air-gap problem")

add("srr","",f'''
<h2>A metal plate wants <i class="hl">λ/4</i>. The split rings were meant to beat that.</h2>
<div class="row" style="gap:48px">
<div class="col" style="width:520px;gap:20px">{card('mscell',520,420,'One double split-ring cell','one cell')}
<p class="body">6 × 5 double split rings on FR-4, <b>full copper on the back</b></p></div>
<div class="col" style="width:1096px;gap:20px">{card('phase',1096,420,'Required reflection phase at a 2 mm gap compared with the 180 degree phase of a metal plate',None,pad=14)}
<p class="body">At 2 mm the reflection must stay near 0° to add to the forward wave. A metal plate gives 180°, outside the window over all of 2–16 GHz.</p></div>
</div>''',(2,15),"phase window checked 2–16 GHz",
"Each cell has two concentric split rings, and the board has full copper on the back. The graph shows why we need a special surface. At a 2 millimetre gap, the reflected wave must come back almost in phase to add to the forward wave. A plain metal plate reflects with 180 degrees, which is outside that window at every frequency from 2 to 16 gigahertz. The split rings were meant to shift the phase into the window.")

add("midsem","",f'''
<h2>At mid-sem: peak directivity rose from <i class="hl">3.7 to 8.8 dBi</i></h2>
<div class="row" style="gap:48px">
<div class="col" style="width:560px;gap:22px">{card('stackup',560,280,'Side view: antenna, 2 mm air gap, metasurface and copper ground','stack-up, 2 mm air',pad=12)}
{finds([('+1.6','dB average directivity over 2–6 GHz',0),('gaps','S11 lost at 3.0–3.4, 4.5–4.7, 5.1–5.6 GHz',1),('1–6','GHz only; nothing known above 6 GHz',1)],28)}</div>
{card('dirsingle',1056,560,'Directivity with and without the metasurface, 1 to 6 GHz','CST, φ = 0°, digitised')}
</div>''',(1,6),"directivity known only 1–6 GHz",
"This is the result we showed at mid-sem. With the surface 2 millimetres behind, the peak directivity went from 3.7 to 8.8 dBi and the average over 2 to 6 gigahertz rose by 1.6 dB. But two things were already wrong. The run covered only 1 to 6 gigahertz, and S11 lost the match in three narrow bands between 3 and 5.6 gigahertz.")

add("gapstudy","",f'''
<h2>Then the gap study: the copper back <i class="hl">shorts the low band</i></h2>
<div class="row" style="gap:48px;align-items:center">
{card('gap',1060,500,'S11 of the single antenna for air gaps of 3.9 and 30 mm compared with the antenna alone','openEMS gap sweep')}
<div class="col" style="width:556px;gap:26px">
{finds([('3.9','mm: unmatched from 2.0 to 4.3 GHz',1),('30','mm of air is the smallest gap that keeps the low band',0),('=','At 30 mm the rings reflect like a <b>plain copper plate</b>',1)])}
<p class="small">So the 2 mm SRR idea does not hold. We kept the antenna and changed the surface.</p></div>
</div>''',(2,4.3),"2.0–4.3 GHz lost at a 3.9 mm gap",
"After mid-sem we checked the air gap properly with openEMS. At the 3.9 millimetre gap of our CST model, the copper back sits so close that it shorts the low band, and the antenna is unmatched from 2 to 4.3 gigahertz. About 30 millimetres of air is needed to get the low band back. At that distance the split rings behave like a plain copper plate, so they are not doing metasurface work. That is why we changed the surface for the MIMO design.")

divider("d3","03","Two-port MIMO","Two decagons, a rectangular-patch metasurface, 3.4 mm of air. Paper 2.","assembled","Assembled two-port antenna and metasurface in CST",(1.74,15),"paper 2: 1.74–15 GHz",
"Part three is the two-port MIMO antenna from paper two.",section="Phase II: two-port MIMO with a patch metasurface")

add("layout","",f'''
<h2>Two decagons side by side, <i class="hl">11 × 10 patches</i> in front</h2>
<div class="row" style="gap:40px">{card('board',812,400,'Antenna board with two CPW-fed decagonal monopoles','antenna board, 100 × 50 mm',fit='cover')}{card('meta',812,400,'Metasurface board with 11 by 10 rectangular copper patches','metasurface, no copper back',fit='cover')}</div>
<div class="row" style="gap:14px;flex-wrap:wrap"><p class="tag">R = 13 mm</p><p class="tag">D = 50 mm</p><p class="tag">p = 1.1 mm</p><p class="tag">patch 8.1 × 4.1 mm</p><p class="tag">gaps 0.7 / 0.8 mm</p><p class="tag o">h = 3.4 mm air</p><p class="tag g">FR-4, 1.6 mm, εr 4.3</p></div>
<p class="small">Parallel, same polarisation, shared ground, no decoupling structure. Feeds 0.29 λ apart at 1.75 GHz.</p>''',(1.74,15),"simulated 1–15 GHz",
"The MIMO antenna has two decagons of 13 millimetre radius on one 100 by 50 millimetre board, fed from the same edge, 50 millimetres apart. They are parallel and share one ground, with no decoupling structure. The metasurface is a second FR-4 board with 11 by 10 rectangular copper patches and no copper on the back, placed 3.4 millimetres away.")

def figstat(id,h2,img,alt,cap,stats,band,label,notes,w=1100,h=560):
    add(id,"",f'''
<h2>{h2}</h2>
<div class="row" style="gap:52px;align-items:center">
{card(img,w,h,alt,cap)}
<div class="col" style="width:{1664-w-52}px;gap:32px">{"".join(stats)}</div></div>''',band,label,notes)

figstat("ms11",'Matched from <i class="hl">1.74 to 15 GHz</i>, with one 0.3 GHz slip','p2s11','S11 of port 1 with and without the metasurface, 1 to 15 GHz','CST .s2p, port 1',
 [stat(ft('1.80','1.74'),'GHz lower band edge; port 2 behaves the same'),stat('<span class="warn">5.47–5.76</span>','GHz misses −10 dB by less than 0.5 dB'),stat('15 GHz','is the end of the simulation, not of the band')],
 (1.74,15),"matched 1.74–15 GHz except 5.47–5.76",
 "Without the metasurface both ports are matched from 1.80 to 15 gigahertz. With it, the band starts slightly lower at 1.74, but a 0.3 gigahertz region around 5.5 gigahertz misses minus 10 dB by less than half a dB. 15 gigahertz is where our simulation stopped, not where the band ends.")
figstat("ms21",'Isolation improves above <i class="hl">4.5 GHz</i>, not below','p2s21','S21 with and without the metasurface','CST .s2p',
 [stat(ft('13.3','16.3 dB'),'minimum isolation above 4.5 GHz'),stat(ft('4%','57%'),'of the matched band with at least 20 dB isolation'),stat('<span class="warn">−7.7 → −6.7</span>','dB worst coupling at the low end; 3.1–4.5 GHz not improved')],
 (4.5,15),"isolation better above 4.5 GHz",
 "This is the coupling between the two ports. Above 4.5 gigahertz the metasurface helps: the minimum isolation goes from 13.3 to 16.3 dB, and the part of the band with 20 dB isolation goes from 4 to 57 percent. At the low end it is worse, minus 6.7 dB against minus 7.7, and between 3.1 and 4.5 gigahertz there is no improvement. That is expected, since the elements are parallel, close and share a ground.")
figstat("ecc",'Diversity was already good, and <i class="hl">stays good</i>','p2ecc','Envelope correlation coefficient on a log scale, far below the 0.5 limit','computed from the .s2p files',
 [stat('<span class="now">≤ 0.040</span>','ECC with, 0.037 without; limit 0.5'),stat('≥ 9.8 dB','diversity gain, 10√(1 − ECC)'),stat('≤ 1.11','bit/s/Hz capacity loss (0.93 without)'),'<p class="small">From S-parameters, so a lossless antenna is assumed. The far-field ECC is still to do.</p>'],
 (1.74,15),"ECC over the matched range",
 "We computed the envelope correlation coefficient from the S-parameter files ourselves. It is at most 0.040 with the metasurface and 0.037 without, far below the usual limit of 0.5. Diversity gain stays above 9.8 dB. So the metasurface does not improve these numbers, but they were already good. This formula assumes a lossless antenna, so the far-field ECC still has to be checked.")

add("patterns","",f'''
<h2>At 8 GHz the main lobe gets <i class="hl">stronger and narrower</i></h2>
<div class="row" style="gap:32px;align-items:center">
{card('patwo',520,520,'Directivity pattern at 8 GHz without the metasurface','without')}{card('patw',520,520,'Directivity pattern at 8 GHz with the metasurface','with')}
<div class="col" style="width:560px;gap:28px">
{stat(ft('2.77','4.19 dBi'),'largest lobe, port 1 (2.88 → 4.28 port 2)')}
{stat(ft('57°','43°'),'half-power beamwidth; lobe moves from θ = 52° to 39°')}
{stat('<span class="warn">−2.5 to −3 dB</span>','along θ = 0°; it does not act as a reflector here')}
</div></div>
<p class="small">CST, port 1, φ = 90° plane, one frequency. Radial scales of the two plots differ.</p>''',(8,8.05),"8 GHz, φ = 90° plane",
"At 8 gigahertz the main lobe gets stronger, from 2.77 to 4.19 dBi for port 1, and narrower, from 57 to 43 degrees. But straight ahead, along theta equals zero, the directivity falls by 2.5 to 3 dB, and the stronger lobe is on the metasurface side. So in this plane the surface does not act as a reflector. This is one plane at one frequency only.")
figstat("gain",'Realised gain is higher at <i class="hl">88%</i> of frequencies above 3.1 GHz','gain','Largest realised gain against frequency, without (top) and with (bottom) the metasurface','top: without · bottom: with',
 [stat(ft('4.7','5.8 dBi'),'average largest realised gain, 3.1–15 GHz'),stat(ft('5.7','7.5 dBi'),'peak, at 9.8 and 12.3 GHz'),stat(ft('4.4','6.8 dBi'),'at 8 GHz'),'<p class="small">Largest value over all directions, port 1. Lower only in narrow regions, by at most 0.8 dB near 9 GHz.</p>'],
 (3.1,15),"averages over 3.1–15 GHz",
 "Realised gain includes losses and mismatch, so it is the fairest number. Taking the largest value over all directions, it rises from 4.7 to 5.8 dBi on average over 3.1 to 15 gigahertz, and the peak goes from 5.7 to 7.5 dBi. The curve with the metasurface is higher at 88 percent of the frequencies. The direction of the maximum is not straight ahead, as the last slide showed.",w=760,h=620)

add("papers","",f'''
<h2>Two papers from the project</h2>
<div class="row" style="gap:36px">
<div class="pcard" style="width:600px"><p class="tag" style="align-self:flex-start">Paper 1 · accepted for publication</p><p class="ptitle">A compact tri-band CPW-fed octagonal monopole antenna loaded with a 4 × 4 square-patch metasurface</p><p class="small">C. Boro, N. Baishya, A. Dam, Sanjana, S. Bhattacharya, U. Chakraborty</p></div>
<div class="pcard" style="width:600px"><p class="tag g" style="align-self:flex-start">Paper 2 · draft, simulation study</p><p class="ptitle">A wideband two-port decagonal monopole MIMO antenna with a rectangular-patch metasurface</p><p class="small">Same authors. Results on the last five slides.</p></div>
{card('page1',392,520,'First page of the paper 2 draft','paper 2, page 1',fit='cover')}
</div>''',(1.74,15),"publications",
"The project has produced two papers. Paper one, on a compact tri-band octagonal monopole with a 4 by 4 square-patch metasurface, is accepted for publication. Paper two is the MIMO study you just saw, written up as a simulation study.",
section="What we have, and what comes next")

add("conclusion","",f'''
<h2>What we can say now</h2>
<div class="row" style="gap:52px;align-items:center">
<div style="width:1100px">{finds([('01','A CPW-fed decagon on FR-4 covers <b>2.16–15.73 GHz</b> after two sweeps.',0),('02','A copper-backed SRR surface at 2–4 mm <b>breaks the low band</b>; it needs ~30 mm, where it acts like a plate.',1),('03','The two-port antenna with a patch surface at 3.4 mm is matched <b>1.74–15 GHz</b> except 5.47–5.76 GHz.',0),('04','Isolation and realised gain improve above 4.5 GHz; the low end and the broadside direction do not.',0),('05','ECC ≤ 0.040 with or without the surface.',0)],29)}</div>
<div class="lim" style="width:512px"><p class="limk">limitation</p><p class="body">Everything here is <b>simulated</b> in CST Studio Suite 2019. Nothing has been fabricated or measured yet.</p></div>
</div>''',(1.74,15),"final design, 1.74–15 GHz",
"To sum up. The single antenna covers 2.16 to 15.73 gigahertz. The split-ring surface with a copper back does not work at a small gap, which we found and fixed by changing the surface. The two-port antenna with the patch surface is matched from 1.74 to 15 gigahertz apart from a small slip near 5.5, and the surface helps isolation and gain at higher frequencies but not at the low end. The main limitation is that all of this is simulation.")

def nc(tag,cls,t,s,n):
    return f'<div class="ncard" style="width:528px"><p class="tag {cls}" style="align-self:flex-start">{tag}</p><p class="ptitle">{t}</p><p class="small">{s}</p><p class="bign">{n}</p></div>'
add("next","",f'''
<h2>Next</h2>
<div class="row" style="gap:40px">
{nc('build','o','Fabricate both boards on FR-4','Measure S-parameters on a VNA and patterns in an anechoic chamber; compare with CST.','1')}
{nc('fix','','Close the 5.47–5.76 GHz slip','Tune patch size, gaps and the air gap; it misses −10 dB by under 0.5 dB.','2')}
{nc('fix','','Low-band isolation','Try orthogonal elements or a decoupling slot for 1.7–4.5 GHz; compute far-field ECC and efficiency.','3')}
</div>''',(3.1,4.5),"the weak spot: 3.1–4.5 GHz isolation",
"Next, we want to fabricate both boards and measure them with a VNA and in an anechoic chamber. In simulation, we want to close the small mismatch near 5.5 gigahertz and improve the isolation at the low end, for example with orthogonal elements or a decoupling slot. We also need the far-field ECC and the radiation efficiency.")

add("thanks","dark split",f'''
<div class="art"><img src="{src('meta')}" alt="The rectangular-patch metasurface" style="width:860px;height:1080px;object-fit:cover"></div>
<h1 class="thanks">Thank <i class="hl">you</i></h1>
<p class="sub" style="position:absolute;left:128px;top:600px;width:780px">Questions welcome. Data, plots and CST figures are in the project repository.</p>''',(1.74,15),"questions welcome",
"Thank you. We are happy to take questions.",ruler_w=808,dark=True,motif_on=False)

# ---------- write files ----------
N=len(SLIDES)
for i,s in enumerate(SLIDES):
    parts=[f'<section id="{s["id"]}" class="{s["cls"]}" data-transition="fade">']
    if s["motif"]: parts.append(motif())
    parts.append(s["body"].strip())
    parts.append(f'<p class="pg{" pgd" if s["dark"] else ""}" style="{"left:832px" if s["rw"]==808 else ""}">{i+1:02d} / {N}</p>')
    parts.append(ruler(s["band"],s["label"],s["rw"],s["dark"]))
    parts.append(f'<aside>{html.escape(s["notes"])}</aside>')
    parts.append('</section>')
    open(f'{ROOT}/project/slides/{s["id"]}.html','w').write("\n".join(parts)+"\n")

secs={}; k=1
for s in SLIDES:
    if s["section"]: secs[f"s{k}"]={"description":s["section"],"start":s["id"]}; k+=1
deck={"v":5,"createdOnFiles":{"v":1,"at":"2026-12-07T10:30:39Z"},"lists":"css","format":{"v":1,"shared":["project/deck.css"]},
 "title":"Wideband MIMO Antenna with Metasurface – End-Sem Review","cover":"cover","order":[s["id"] for s in SLIDES],"sections":secs,
 "faces":{"instrument-serif":{"family":"Instrument Serif","href":"https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&display=swap"},
          "inter":{"family":"Inter","href":"https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"},
          "jetbrains-mono":{"family":"JetBrains Mono","href":"https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap"}},
 "designSystems":[]}
json.dump(deck,open(f"{ROOT}/project/deck.json","w"),ensure_ascii=False,indent=1)

# speaker notes markdown for the repo
md=["# End-sem presentation: speaker notes","","About 40 seconds a slide, 23 slides, 10–12 minutes. Plain wording on purpose: say it in your own words.",""]
for i,s in enumerate(SLIDES):
    title=s["body"].split("<h2")[1].split(">",1)[1].split("</h2>")[0] if "<h2" in s["body"] else ("Title" if i==0 else "Thank you")
    import re
    title=re.sub("<[^>]+>","",title)
    md+= [f"## {i+1}. {title}","",s["notes"],""]
md+=["## Likely questions","",
"**Why did the mid-sem gain result change?** The mid-sem run used a 2 mm gap and covered only 1–6 GHz. The later air-gap study showed that the copper back of the split-ring board shorts the low band at small gaps (unmatched 2.0–4.3 GHz at 3.9 mm). About 30 mm is needed, and there the rings act like a plain copper plate. So we changed to a patch metasurface with no copper back for the MIMO design.","",
"**Why is there a notch at 5.5 GHz?** With the metasurface the input match rises to about −9.5 to −9.7 dB between 5.47 and 5.76 GHz. The patch board loads the antenna there. It misses −10 dB by less than 0.5 dB and we plan to tune the patch size, gaps and air gap to remove it.","",
"**Is this measured or simulated?** Simulated only, in CST Studio Suite 2019 (and openEMS for the gap check). Fabrication and VNA and chamber measurements are the next step.","",
"**Why is low-frequency isolation poor?** The two elements are parallel, co-polarised, less than a third of a wavelength apart at the low end and share one ground, with no decoupling structure. Orthogonal elements or a decoupling slot are the usual fixes.","",
"**How did you compute ECC?** From the complex S-parameters in the .s2p files, with the standard formula. It assumes a lossless antenna, so on FR-4 it can underestimate the correlation. The far-field ECC is still to do.","",
"**Why FR-4 and not Rogers?** It is cheap and available for fabrication at the institute. The cost is more loss (tan δ = 0.025), which is why realised gain is the number we quote.","",
"**Why does the metasurface lower directivity along θ = 0?** At 8 GHz in the φ = 90° plane the strongest lobe moves to θ ≈ 39° on the metasurface side, so the surface is not acting as a reflector in that plane. We have only one plane at one frequency, so we do not claim more than that.",""]
open(f"{REPO}/presentation/endsem/SPEAKER_NOTES.md","w").write("\n".join(md))
print(N,"slides;",list(secs.values()))
