import struct,hashlib,zlib,io,os,zipfile,datetime
from PIL import Image,ImageDraw,ImageFilter
"""Builds and signs Splitlane.apk from the web files, without the Android SDK.
Needs: pip install pillow cryptography
The signing key is read from SPLITLANE_KEY (default android/splitlane-key.pem). It is created if missing.
Keep it private and backed up: an update only installs over an app signed with the same key."""
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG='com.splitlane.ride';VC,VN=13,'3.2';OUT=os.path.join(ROOT,'android','Splitlane.apk')
le=struct.pack
# ---------- icon ----------
def icon():
    N=432*2;bg=Image.new('RGB',(N,N));d=ImageDraw.Draw(bg);h=int(N*.43)
    for y in range(h): v=int(205+30*y/h);d.line([(0,y),(N,y)],fill=(v,v+3,v+5))
    d.rectangle([0,h,N,N],fill=(44,54,34));d.polygon([(N*.49,h),(N*.51,h),(N*1.35,N),(-N*.35,N)],fill=(66,65,63))
    import random;random.seed(4)
    for x in range(-20,N+20,16):
        t=abs(x-N/2)/(N/2);H=18+t*150+random.random()*40*t;w=14+t*18
        d.polygon([(x-w,h+4),(x+w,h+4),(x+random.random()*6,h-H)],fill=(24,30,25))
    for a,b,w in((-.13,-.22,.012),(.12,.20,.012)): d.polygon([(N*(.5+a*.06),h),(N*(.5+a*.06)+2,h),(N*(.5+b*1.9+w*3),N),(N*(.5+b*1.9-w*3),N)],fill=(225,225,220))
    fg=Image.new('RGBA',(N,N));g=Image.new('RGBA',(N,N));e=ImageDraw.Draw(g)
    for s in(-1,1): e.polygon([(N*(.5+s*.05),N*.47),(N*(.5+s*.13),N*.47),(N*(.5+s*.30),N*.80),(N*(.5+s*.12),N*.80)],fill=(255,30,12,150))
    fg=Image.alpha_composite(fg,g.filter(ImageFilter.GaussianBlur(N*.018)));d=ImageDraw.Draw(fg);c=(17,18,20,255);X=lambda p:[(N*(.5+x),N*y) for x,y in p]
    for s in(-1,1):
        d.polygon(X([(s*.06,.49),(s*.13,.45),(s*.27,.42),(s*.23,.47),(s*.12,.53)]),fill=c)
        d.line(X([(s*.06,.635),(s*.25,.665)]),fill=c,width=int(N*.03));d.ellipse(X([(s*.22-.035,.63),(s*.22+.035,.70)]),fill=c)
        d.rounded_rectangle(X([(s*.145-.018,.622),(s*.145+.018,.646)]),6,fill=(225,25,14,255))
    d.polygon(X([(-.05,.46),(.05,.46),(.115,.52),(.125,.63),(.09,.70),(-.09,.70),(-.125,.63),(-.115,.52)]),fill=c)
    d.rounded_rectangle(X([(-.07,.525),(.07,.595)]),10,fill=(150,220,210,255));d.rectangle(X([(-.055,.54),(.03,.553)]),fill=(225,25,14,255))
    d.ellipse(X([(-.17,.66),(.17,1.05)]),fill=(74,74,79,255))
    r=lambda im:(lambda b:(im.resize((432,432),Image.LANCZOS).save(b,'PNG',optimize=True),b.getvalue())[1])(io.BytesIO())
    full=Image.alpha_composite(bg.convert('RGBA'),fg).convert('RGB');return r(bg),r(fg),full
# ---------- string pool / binary xml / arsc ----------
def pool(S,utf8=False):
    off=[];b=b''
    for s in S:
        off.append(len(b))
        if utf8: e=s.encode();b+=bytes([len(s),len(e)])+e+b'\0'
        else: b+=le('<H',len(s))+s.encode('utf-16le')+b'\0\0'
    b+=b'\0'*(-len(b)%4);h=28+4*len(S);return le('<HHIIIIII',1,28,h+len(b),len(S),0,256 if utf8 else 0,h,0)+b''.join(le('<I',o) for o in off)+b
