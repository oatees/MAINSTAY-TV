"""Build the 45s ARA AFRICA "Kalahari Freestyle" guide cut."""

from __future__ import annotations

import argparse
import array
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
SRC = os.path.join(ROOT, "Content-data", "ara-africa", "research", "hAtj86ln-YY", "video.mkv")
FONT_DIR = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts")
FFMPEG = r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"

W, H = 1080, 1920
BAND_H, BAND_Y = 608, 480
DUR, FPS = 45.0, 25
BED_END = 38.4
INK = (17,24,39,255); WHITE=(255,255,255,255); SLATE=(203,213,225,255); BLUE=(37,99,235,255)
CAP_X, SAFE_W = 96, 900
CAP_BOTTOM, HOOK_BOTTOM, END_BOTTOM = 1700, 1620, 1540

SLUG = "kalahari-freestyle-45s"
LOCKUP = [("ARA AFRICA", WHITE), ("  /  ", SLATE), ("KALAHARI", SLATE)]
LOCKUP_SUB = None

SEGMENTS = [
 (0.00,0.80,0.30,1.10),(0.80,3.50,32.30,35.00),(3.50,4.40,35.00,35.90),
 (4.40,5.60,1.10,2.30),(5.60,6.90,2.30,3.60),(6.90,8.90,3.60,5.60),
 (8.90,9.95,5.60,6.65),(9.95,12.71,89.90,92.66),(12.71,13.60,92.66,93.55),
 (13.60,15.90,6.65,8.95),(15.90,18.60,8.95,11.65),(18.60,19.60,11.65,12.65),
 (19.60,22.01,35.45,37.86),(22.01,23.40,37.86,39.25),(23.40,25.90,39.25,41.75),
 (25.90,28.30,41.75,44.15),(28.30,29.40,44.15,45.25),(29.40,32.80,94.70,98.10),
 (32.80,38.40,98.10,103.70),(38.40,45.00,103.70,110.30),
]
QUOTES = [(32.30,35.20,0.80),(89.90,92.70,9.95),(35.45,37.05,19.60),(94.70,96.00,29.40)]

BED_START, BED_LEN, BED_PASSES, BED_XFADE = 0.0, 13.333, 3, 0.8
BED_TARGET_DB, QUOTE_TARGET_DB, PEAK_CEIL_DB = -27.0, -18.5, -1.0
CARDS = [("hook",0.00,4.40),("line1",8.90,13.60),("line2",18.60,23.40),("line3",28.30,33.20),("end",38.40,45.00)]


def font(size, weight=900):
    return ImageFont.truetype(os.path.join(FONT_DIR,f"Archivo-{weight}.ttf"),size)

def span_width(spans,f,tracking):
    n=0; total=0.0
    for text,_ in spans:
        for ch in text:
            total += f.getlength(ch); n+=1
    return total+tracking*max(0,n-1)

def fit_size(lines,size,weight=900,safe=SAFE_W):
    while size>40:
        f=font(size,weight); tr=-size*.02
        if max(span_width(s,f,tr) for s in lines)<=safe: return size
        size-=2
    return size

def draw_spans(d,x,y,spans,f,tr):
    for text,color in spans:
        for ch in text:
            d.text((x,y),ch,font=f,fill=color,anchor="ls"); x+=f.getlength(ch)+tr

def gradient(img,y0,y1,a0,a1):
    d=ImageDraw.Draw(img); span=max(1,y1-y0)
    for y in range(y0,y1):
        t=(y-y0)/span; a=int(a0+(a1-a0)*t); d.line([(0,y),(W,y)],fill=INK[:3]+(a,))

def make_base():
    img=Image.new("RGBA",(W,H),(0,0,0,0)); gradient(img,0,420,170,0); gradient(img,BAND_Y+BAND_H,1500,0,220); gradient(img,1500,H,220,220)
    d=ImageDraw.Draw(img); d.rectangle([76,82,92,98],fill=BLUE)
    f=font(26,700); x=112
    for ch in "MAINSTAY TV": d.text((x,104),ch,font=f,fill=WHITE,anchor="ls"); x+=f.getlength(ch)+2.2
    f=font(22,700); lab="SONG BREAKDOWN"; tw=sum(f.getlength(c) for c in lab)+3.2*(len(lab)-1); x=W-76-tw
    for ch in lab: d.text((x,104),ch,font=f,fill=SLATE,anchor="ls"); x+=f.getlength(ch)+3.2
    size=64
    while size>40:
        lf=font(size,900)
        if span_width(LOCKUP,lf,-size*.02)<=SAFE_W: break
        size-=2
    lf=font(size,900); draw_spans(d,96,330,LOCKUP,lf,-size*.02); d.rectangle([56,330-int(size*.84),62,330+int(size*.16)],fill=BLUE)
    p=os.path.join(HERE,"frame-base.png"); img.save(p); return p

