import base64,colorsys,html,io,math,subprocess,pathlib
from PIL import Image
from spec import S
W,H=1080,1350
FP='/home/claude/cmf4/fontpkg/node_modules/@fontsource'
F=[('Cormorant Garamond',600,'normal'),('Cormorant Garamond',500,'normal'),('Cormorant Garamond',500,'italic'),('Jost',400,'normal'),('Jost',500,'normal'),('Playfair Display',700,'normal'),('Playfair Display',500,'italic'),('Marcellus',400,'normal'),('EB Garamond',500,'italic')]
fonts=''
for f,w,s in F:
    p=f.lower().replace(' ','-'); b=base64.b64encode(open(f'{FP}/{p}/files/{p}-latin-{w}-{s}.woff2','rb').read()).decode()
    fonts+=f"@font-face{{font-family:'{f}';font-weight:{w};font-style:{s};src:url(data:font/woff2;base64,{b}) format('woff2')}}\n"
def blend(h,t,a):
    x=(1-a)*math.cos(h*2*math.pi)+a*math.cos(t*2*math.pi); y=(1-a)*math.sin(h*2*math.pi)+a*math.sin(t*2*math.pi)
    return (math.atan2(y,x)/(2*math.pi))%1
def hx(h,l,s): return '#%02X%02X%02X'%tuple(round(v*255) for v in colorsys.hls_to_rgb(h,l,s))
def palette(im):
    q=im.resize((200,200)).quantize(colors=6,method=Image.Quantize.FASTOCTREE).convert('RGB')
    def sc(c):
        n,(r,g,b)=c; h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255); return n*(s+.06)*(1-abs(l-.52))
    _,(r,g,b)=max(q.getcolors(40000),key=sc); h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255); h=blend(h,.075,.55)
    return dict(cream=hx(h,.92,min(s,.20)),accent=hx(h,.38,max(min(s*.95,.6),.30)),ink=hx(h,.17,min(s*.6,.38)),soft=hx(h,.40,min(s*.5,.25)))
def ph(im,x,y,w,h,extra=''):
    sc=max(w/im.width,h/im.height); r=im.resize((math.ceil(im.width*sc),math.ceil(im.height*sc)),Image.LANCZOS)
    l,t=(r.width-w)//2,(r.height-h)//2; r=r.crop((l,t,l+w,t+h)); b=io.BytesIO(); r.save(b,'JPEG',quality=95)
    return f'<img style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">', r
def wm(r,cx,y,ox,oy,ink,align='center'):
    # dark lettering over light photos so the brand name stays readable
    box=(max(0,cx-ox-230),max(0,y-oy),min(r.width,cx-ox+230),min(r.height,y-oy+30)); g=r.crop(box).convert('L').resize((1,1)).getpixel((0,0))
    c,sh=(ink,'rgba(255,255,255,.7)') if g>150 else ('#fff','rgba(0,0,0,.6)')
    return f'<div style="position:absolute;left:{cx-300}px;width:600px;top:{y}px;text-align:center;font:400 21px Jost;letter-spacing:.3em;text-transform:uppercase;color:{c};text-shadow:0 1px 8px {sh}">Classic Modern Fabrics</div>'
for s in S:
    im=Image.open(f"/tmp/c/{s['src']}.img").convert('RGB'); p=palette(im); L=s['L']; e=html.escape
    k,t,g=e(s['k']),e(s['t']),e(s['g'])
    def kick(sz=24,w=500): return f'<div style="font:{w} {sz}px Jost;letter-spacing:.28em;text-transform:uppercase;color:{p["accent"]}">{k}</div>'
    def rule(m='20px auto'): return f'<div style="width:66px;height:1px;background:{p["accent"]};opacity:.6;margin:{m}"></div>'
    def ttl(font,extra='',c='ink'): return f'<div style="font:{font};line-height:1.04;color:{p[c]};{extra}">{t}</div>'
    def tag(sz,f='Cormorant Garamond'): return f'<div style="font:italic 500 {sz}px \'{f}\';color:{p["soft"]};margin-top:14px">{g}</div>'
    band='position:absolute;left:0;right:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;'
    if L==9:
        a,r=ph(im,0,0,W,H); b=a+wm(r,785,44,0,0,p['ink'])+f'<div style="position:absolute;left:0;bottom:0;background:{p["cream"]};padding:46px 60px 46px 64px">{kick(22)}{rule("16px 0")}{ttl("400 66px Marcellus","letter-spacing:1.5px;text-transform:uppercase")}{tag(32,"EB Garamond")}</div>'
    elif L in(10,8):
        h=972; a,r=ph(im,0,0,W,h); b=a+wm(r,485 if s['id']=='o31' else 540,16 if s['id']=='o29' else 44,0,0,p['ink'])
        if L==10: b+=f'<div style="{band}height:{H-h}px;border-top:4px solid {p["accent"]}">{kick(25)}{ttl("700 84px Playfair Display","margin-top:16px","accent")}{tag(38)}</div>'
        else: b+=f'<div style="{band}height:{H-h}px"><div style="position:absolute;top:0;width:120px;height:4px;background:{p["accent"]}"></div>{kick(25)}{ttl("600 100px Cormorant Garamond","margin-top:16px")}{tag(40)}</div>'
    elif L==3:
        w=389; a,r=ph(im,w,0,W-w,H); b=a+wm(r,w+(W-w)//2,H-66,w,0,p['ink'])+f'<div style="position:absolute;left:0;top:0;width:{w}px;height:{H}px;display:flex;flex-direction:column;justify-content:center;padding:0 34px 0 46px">{kick(20)}{rule("22px 0")}{ttl("400 60px Marcellus","letter-spacing:1px;text-transform:uppercase")}{tag(34,"EB Garamond")}</div>'
    elif L==6:
        a,r=ph(im,70,56,940,950,'border-radius:470px 470px 0 0'); b=a+wm(r,540,955,70,56,p['ink'])+f'<div style="{band}height:{H-1006}px">{kick()}{rule("16px auto")}{ttl("italic 500 82px Playfair Display")}{tag(38)}</div>'
    elif L==5:
        h=1134; a,r=ph(im,0,0,W,h); b=a+wm(r,540,44,0,0,p['ink'])+f'<div style="position:absolute;left:0;right:0;bottom:0;height:{H-h}px;display:flex;align-items:center;justify-content:space-between;padding:0 64px">{kick(24)}{ttl("italic 500 84px Cormorant Garamond")}</div>'
    h=f'<!doctype html><meta charset=utf-8><style>{fonts}*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;background:{p["cream"]}}}</style>{b}'
    f=pathlib.Path(f"/home/claude/cmf4/html/{s['id']}.html"); f.write_text(h); png=f"/home/claude/cmf4/out/{s['id']}.png"
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=2','--virtual-time-budget=4000',f'--window-size={W},{H}',f'--screenshot={png}',f.as_uri()],check=True,capture_output=True)
    Image.open(png).convert('RGB').resize((W,H),Image.LANCZOS).save(png.replace('.png','.jpg'),quality=92); pathlib.Path(png).unlink(); print(s['id'],p)
