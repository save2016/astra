from pathlib import Path
p=Path('/workspace/Qing_Imperial_Palace/refine/v3/hutongs.py')
s=p.read_text()
s=s.replace('sd=((ox+cx)/2-x)*(-dx/dist)+((oy+cy)/2-y)*(-dy/dist)','sd=((ox+cx)/2-x)*(dx/dist)+((oy+cy)/2-y)*(dy/dist)')
s=s.replace('3200-65+m','3200-65-m')
p.write_text(s)
