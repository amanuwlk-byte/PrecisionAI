"""Downscale textures and quantize normals for a smaller glTF 2.0 GLB.
Run: python optimize_glb.py input.glb assets/precision-brain-optimized.glb
"""
import copy, io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

def chunk(data, kind):
    data += b' ' * ((4 - len(data) % 4) % 4) if kind == b'JSON' else b'\0' * ((4 - len(data) % 4) % 4)
    return struct.pack('<I4s', len(data), kind) + data

def run(src, dst):
    data=Path(src).read_bytes()
    assert data[:4]==b'glTF' and struct.unpack_from('<I',data,4)[0]==2
    at=12; json_data=None; bin_data=None
    while at<len(data):
        n,t=struct.unpack_from('<I4s',data,at);at+=8
        if t==b'JSON':json_data=json.loads(data[at:at+n])
        if t==b'BIN\0':bin_data=data[at:at+n]
        at+=n
    assert json_data is not None and bin_data is not None
    doc=copy.deepcopy(json_data)
    # Preserve materials, mesh, transforms, texture coordinates and UV layout.
    # All new bufferViews will be tightly packed.
    views=doc['bufferViews']
    pieces=[]
    for idx, view in enumerate(views):
        piece=bin_data[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]
        # Original model uses float normals in buffer view 2.
        if any(a.get('bufferView')==idx and a.get('type')=='VEC3' and a.get('count')==902286 and a.get('componentType')==5126 for a in doc['accessors']):
            normals_acc=[a for a in doc['accessors'] if a.get('bufferView')==idx and a.get('type')=='VEC3' and a.get('count')==902286 and a.get('componentType')==5126]
            # Position shares same type/count, so distinguish by mesh NORMAL attribute index.
            normal_acc_idx=doc['meshes'][0]['primitives'][0]['attributes']['NORMAL']
            if doc['accessors'][normal_acc_idx]['bufferView']==idx:
                arr=np.frombuffer(piece,dtype='<f4').reshape(-1,3)
                piece=np.round(np.clip(arr,-1,1)*32767).astype('<i2').tobytes()
                doc['accessors'][normal_acc_idx]['componentType']=5122
                doc['accessors'][normal_acc_idx]['normalized']=True
                doc['accessors'][normal_acc_idx].pop('min',None)
                doc['accessors'][normal_acc_idx].pop('max',None)
                doc.setdefault('extensionsUsed',[])
                if 'KHR_mesh_quantization' not in doc['extensionsUsed']:doc['extensionsUsed'].append('KHR_mesh_quantization')
                view.pop('byteStride',None)
        for img_idx,img in enumerate(doc.get('images',[])):
            if img.get('bufferView')==idx:
                im=Image.open(io.BytesIO(piece)).convert('RGBA')
                target=2048 if img_idx==0 else 1024
                if max(im.size)>target:
                    scale=target/max(im.size)
                    im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
                output=io.BytesIO();im.save(output,format='PNG',optimize=True,compress_level=9)
                piece=output.getvalue()
                img['mimeType']='image/png'
        pieces.append(piece)
    out=bytearray()
    for view,piece in zip(views,pieces):
        while len(out)%4:out.append(0)
        view['byteOffset']=len(out)
        view['byteLength']=len(piece)
        out.extend(piece)
    doc['buffers'][0]['byteLength']=len(out)
    j=json.dumps(doc,separators=(',',':')).encode('utf-8')
    payload=chunk(j,b'JSON')+chunk(bytes(out),b'BIN\0')
    Path(dst).parent.mkdir(parents=True,exist_ok=True)
    Path(dst).write_bytes(b'glTF'+struct.pack('<II',2,12+len(payload))+payload)
    print('Optimized',Path(src).stat().st_size,'->',Path(dst).stat().st_size,'bytes')
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
