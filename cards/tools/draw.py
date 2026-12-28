"""Draws card pictures in the house style: 894 x 594 PNGs with a clear background.

Needs: pip install playwright pillow, a Chrome or Chromium, and PatrickHand.woff2 next to this file
(npm pack @fontsource/patrick-hand, then package/files/patrick-hand-latin-400-normal.woff2).

Usage: write a file like example.py, which sets ID and ART, then: python3 draw.py example.py out/
If ART has {L} in it, you get one picture per line color (set "train": true in cards.json).

Space to draw in: x 14 to 296, y 50 to 234. Rails are at y 214 to 230. A train is about 106 x 128.
class="f" is a filled shape with the black outline, class="p" is a line only. Red is #DA291C.
"""
import base64,glob,io,os,shutil,sys
LINES={'red':'#DA291C','orange':'#ED8B00','blue':'#003DA5','green':'#00843D'}
TRACKS='<use href="#tk"/>'
def train(x=16,y=84,face=''): return f'<use href="#tn" x="{x}" y="{y}" style="color:{{L}}"/>'+face
def text(x,y,s,size=18): return f'<text class="k m" x="{x}" y="{y}" font-size="{size}">{s}</text>'
# Faces for a train at (16, 84). Its windshield is about x 30 to 108, y 104 to 148.
WORRIED='<path class="p" d="M42 112q8-7 16 0M76 112q8-7 16 0"/><circle cx="50" cy="123" r="3" fill="#222"/><circle cx="84" cy="123" r="3" fill="#222"/><path class="p" d="M58 142q9-7 18 0"/>'
ANNOYED='<path class="p" d="M42 116l16 5M94 116l-16 5"/><circle cx="51" cy="128" r="3.4" fill="#222"/><circle cx="85" cy="128" r="3.4" fill="#222"/><path class="p" d="M58 142h19"/>'
DEF="""<defs><g id="tk"><path class="p" d="M14 214Q90 210 160 215T296 212M14 230Q100 227 180 231T296 228M34 211l-8 22M74 211l-8 22M114 212l-8 21M154 213l-8 21M194 213l-8 21M234 212l-8 21M274 211l-8 21"/></g><g id="tn"><path class="f" fill="currentColor" d="M2 6Q50 0 102 5Q108 60 105 124Q52 129 3 124Z"/><path class="f" fill="#fff" d="M14 20Q52 15 92 19L93 64Q54 68 15 64Z"/><circle class="f" fill="#ffe27a" cx="20" cy="104" r="8"/><circle class="f" fill="#ffe27a" cx="87" cy="104" r="8"/></g></defs>"""
here=os.path.dirname(os.path.abspath(__file__))
def main():
    ns=dict(TRACKS=TRACKS,train=train,text=text,WORRIED=WORRIED,ANNOYED=ANNOYED); exec(open(sys.argv[1]).read(),ns)
    out=sys.argv[2]; os.makedirs(out,exist_ok=True)
    from playwright.sync_api import sync_playwright
    from PIL import Image
    font=base64.b64encode(open(here+'/PatrickHand.woff2','rb').read()).decode()
    css=f"@font-face{{font-family:PH;src:url(data:font/woff2;base64,{font})}}body{{margin:0;background:transparent}}.k{{font-family:PH;fill:#222}}.p{{fill:none;stroke:#222;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}}.f{{stroke:#222;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}}.m{{text-anchor:middle}}"
    exe=next((p for p in ('google-chrome','chromium','chromium-browser') if shutil.which(p)),None)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=shutil.which(exe) if exe else None,args=['--no-sandbox'])
        pg=b.new_page(viewport={'width':298,'height':198},device_scale_factor=3)
        for l,c in (LINES.items() if '{L}' in ns['ART'] else [('','')]):
            pg.set_content(f'<style>{css}</style><svg width="298" height="198" viewBox="6 42 298 198" style="display:block">{DEF}{ns["ART"].replace("{L}",c)}</svg>')
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(100)
            f=f"{out}/card-{ns['ID']}{'-'+l if l else ''}.png"
            Image.open(io.BytesIO(pg.screenshot(omit_background=True))).quantize(128).save(f); print(f)
main()