NS='http://schemas.android.com/apk/res/android'
RID=dict(theme=16842752,label=16842753,icon=16842754,name=16842755,exported=16842768,screenOrientation=16842782,configChanges=16842783,drawable=16843161,minSdkVersion=16843276,versionCode=16843291,versionName=16843292,targetSdkVersion=16843376,allowBackup=16843392,glEsVersion=16843393,required=16843406,isGame=16843764,appCategory=16844101)
def axml(root):
    attrs=set();strs=set()
    def walk(n):
        strs.add(n[0])
        for k,t,v in n[1]:
            (attrs if k in RID else strs).add(k)
            if t=='s':strs.add(v)
        for c in n[2]:walk(c)
    walk(root);A=sorted(attrs,key=RID.get);S=A+sorted((strs|{NS,'android'})-set(A));ix={s:i for i,s in enumerate(S)}
    b=b'';NO=0xffffffff;node=lambda t,body:le('<HHIII',t,16,16+len(body),1,NO)+body
    b+=node(0x100,le('<II',ix['android'],ix[NS]))
    def emit(n):
        nonlocal b
        at=sorted(n[1],key=lambda a:RID.get(a[0],1<<32));x=le('<IIHHHHHH',NO,ix[n[0]],20,20,len(at),0,0,0)
        for k,t,v in at:
            raw=NO
            if t=='s':ty,d,raw=3,ix[v],ix[v]
            elif t=='b':ty,d=18,NO if v else 0
            else:ty,d={'i':16,'x':17,'r':1}[t],v
            x+=le('<IIIHBBI',ix[NS] if k in RID else NO,ix[k],raw,8,0,ty,d)
        b+=node(0x102,x)
        for c in n[2]:emit(c)
        b+=node(0x103,le('<II',NO,ix[n[0]]))
    emit(root);b+=node(0x101,le('<II',ix['android'],ix[NS]))
    rm=le('<HHI',0x180,8,8+4*len(A))+b''.join(le('<I',RID[a]) for a in A);body=pool(S)+rm+b
    return le('<HHI',3,8,8+len(body))+body
def arsc():
    vals=['res/ic.xml','res/bg.png','res/fg.png'];types=[('mipmap',[('ic_launcher',0)]),('drawable',[('ic_bg',1),('ic_fg',2)])]
    tp=pool([t for t,_ in types]);keys=[k for _,e in types for k,_ in e];kp=pool(keys);ch=b''
    for i,(t,es) in enumerate(types):
        ch+=le('<HHIBBHI',0x202,16,16+4*len(es),i+1,0,0,len(es))+b'\0\0\0\0'*len(es)
        cfg=le('<I',64)+b'\0'*60;hs=20+64;dat=b'';off=b''
        for k,v in es: off+=le('<I',len(dat));dat+=le('<HHIHBBI',8,0,keys.index(k),8,0,3,v)
        ch+=le('<HHIBBHII',0x201,hs,hs+len(off)+len(dat),i+1,0,0,len(es),hs+len(off))+cfg+off+dat
    nm=PKG.encode('utf-16le').ljust(256,b'\0');hs=288
    pk=le('<HHII',0x200,hs,hs+len(tp)+len(kp)+len(ch),0x7f)+nm+le('<IIIII',hs,len(types),hs+len(tp),len(keys),0)+tp+kp+ch
    vp=pool(vals);return le('<HHII',2,12,12+len(vp)+len(pk),1)+vp+pk
MF=('manifest',[('versionCode','i',VC),('versionName','s',VN),('package','s',PKG)],[
 ('uses-sdk',[('minSdkVersion','i',28),('targetSdkVersion','i',34)],[]),
 ('uses-permission',[('name','s','android.permission.VIBRATE')],[]),
 ('uses-feature',[('glEsVersion','x',0x30000),('required','b',True)],[]),
 ('application',[('label','s','Splitlane'),('icon','r',0x7f010000),('theme','r',16973834),('allowBackup','b',True),('isGame','b',True),('appCategory','i',0)],[
  ('activity',[('name','s',PKG+'.MainActivity'),('exported','b',True),('screenOrientation','i',10),('configChanges','x',0x3ff0)],[
   ('intent-filter',[],[('action',[('name','s','android.intent.action.MAIN')],[]),('category',[('name','s','android.intent.category.LAUNCHER')],[])])])])])
