# two small calendars: a letterpress almanac for 1900, a coal merchant's tear-off for 1935
import sys, calendar, random; from PIL import Image, ImageDraw, ImageFont, ImageFilter
o=sys.argv[1]; F=lambda s,b=1: ImageFont.truetype('/System/Library/Fonts/Supplemental/'+('Times New Roman Bold.ttf' if b else 'Times New Roman.ttf'),s)
def cal(y,m,name,paper,ink,red,top):
    im=Image.new('RGB',(600,860),paper); d=ImageDraw.Draw(im); d.rectangle((14,14,586,846),outline=ink,width=4); d.rectangle((24,24,576,836),outline=ink,width=1); d.text((300,70),top,font=F(46),fill=red,anchor='mm'); d.text((300,126),str(y),font=F(74),fill=ink,anchor='mm'); d.rectangle((60,172,540,470),outline=ink,width=3); r=random.Random(y)
    for i in range(900): x,yy=r.uniform(64,536),r.uniform(176,466); L=r.uniform(6,30); d.line((x,yy,x+L,yy-L*.25),fill=ink if (yy-320)**2/9e3+(x-300)**2/3e4<1.1 else tuple(int(a*.8) for a in paper),width=2)
    d.text((300,512),calendar.month_name[m].upper(),font=F(44),fill=ink,anchor='mm')
    for k,t in enumerate('S M T W T F S'.split()): d.text((78+k*74,566),t,font=F(28),fill=red if k==0 else ink,anchor='mm')
    for j,w in enumerate(calendar.Calendar(6).monthdayscalendar(y,m)):
        for k,n in enumerate(w):
            if n: d.text((78+k*74,612+j*42),str(n),font=F(32),fill=red if k==0 else ink,anchor='mm')
    im.filter(ImageFilter.GaussianBlur(.7)).save(o+name,quality=90)
cal(1900,12,'cal_1900.jpg',(196,176,132),(44,34,26),(122,36,26),'ALMANACK'); cal(1935,12,'cal_1935.jpg',(222,208,172),(30,34,44),(150,36,30),'COAL & COKE')
