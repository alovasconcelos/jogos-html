import sys,os;os.chdir('/home/claude/tools');sys.path.insert(0,'.')
from capa import *
O='/home/claude/port/pwa/deu-ruim/icones/';os.makedirs(O,exist_ok=True)
def ic(z,f,s):
    im=cena(1024,1024,[('CYBRE1',.5,1.02+ (1-z)*-.1,z,0,.03)],760);im.resize((s,s),Image.LANCZOS).save(O+f)
ic(.98,'icone-512.png',512);ic(.98,'icone-192.png',192);ic(.98,'apple-touch-icon.png',180);ic(.80,'icone-maskable-512.png',512)