def make_card(name,label,lines,size,bottom=CAP_BOTTOM,sub=None):
    size=fit_size(lines,size); img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    f=font(size,900); lead=int(round(size*1.06)); cap_h=f.getbbox("H")[3]; tr=-size*.02
    last=bottom; first=last-(len(lines)-1)*lead; top=first-cap_h
    if label:
        lf=font(23,700); draw_spans(d,CAP_X,top-46,[(label,SLATE)],lf,23*.14)
    d.rectangle([56,top-8,62,last+(int(size*.9) if sub else 10)],fill=BLUE)
    for i,spans in enumerate(lines): draw_spans(d,CAP_X,first+i*lead,spans,f,tr)
    if sub:
        sf=font(38,700); y=last+int(size*.9)+50; draw_spans(d,CAP_X,y,[(sub,SLATE)],sf,1.6)
    p=os.path.join(HERE,f"caption-{name}.png"); img.save(p); return p

def make_cards():
    return {
     "hook":make_card("hook","OPENING LINE",[[("THIS IS",WHITE)],[("DO OR DIE",WHITE)]],116,HOOK_BOTTOM),
     "line1":make_card("line1","THE RETURN",[[("HOW WOULD I",WHITE)],[("LIVE WITHOUT HER",WHITE)]],104),
     "line2":make_card("line2","THE ANSWER",[[("I WOULD",WHITE)],[("SACRIFICE",WHITE)],[("MY LIFE",WHITE)]],108),
     "line3":make_card("line3","THE RETURN",[[("THIS IS",WHITE)],[("DO OR DIE",WHITE)]],116),
     "end":make_card("end","MAINSTAY TV  /  SONG BREAKDOWN",[[("ARA AFRICA",SLATE)],[("5 SONGS.",WHITE)],[("5 MOODS.",WHITE)]],104,END_BOTTOM,"NEW MUSIC, WITH CONTEXT."),
    }

def run(cmd):
    p=subprocess.run(cmd,capture_output=True,text=True)
    if p.returncode: print(p.stderr[-1600:]); raise SystemExit(1)

