from PIL import Image,ImageDraw,ImageFont,ImageChops
from pathlib import Path
import json

root=Path('/workspace/Qing_Imperial_Palace')
work=root/'refine/v3'
out=work/'comparisons'
out.mkdir(exist_ok=True)
font=ImageFont.truetype(str(Path(__file__).resolve().parents[3] / "fonts" / "NotoSerifCJK-Bold.ttc"),24)
dirs={
'qingyiyuan':'gardens/qingyiyuan',
'beihai_xiyuan':'gardens/beihai_xiyuan',
'jingshan_huangcheng_beijing':'surroundings/jingshan_huangcheng_beijing'}
items=[
('qingyiyuan','Cam_QY_03_Lake_Bridge',(.43,.45,.90,.73),'十七孔桥'),
('qingyiyuan','Cam_QY_04_WestDyke',(.34,.34,1,.70),'西堤桥'),
('qingyiyuan','Cam_QY_01_Aerial',(.36,.48,.76,.79),'清漪园俯瞰'),
('beihai_xiyuan','Cam_BH_02_Qionghuadao',(.58,.57,1,.90),'北海桥'),
('beihai_xiyuan','Cam_BH_01_Aerial',(.40,.43,.64,.70),'北海俯瞰'),
('jingshan_huangcheng_beijing','Cam_SB_06_Hutong',(0,.15,1,1),'北京胡同'),
('jingshan_huangcheng_beijing','Cam_SB_01_Beijing_Aerial',(.03,.20,.98,.99),'北京俯瞰'),
]
for key,d in dirs.items():
 for p in sorted((root/d/'stills_refined').glob('*.png')):
  a=Image.open(work/'before'/key/p.name).convert('RGB')
  b=Image.open(p).convert('RGB')
  diff=ImageChops.difference(a,b)
  import numpy as np
  arr=np.asarray(diff).astype('float')
  print(key,p.name,'mean diff',round(float(arr.mean()),3),'bbox',diff.getbbox())

for key,cam,box,title in items:
 ims=[]
 for p in [work/'before'/key/(cam+'.png'),root/dirs[key]/'stills_refined'/(cam+'.png')]:
  im=Image.open(p).convert('RGB');w,h=im.size
  cr=im.crop(tuple(round(v*(w if i%2==0 else h)) for i,v in enumerate(box)))
  scale=900/cr.width
  cr=cr.resize((900,round(cr.height*scale)),Image.Resampling.LANCZOS)
  ims.append(cr)
 w,h=ims[0].size
 canvas=Image.new('RGB',(w*2+12,h+48),(245,243,237))
 dr=ImageDraw.Draw(canvas)
 for i,im in enumerate(ims):
  x=i*(w+12)
  canvas.paste(im,(x,48))
  dr.text((x+14,7),f'{title} — '+('修改前' if i==0 else '修改后'),font=font,fill=(30,30,30))
 path=out/(cam+'_before_after.png')
 canvas.save(path)
 print(path)
