"""合成 V13。保留原画面码流，AAC 配乐和中拉双语可选字幕。"""
import subprocess
import sys
import struct

video, music, captions, file = sys.argv[1:]
credit = 'comment=Choral recordings by The Tudor Consort • CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ • Excerpted, restored, retuned in part, mixed with an original symphonic arrangement and synchronized to picture. G. P. da Palestrina – Sanctus (Missa Sicut lilium inter spinas) https://commons.wikimedia.org/wiki/File:The_Tudor_Consort_-_05_-_Palestrina_-_Sanctus_Osanna_I_Benedictus_Osanna_II_-_Missa_Sicut_lilium_inter_spinas.ogg • Alleluia – Pascha Nostrum https://commons.wikimedia.org/wiki/File:The_Tudor_Consort_-_08_-_Alleluia_-_Pascha_Nostrum.ogg • D. Scarlatti – Amen (Stabat Mater) https://commons.wikimedia.org/wiki/File:The_Tudor_Consort_-_10_-_Amen.ogg • VSCO 2 CE – Versilian Studios / Sam Gossner, Ivy Audio / Simon Dalzell (CC0) https://github.com/sgossner/VSCO-2-CE'
subprocess.run([
    "ffmpeg", "-n", "-v", "error", "-i", video, "-i", music, "-i", captions,
    "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
    "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "320k", "-c:s", "mov_text",
    "-metadata:s:s:0", "language=zho", "-metadata:s:s:0", "handler_name=拉丁唱段导赏 · 中文",
    "-metadata:s:a:0", "language=lat", "-metadata:s:a:0", "handler_name=晓光颂 · 晨光圣咏版",
    "-disposition:s:0", "0", "-movflags", "+faststart", "-t", "180",
    "-metadata", "title=伽尔撒 · 众城之君主 | V13 · 晓光颂", "-metadata", credit, file
], check=True)

# 与原版一致，关闭 MP4 字幕轨的默认显示标记，保留可选字幕。
def walk(f,a,b,level=0):
 while a+8<=b:
  f.seek(a)
  n,k=struct.unpack('>I4s',f.read(8))
  if n<8:break
  if k in [b'moov',b'trak',b'mdia']:yield from walk(f,a+8,a+n,level+1)
  if k in [b'tkhd',b'hdlr']:yield (k,a+8,f.read(16))
  a+=n
with open(file,'rb') as f:
 info=list(walk(f,0,10000000))
 
with open(file,'r+b') as f:
 for (k,off,v),(s,ix,name) in zip(info[::2],info[1::2]):
  if k==b'tkhd' and s==b'hdlr' and name[8:12]==b'sbtl' and v[:4]==bytes([0,0,0,3]):
   f.seek(off+3);f.write(bytes([2]))
print(file)
