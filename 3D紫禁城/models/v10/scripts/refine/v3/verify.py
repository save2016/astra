import sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v3')
from common import *

files=[QY,BH,BJ,ROOT+'/gardens/yuanmingyuan/yuanmingyuan_refined.blend',ROOT+'/surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang_refined.blend',ROOT+'/surroundings/nanyuan/nanyuan_refined.blend']
for f in files:
 bpy.ops.wm.open_mainfile(filepath=f)
 print('FILE',f)
 print('CAMS',[(o.name,o.data.clip_start) for o in bpy.data.objects if o.type=='CAMERA'])
 for font in bpy.data.fonts:
  if font.filepath and font.filepath!='<builtin>':
   print('FONT',font.filepath,os.path.exists(bpy.path.abspath(font.filepath)),bool(font.packed_file))
 if f==QY:
  o=bpy.data.objects['Qingyiyuan_bridge_arches']
  # Count openings by ray casting horizontally through the bridge.
  br=Q17
  a=Vector((*br['a'],0));b=Vector((*br['b'],0));L=(b-a).length;u=(b-a)/L;n=Vector((-u.y,u.x,0))
  openings=0;prev=False
  for i in range(2001):
   x=L*i/2000
   origin=a+u*x+n*20;origin.z=1.0
   hit=False
   for ob in [o,bpy.data.objects['Qingyiyuan_SeventeenArch_deck'],bpy.data.objects['Qingyiyuan_SeventeenArch_arch_lining']]:
    ok,*_=ob.ray_cast(origin,-n,distance=40)
    hit=hit or ok
   op=not hit
   if op and not prev:openings+=1
   prev=op
  print('Q17 openings at z=1',openings,'property',o.get('arch_count'))
  d=bpy.data.objects['Qingyiyuan_SeventeenArch_deck']
  print('Q17 deck z',min(v.co.z for v in d.data.vertices),max(v.co.z for v in d.data.vertices))
  lawn=bpy.data.objects['Qingyiyuan_lawn']
  bm=bmesh.new();bm.from_mesh(lawn.data)
  print('lawn nonmanifold',sum(not e.is_manifold for e in bm.edges))
  bm.free()
 if f in (QY,BH):
  print('BRIDGES',[(o.name,o.get('arch_count'),[m.name for m in o.data.materials]) for o in bpy.data.objects if o.type=='MESH' and o.get('arch_count')])
 if f==BJ:
  hs=[o for o in bpy.data.objects if o.type=='MESH' and o.data.name.startswith('Hutong_')]
  print('HUTONG',len(hs),Counter(o.data.name for o in hs),'meshes',len(bpy.data.meshes))
 if 'yuanmingyuan' in f:
  o=bpy.data.objects.get('Label_长春园')
  print('LABEL',o.location[:],tuple(math.degrees(v) for v in o.rotation_euler))