ADI=('adaptive-icon',[],[('background',[('drawable','r',0x7f020000)],[]),('foreground',[('drawable','r',0x7f020001)],[])])
# ---------- dex ----------
def dex():
    ME='L'+PKG.replace('.','/')+'/MainActivity;';ACT='Landroid/app/Activity;';WV='Landroid/webkit/WebView;';WS='Landroid/webkit/WebSettings;';WIN='Landroid/view/Window;';LP='Landroid/view/WindowManager$LayoutParams;';VW='Landroid/view/View;';BU='Landroid/os/Bundle;';CX='Landroid/content/Context;';STR='Ljava/lang/String;'
    F_w=(ME,WV,'w');F_n=(ME,'I','n');SP='Landroid/content/SharedPreferences;';ED='Landroid/content/SharedPreferences$Editor;';IF=0x72;mr=lambda v:[v<<8|0x0a];F_c=(LP,'I','layoutInDisplayCutoutMode')
    def inv(op,m,*r): r=list(r)+[0]*(5-len(r));n=len(m[2])+(1);return [((n<<4|r[4])<<8)|op,('m',m),r[3]<<12|r[2]<<8|r[1]<<4|r[0]]
    V,SU,DI=0x6e,0x6f,0x70;m=lambda c,n,a=(),r='V':(c,n,tuple(a),r);mro=lambda v:[v<<8|0x0c];c4=lambda v,k:[(k<<4|v)<<8|0x12];ii=lambda op,a,b,f:[(b<<4|a)<<8|op,('f',f)]
    code={}
    code['<init>']=((),0x10001,1,1,1,inv(DI,m(ACT,'<init>'),0)+[0x0e])
    T=4;B=5;c=inv(SU,m(ACT,'onCreate',[BU]),T,B)+inv(V,m(ACT,'getWindow',(),WIN),T)+mro(0)+[1<<8|0x13,0x80]+inv(V,m(WIN,'addFlags',['I']),0,1)
    c+=inv(V,m(WIN,'getAttributes',(),LP),0)+mro(1)+c4(2,1)+ii(0x59,2,1,F_c)+inv(V,m(WIN,'setAttributes',[LP]),0,1)
    c+=c4(2,3)+inv(V,m(ACT,'setVolumeControlStream',['I']),T,2)
    c+=[0<<8|0x22,('t',WV)]+inv(DI,m(WV,'<init>',[CX]),0,T)+ii(0x5b,0,T,F_w)+inv(V,m(WV,'getSettings',(),WS),0)+mro(1)+c4(2,1)
    c+=inv(V,m(WS,'setJavaScriptEnabled',['Z']),1,2)+inv(V,m(WS,'setDomStorageEnabled',['Z']),1,2)+c4(2,0)+inv(V,m(WS,'setMediaPlaybackRequiresUserGesture',['Z']),1,2)+[2<<8|0x13,100]+inv(V,m(WS,'setTextZoom',['I']),1,2)
    c+=[2<<8|0x15,0xff00]+inv(V,m(WV,'setBackgroundColor',['I']),0,2)+inv(V,m(ACT,'setContentView',[VW]),T,0)+c4(2,0)+inv(V,m(ACT,'getPreferences',['I'],SP),T,2)+mro(1)+[2<<8|0x1a,('s','b')]+c4(3,0)+inv(IF,m(SP,'getInt',[STR,'I'],'I'),1,2,3)+mr(3)+ii(0x59,3,T,F_n)
    c+=inv(IF,m(SP,'edit',(),ED),1)+mro(1)+[3<<8|0xd8,1<<8|3]+inv(IF,m(ED,'putInt',[STR,'I'],ED),1,2,3)+mro(1)+inv(IF,m(ED,'commit',(),'Z'),1)
    c+=ii(0x52,3,T,F_n)+[(1<<4)<<8|0x71,('m',m(STR,'valueOf',['I'],STR)),3]+mro(3)+[2<<8|0x1a,('s','file:///android_asset/index.html#')]+inv(V,m(STR,'concat',[STR],STR),2,3)+mro(2)+inv(V,m(WV,'loadUrl',[STR]),0,2)+[0x0e]
    code['onCreate']=((BU,),4,6,2,3,c)
    c=inv(SU,m(ACT,'onWindowFocusChanged',['Z']),2,3)
    body=inv(V,m(ACT,'getWindow',(),WIN),2)+mro(0)+inv(V,m(WIN,'getDecorView',(),VW),0)+mro(0)+[1<<8|0x13,5894]+inv(V,m(VW,'setSystemUiVisibility',['I']),0,1)
    code['onWindowFocusChanged']=(('Z',),1,4,2,2,c+[3<<8|0x38,2+len(body)]+body+[0x0e])
    for n in('onPause','onResume'):
        code[n]=((),4,2,1,1,inv(SU,m(ACT,n),1)+ii(0x54,0,1,F_w)+inv(V,m(WV,n),0)+[0x0e])
    # a normal exit clears the failed-launch count back to the mode that worked
    code['onPause']=((),4,5,1,3,inv(SU,m(ACT,'onPause'),4)+ii(0x54,0,4,F_w)+inv(V,m(WV,'onPause'),0)+c4(0,0)+inv(V,m(ACT,'getPreferences',['I'],SP),4,0)+mro(0)+inv(IF,m(SP,'edit',(),ED),0)+mro(0)+[1<<8|0x1a,('s','b')]+ii(0x52,2,4,F_n)+inv(IF,m(ED,'putInt',[STR,'I'],ED),0,1,2)+mro(0)+inv(IF,m(ED,'commit',(),'Z'),0)+[0x0e])
    ms={(ME,n,v[0],'V') for n,v in code.items()};fs=set();ss={'MainActivity.java'};ts={ME,ACT}
    for v in code.values():
        for x in v[5]:
            if isinstance(x,tuple):{'m':ms,'f':fs,'t':ts,'s':ss}[x[0]].add(x[1])
    sh=lambda r,a:''.join('L' if x[0] in'L[' else x for x in(r,)+a)
    for M in ms:ts|={M[0],M[3],*M[2]};ss|={M[1],sh(M[3],M[2])}
    for f in fs:ts|={f[0],f[1]};ss.add(f[2])
    ss|=ts;S=sorted(ss);si={s:i for i,s in enumerate(S)};Ty=sorted(ts,key=si.get);ti={t:i for i,t in enumerate(Ty)}
    Pr=sorted({(M[3],M[2]) for M in ms},key=lambda p:(ti[p[0]],[ti[a] for a in p[1]]));pi={p:i for i,p in enumerate(Pr)}
    Fs=sorted(fs,key=lambda f:(ti[f[0]],si[f[2]],ti[f[1]]));fi={f:i for i,f in enumerate(Fs)};Ms=sorted(ms,key=lambda M:(ti[M[0]],si[M[1]],pi[(M[3],M[2])]));mi={M:i for i,M in enumerate(Ms)}
    ix={'m':mi,'f':fi,'t':ti,'s':si}
    o_s=0x70;o_t=o_s+4*len(S);o_p=o_t+4*len(Ty);o_f=o_p+12*len(Pr);o_m=o_f+8*len(Fs);o_c=o_m+8*len(Ms);o_d=o_c+32;D=bytearray();pos=lambda:o_d+len(D)
    def al():
        while pos()%4:D.append(0)
    def ul(n):
        r=b''
        while 1:
            x=n&127;n>>=7
            if n:r+=bytes([x|128])
            else:return r+bytes([x])
    cof={};al();cstart=pos()
    for n,(a,fl,regs,ins,outs,c) in code.items():
        al();cof[n]=pos();w=[ix[x[0]][x[1]] if isinstance(x,tuple) else x for x in c];D+=le('<HHHHII',regs,ins,outs,0,0,len(w))+b''.join(le('<H',x) for x in w)
    tl={}
    for r,a in Pr:
        if a and a not in tl:
            al();tl[a]=pos();D+=le('<I',len(a))+b''.join(le('<H',ti[x]) for x in a)
    tstart=min(tl.values());so=[]
    for s in S:so.append(pos());D+=ul(len(s))+s.encode()+b'\0'
    cd=pos();vi=sorted((mi[(ME,n,v[0],'V')],n) for n,v in code.items() if n!='<init>');D+=ul(0)+ul(2)+ul(1)+ul(len(vi))+ul(min(fi[F_w],fi[F_n]))+ul(2)+ul(abs(fi[F_w]-fi[F_n]))+ul(2)+ul(mi[(ME,'<init>',(),'V')])+ul(0x10001)+ul(cof['<init>']);pv=0
    for i,n in vi:D+=ul(i-pv)+ul(code[n][1])+ul(cof[n]);pv=i
    al();mp=pos();items=[(0,1,0),(1,len(S),o_s),(2,len(Ty),o_t),(3,len(Pr),o_p),(4,len(Fs),o_f),(5,len(Ms),o_m),(6,1,o_c),(0x2001,len(code),cstart),(0x1001,len(tl),tstart),(0x2002,len(S),so[0]),(0x2000,1,cd),(0x1000,1,mp)]
    D+=le('<I',len(items))+b''.join(le('<HHII',t,0,n,o) for t,n,o in items)
    I=b''.join(le('<I',x) for x in so)+b''.join(le('<I',si[t]) for t in Ty)+b''.join(le('<III',si[sh(*p)],ti[p[0]],tl.get(p[1],0)) for p in Pr)+b''.join(le('<HHI',ti[f[0]],ti[f[1]],si[f[2]]) for f in Fs)+b''.join(le('<HHI',ti[M[0]],pi[(M[3],M[2])],si[M[1]]) for M in Ms)+le('<IIIIIIII',ti[ME],1,ti[ACT],0,si['MainActivity.java'],0,cd,0)
    size=o_d+len(D);rest=le('<IIIIII',size,0x70,0x12345678,0,0,mp)+b''.join(le('<II',n,o) for n,o in((len(S),o_s),(len(Ty),o_t),(len(Pr),o_p),(len(Fs),o_f),(len(Ms),o_m),(1,o_c),(len(D),o_d)))+I+bytes(D)
    sg=hashlib.sha1(rest).digest();return b'dex\n035\0'+le('<I',zlib.adler32(sg+rest))+sg+rest