def measure(a,b):
    raw=subprocess.run([FFMPEG,"-v","error","-ss",f"{a:.3f}","-t",f"{b-a:.3f}","-i",SRC,"-vn","-ac","1","-ar","8000","-f","s16le","-"],capture_output=True,check=True).stdout
    s=array.array("h"); s.frombytes(raw[:len(raw)//2*2])
    if not s:return -90,-90
    peak=max(abs(min(s)),abs(max(s)))/32768.0
    rms=math.sqrt(sum((v/32768.0)**2 for v in s)/len(s))
    return 20*math.log10(max(rms,1e-9)),20*math.log10(max(peak,1e-9))

def cut_video():
    tmp=os.path.join(HERE,"tmp"); os.makedirs(tmp,exist_ok=True); parts=[]
    for i,(st,en,a,b) in enumerate(SEGMENTS):
        dur=round(en-st,3); have=min(dur,round(b-a,3)); pad=max(0.0,round(dur-have,3)); part=os.path.join(tmp,f"part-{i:02d}.mp4")
        vf=f"scale={W}:{BAND_H}:flags=lanczos,fps={FPS},setsar=1,format=yuv420p"
        if pad>.015:vf+=f",tpad=stop_mode=clone:stop_duration={pad+.2:.3f}"
        run([FFMPEG,"-y","-ss",f"{a:.3f}","-t",f"{have:.3f}","-i",SRC,"-vf",vf,"-r",str(FPS),"-an","-t",f"{dur:.3f}","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",part]); parts.append(part)
    lf=os.path.join(tmp,"parts.txt")
    with open(lf,"w",encoding="utf-8") as fh:
        for p in parts:fh.write(f"file '{p.replace(os.sep,'/')}'\n")
    out=os.path.join(tmp,"cut.mp4"); run([FFMPEG,"-y","-f","concat","-safe","0","-i",lf,"-c","copy",out]); return out

def mix_audio(vo=None):
    tmp=os.path.join(HERE,"tmp"); os.makedirs(tmp,exist_ok=True); out=os.path.join(tmp,"mix.m4a")
    br,_=measure(BED_START,BED_START+BED_LEN); bg=min(2.5,max(.15,10**((BED_TARGET_DB-br)/20)))
    fl=[]
    for k in range(BED_PASSES): fl.append(f"[0:a]atrim={BED_START:.3f}:{BED_START+BED_LEN:.3f},asetpts=PTS-STARTPTS[b{k}]")
    prev="b0"
    for k in range(1,BED_PASSES):
        nxt=f"bx{k}"; fl.append(f"[{prev}][b{k}]acrossfade=d={BED_XFADE:.3f}:c1=tri:c2=tri[{nxt}]"); prev=nxt
    fl.append(f"[{prev}]atrim=0:{BED_END:.3f},asetpts=PTS-STARTPTS,volume={bg:.4f},afade=t=out:st=36.4:d=2.0[bedraw]")
    inp=["-i",SRC]
    speech=""
    for i,(a,b,at) in enumerate(QUOTES):
        dur=b-a; rms,peak=measure(a,b); gain=10**((QUOTE_TARGET_DB-rms)/20); gain=min(gain,10**((PEAK_CEIL_DB-peak)/20)); gain=min(2.5,max(.15,gain))
        fl.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.03,afade=t=out:st={dur-.10:.2f}:d=0.10,volume={gain:.4f},adelay=delays={int(at*1000)}:all=1[q{i}]"); speech+=f"[q{i}]"
    if vo:
        inp+=["-i",vo]; fl.append("[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,apad=whole_dur=46,atrim=0:45[vo]"); speech+="[vo]"
    fl.append(f"{speech}amix=inputs={len(QUOTES)+(1 if vo else 0)}:duration=longest:normalize=0,apad=whole_dur=45[speech]")
    fl.append("[speech]asplit[spk][spm]"); fl.append("[bedraw][spk]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=350:makeup=1[bed]")
    fl.append("[bed][spm]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.94:level=disabled,afade=t=out:st=44.8:d=0.2,apad=whole_dur=45[a]")
    run([FFMPEG,"-y",*inp,"-filter_complex",";".join(fl),"-map","[a]","-t",f"{DUR:.3f}","-c:a","aac","-b:a","192k",out]); return out

def composite(cut,cards,mix,out_name):
    inp=["-i",cut,"-i",cards["__base__"]]
    for name,_,_ in CARDS:inp+=["-loop","1","-framerate",str(FPS),"-i",cards[name]]
    inp+=["-i",mix]
    ch=["[0:v]split[bg0][fg0]","[bg0]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=10:2,scale=1080:1920,eq=brightness=-0.18:saturation=0.68[bg]",f"[bg][fg0]overlay=0:{BAND_Y}[band]","[band][1:v]overlay=0:0[v0]"]
    last="v0"
    for idx,(name,st,en) in enumerate(CARDS):
        nxt=f"v{idx+1}"; src_i=idx+2; ch.append(f"[{last}][{src_i}:v]overlay=0:0:enable='between(t,{st:.2f},{en-.04:.2f})'[{nxt}]"); last=nxt
    audio_i=len(CARDS)+2; out=os.path.join(HERE,out_name)
    run([FFMPEG,"-y",*inp,"-filter_complex",";".join(ch),"-map",f"[{last}]","-map",f"{audio_i}:a","-t",f"{DUR:.3f}","-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p","-r",str(FPS),"-c:a","copy","-movflags","+faststart",out]); print("wrote",out,os.path.getsize(out))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--vo"); a=ap.parse_args(); cards=make_cards(); cards["__base__"]=make_base(); cut=cut_video(); mix=mix_audio(a.vo); composite(cut,cards,mix,f"{SLUG}.mp4" if a.vo else f"{SLUG}-guide.mp4")

if __name__=="__main__":main()
