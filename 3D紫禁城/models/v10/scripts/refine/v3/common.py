import bpy, math, bmesh, os, sys
from mathutils import Vector
from collections import defaultdict, Counter

ROOT='/workspace/Qing_Imperial_Palace'
QY=ROOT+'/gardens/qingyiyuan/qingyiyuan_refined.blend'
BH=ROOT+'/gardens/beihai_xiyuan/beihai_xiyuan_refined.blend'
BJ=ROOT+'/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend'

def components(o):
    me=o.data
    parent=list(range(len(me.vertices)))
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    for e in me.edges:
        a,b=e.vertices
        ra,rb=find(a),find(b)
        if ra!=rb: parent[rb]=ra
    comps=defaultdict(list)
    for i in range(len(me.vertices)):
        comps[find(i)].append(i)
    return list(comps.values())

def west():
    out=[]
    for i,t in enumerate([0.12,0.27,0.42,0.56,0.70,0.85]):
        x=-330-90*t
        y=120-t*880
        out.append(dict(name=f'WestDyke_{i+1}',a=(x-4,y-26),b=(x+4,y+26),w=7))
    return out

Q17=dict(name='SeventeenArch',a=(105,-520),b=(470,-560),w=9)
BEIHAI=dict(name='Beihai_YongAn',a=(-60,-90),b=(-60,-420),w=8)

def local(br,p):
    a=Vector((*br['a'],0)); b=Vector((*br['b'],0))
    d=b-a; L=d.length; u=d/L; n=Vector((-u.y,u.x,0))
    q=Vector((p.x,p.y,0))-a
    return q.dot(u)/L,q.dot(n),L

def select(o,br):
    res=[]
    mw=o.matrix_world
    for c in components(o):
        ws=[mw@o.data.vertices[i].co for i in c]
        ls=[local(br,p) for p in ws]
        L=ls[0][2]
        if all(-1.0/L <= t <= 1+1.0/L and abs(s)<=br['w']/2+0.6 for t,s,_ in ls) and max(p.z for p in ws)<40:
            res.append((c,ws))
    return res