# ---------- zip + v2 signature ----------
def build():
    bg,fg,_=icon();A=ROOT+os.sep;files=[('AndroidManifest.xml',axml(MF),1),('classes.dex',dex(),1),('resources.arsc',arsc(),0),('res/ic.xml',axml(ADI),1),('res/bg.png',bg,0),('res/fg.png',fg,0),('assets/index.html',open(A+'index.html','rb').read(),1),('assets/game.js',open(A+'game.js','rb').read(),1),('assets/pwa.js',open(A+'pwa.js','rb').read(),1)]
    b=io.BytesIO();z=zipfile.ZipFile(b,'w')
    for n,d,c in files:
        i=zipfile.ZipInfo(n,(2026,12,28,0,0,0));i.compress_type=8 if c else 0;i.create_system=0
        if not c:p=-(b.tell()+30+len(n)+6)%4;i.extra=le('<HHH',0xD935,2+p,4)+b'\0'*p
        z.writestr(i,d)
    z.close();return b.getvalue()
def sign(raw):
    from cryptography.hazmat.primitives.asymmetric import rsa,padding;from cryptography.hazmat.primitives import hashes,serialization as se;from cryptography import x509;from cryptography.x509.oid import NameOID
    K=os.environ.get('SPLITLANE_KEY',os.path.join(ROOT,'android','splitlane-key.pem'))
    if not os.path.exists(K):
        k=rsa.generate_private_key(65537,2048);n=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Splitlane')]);t=datetime.datetime(2026,1,1)
        ct=x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key()).serial_number(x509.random_serial_number()).not_valid_before(t).not_valid_after(t.replace(year=2056)).sign(k,hashes.SHA256())
        open(K,'wb').write(k.private_bytes(se.Encoding.PEM,se.PrivateFormat.PKCS8,se.NoEncryption())+ct.public_bytes(se.Encoding.PEM))
    pem=open(K,'rb').read();k=se.load_pem_private_key(pem,None);ct=x509.load_pem_x509_certificate(pem);e=raw.rfind(b'PK\5\6');cs,co=struct.unpack('<II',raw[e+12:e+20]);parts=[raw[:co],raw[co:co+cs],raw[e:]]
    h=[hashlib.sha256(b'\xa5'+le('<I',len(p[i:i+(1<<20)]))+p[i:i+(1<<20)]).digest() for p in parts for i in range(0,len(p),1<<20)];dg=hashlib.sha256(b'\x5a'+le('<I',len(h))+b''.join(h)).digest()
    L=lambda x:le('<I',len(x))+x;AL=0x0103;sd=L(L(le('<I',AL)+L(dg)))+L(L(ct.public_bytes(se.Encoding.DER)))+L(b'');sig=k.sign(sd,padding.PKCS1v15(),hashes.SHA256());pub=k.public_key().public_bytes(se.Encoding.DER,se.PublicFormat.SubjectPublicKeyInfo)
    v2=L(L(L(sd)+L(L(le('<I',AL)+L(sig)))+L(pub)));pr=le('<QI',4+len(v2),0x7109871a)+v2;n=len(pr)+24;blk=le('<Q',n)+pr+le('<Q',n)+b'APK Sig Block 42'
    eo=bytearray(raw[e:]);eo[16:20]=le('<I',co+len(blk));return raw[:co]+blk+raw[co:e]+bytes(eo)
if __name__=='__main__':
    a=sign(build());open(OUT,'wb').write(a);print(len(a))
