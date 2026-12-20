# SPDX-License-Identifier: MIT
"""Integrate the pinned 26C60 Photos/WindowServer frontend and the XR10 trial.
Run on already-prepared Objective-C++ sources. Inputs are byte-pinned and
no upstream or SDK source is shipped by this tool.
"""
import hashlib
from pathlib import Path
import sys

def pinned(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit("frontend does not match pinned input: " + str(path))
    return data.decode().splitlines(keepends=True)

previous = pinned(sys.argv[1], "4c88c40edd1926da0cae8b9b5e84cb8e5a7304287ff560d72eb89b186cc7a851")
photos = pinned(sys.argv[2], "cad7fefd40da78975ca1a1e8a5530ebb39d207d20d3619410e53c83a7e2f26c7")
edits = {}
def old(first, last):
    return ''.join(previous[first-1:last])
def above(line, source):
    edits[line] = edits.get(line, '') + source
def method(lines, i):
    assert lines[i-1].startswith('- (')
    first = next(k for k in range(i-1,i+17) if '{' in lines[k])
    end = next(k for k in range(first,len(lines)) if lines[k].rstrip('\n')=='}')
    return ''.join(lines[i-1:first+1]), first+1, end+1

# The two shadow acquisition selectors have a different argument order.
# Keep those selectors distinct. Do not share legacy pixel tags with the
# receipt protocol. Both classes are always allocated zero-filled.
def legacy(text):
    return text.replace('->_xrWidth','->_legacyWidth')
def once(needle, text):
    idx = [i+1 for i,x in enumerate(photos) if x.startswith(needle)]
    assert len(idx)==1,(needle,idx)
    above(idx[0],text)

once('@interface NMV2IoSurfaceShadowRoot :',old(2228,2318))
once('@interface NMV2Texture :','')
above(8708,old(8636,8636))
once('    uint32_t _xrFmt;', '    unsigned _xrFormat;\n    size_t _legacyWidth;\n')
above(2602,old(2677,2687))
above(6351,legacy(old(6425,6613))+'\n')
above(12858,legacy(old(12779,13011))+'\n')
above(13101,legacy(old(13045,13190))+'\n')
# Leave the new Photos and WindowServer bodies intact. Other processes
# keep the previous entry points and data conversion rules.
routes = [(7358,7296),(7485,7471),(13012,12858),(13191,13101),(13224,13257),
          (24811,25148),(25307,25653),(31412,31821),(31420,31828),
          (31869,32273),(32380,32798),(32404,32820),(33119,33598),(35801,36279)]
for a,b in routes:
    x,i,j=method(previous,a)
    y,k,l=method(photos,b)
    if a==7358:
        y=''.join(q for q in y.splitlines(True) if 'xrOwner:' not in q)
    assert x.split()==y.split(), (x,y)
    body=legacy(old(i+1,j-1))
    above(k+1,'    if (!photos_policy::localXR()) {\n'+body+'    } else {\n')
    above(l,'    }\n')

assert 'return _desc.pixelFormat;' in photos[12230-1]
photos[12230-1]=old(12155,12155)
above(31467,old(31138,31138))
above(31468,'    if (!photos_policy::localXR()) return x1exr::enabled() ? YES : NO;\n')
assert 'supportsExtendedXR10Formats' in photos[37681-1]
# Don't add the old public selector to Photos or WindowServer.
photos[37681-1]=photos[37681-1].replace('supportsExtendedXR10Formats','supportsPublicXR10Formats')
photos[37682-1]=photos[37682-1].replace('!photos_policy::localXR()', 'photos_policy::localXR()')
out=''.join(edits.get(i,'')+s for i,s in enumerate(photos,1))
assert out.count('x1exr::')==''.join(previous).count('x1exr::')
assert '<<<<<<<' not in out
Path(sys.argv[3]).write_text(out)
print('Matched both pinned frontends. Preserved XR10 calls:',out.count('x1exr::'))
print('Combined source SHA256:', hashlib.sha256(out.encode()).hexdigest())
