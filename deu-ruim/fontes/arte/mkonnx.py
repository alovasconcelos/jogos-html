import zipfile,pickle,collections,numpy as np,onnx,sys
from onnx import helper as h,TensorProto as T,numpy_helper as nh
def loadpth(p):
    z=zipfile.ZipFile(p);root=[n for n in z.namelist() if n.endswith('data.pkl')][0][:-8]
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*a:(np.lib.stride_tricks.as_strided(st[off:],size,[x*st.itemsize for x in stride]).copy() if size else st[off])
            if n=='OrderedDict': return collections.OrderedDict
            if n.endswith('Storage'): return {'FloatStorage':np.float32,'HalfStorage':np.float16}[n]
            raise pickle.UnpicklingError(m+n)
        def persistent_load(s,pid): return np.frombuffer(z.read(root+'data/'+pid[2]),pid[1])
    d=U(z.open(root+'data.pkl')).load()
    return d.get('params_ema',d.get('params',d))
N=[];I=[];c=[0]
def t(): c[0]+=1;return 't%d'%c[0]
def init(a): n=t();I.append(nh.from_array(np.asarray(a),n));return n
def op(o,i,**k): r=t();N.append(h.make_node(o,i,[r],**k));return r
def conv(P,k,x): return op('Conv',[x,init(P[k+'.weight'].astype(np.float32)),init(P[k+'.bias'].astype(np.float32))],pads=[1]*4,kernel_shape=[3,3])
def save(out,f):
    g=h.make_graph(N+[h.make_node('Identity',[out],['y'])],'g',[h.make_tensor_value_info('x',T.FLOAT,[1,3,'h','w'])],[h.make_tensor_value_info('y',T.FLOAT,[1,3,'H','W'])],I)
    m=h.make_model(g,opset_imports=[h.make_opsetid('',13)]);m.ir_version=8;onnx.save(m,f)
def rs(x,s): return op('Resize',[x,'',init(np.array([1,1,s,s],np.float32))],mode='nearest',nearest_mode='floor',coordinate_transformation_mode='asymmetric')
def compact(p,f):
    P=loadpth(p);x='x';ks=sorted({int(k.split('.')[1]) for k in P})
    for k in ks:
        w=P['body.%d.weight'%k]
        if w.ndim==4: x=conv(P,'body.%d'%k,x)
        else: x=op('PRelu',[x,init(w.astype(np.float32).reshape(-1,1,1))])
    x=op('DepthToSpace',[x],blocksize=4,mode='CRD');save(op('Add',[x,rs('x',4)]),f)
def rrdb(p,f):
    P=loadpth(p);nb=len({k.split('.')[1] for k in P if k.startswith('body.')});L=lambda x:op('LeakyRelu',[x],alpha=.2);s2=init(np.float32(.2))
    ft=conv(P,'conv_first','x');b=ft
    for i in range(nb):
        r0=b
        for j in (1,2,3):
            fs=[b]
            for k in range(1,6):
                y=conv(P,'body.%d.rdb%d.conv%d'%(i,j,k),op('Concat',fs,axis=1) if k>1 else b)
                fs.append(L(y) if k<5 else y)
            b=op('Add',[op('Mul',[fs[-1],s2]),b])
        b=op('Add',[op('Mul',[b,s2]),r0])
    ft=op('Add',[ft,conv(P,'conv_body',b)])
    ft=L(conv(P,'conv_up1',rs(ft,2)));ft=L(conv(P,'conv_up2',rs(ft,2)));save(conv(P,'conv_last',L(conv(P,'conv_hr',ft))),f)
for fn,p,f in ((compact,'realesr-general-x4v3.pth','gen.onnx'),(rrdb,'RealESRGAN_x4plus.pth','rrdb.onnx'),(rrdb,'RealESRGAN_x4plus_anime_6B.pth','anime.onnx')):
    N.clear();I.clear();fn(p,f)
