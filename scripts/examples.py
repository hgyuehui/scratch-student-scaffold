"""Three original Scratch 3 projects. Run with a new output directory."""
from native import block as B, project, target, stack, save
from pathlib import Path
import sys,math

def svg(w,h,art):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{art}</svg>'

def night():
    sky='<rect width="480" height="360" fill="#142143"/><circle cx="400" cy="62" r="31" fill="#fff0bf"/><circle cx="388" cy="53" r="28" fill="#142143"/>'
    for i in range(58):
        sky+=f'<circle cx="{(i*133)%477}" cy="{(i*i*19)%214}" r="{0.6+i%3*.45}" fill="#b4dedd"/>'
    for i,col in enumerate(['#264066','#1c505f','#102f42']):
        pts=' '.join(f'{x},{int(218+39*i+25*math.sin(x/63+i*3))}' for x in range(0,481,8))
        sky+=f'<polygon points="0,360 {pts} 480,360" fill="{col}"/>'
    for i in range(24):
        x=(47*i)%480
        sky+=f'<path d="M{x} 360 q 0 -28 9 -{28+i%5*6}" fill="none" stroke="#317773" stroke-width="3"/>'
    return svg(480,360,sky)

bug=svg(72,72,'<circle cx="36" cy="39" r="32" fill="#e0ff72" opacity=".16"/><ellipse cx="21" cy="26" rx="14" ry="9" fill="#bbf5ec"/><ellipse cx="51" cy="26" rx="14" ry="9" fill="#bbf5ec"/><ellipse cx="36" cy="43" rx="16" ry="20" fill="#f4ff74"/><circle cx="36" cy="28" r="13" fill="#203351"/><path d="M30 19 L24 9 M42 19 L48 9" stroke="#203351" stroke-width="3"/><circle cx="31" cy="27" r="2" fill="white"/><circle cx="41" cy="27" r="2" fill="white"/>')
flag=B('event_whenflagclicked')
def say(msg):return B('looks_say',{'MESSAGE':msg})
def goto(x,y):return B('motion_gotoxy',{'X':x,'Y':y})
def rand(lo,hi):return B('operator_random',{'FROM':lo,'TO':hi})
def build(kind,out):
    p=project()
    data={}
    stage=target(p,data,'Stage',night(),240,180)
    star=target(p,data,'萤火虫',bug,36,36)
    if kind=='Firefly':
        stage['variables']['score']=['星光',0]
        field={'VARIABLE':['星光','score']}
        stack(star,[flag,B('data_setvariableto',{'VALUE':0},field),goto(0,0),say('点我 5 次，收集星光！')])
        score=[3,[12,'星光','score'],[4,'0']]
        win=B('operator_equals',{'OPERAND1':score,'OPERAND2':5})
        move=goto(rand(-180,150),rand(-115,100))
        stack(star,[B('event_whenthisspriteclicked'),B('control_if',{'CONDITION':B('operator_lt',{'OPERAND1':score,'OPERAND2':5}),'SUBSTACK':[B('data_changevariableby',{'VALUE':1},field),B('control_if_else',{'CONDITION':win,'SUBSTACK':[goto(0,0),say('集齐 5 点星光！点绿旗再玩一次')],'SUBSTACK2':[move,say(B('operator_join',{'STRING1':'已收集 ', 'STRING2':score}))]})]})],60,290)
    elif kind=='Flight':
        def glide(x,y):return B('motion_glidesecstoxy',{'SECS':1.5,'X':x,'Y':y})
        stack(star,[flag,goto(-185,-95),say('出发！'),glide(-65,55),say(''),glide(65,-60),glide(148,100),say('晚安，月亮！')])
    elif kind=='MoonQuiz':
        stack(star,[flag,say(''),B('sensing_askandwait',{'QUESTION':'有 3 只萤火虫，又飞来 2 只。现在有几只？'}),B('control_if_else',{'CONDITION':B('operator_equals',{'OPERAND1':B('sensing_answer'),'OPERAND2':'5'}),'SUBSTACK':[say('答对了！')],'SUBSTACK2':[say('想一想 3 加 2，点绿旗再试一次。')]})])
    else:raise ValueError(kind)
    save(p,data,out/(kind+'.sb3'))

if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    for kind in ['Firefly','Flight','MoonQuiz']:build(kind,out)
