
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY
from render_batch_stills import render_shots

SHOTS = [
    (429, "西苑三海水面除闪烁验证_410俯视同机位", CITY, (0.0, -120.0, 1580.0), (0.0, -80.0, 0.0), 30.0, False, "北京城"),
    (430, "西苑三海水面除闪烁验证_415斜视同机位", CITY, (420.0, -760.0, 420.0), (0.0, -40.0, 15.0), 32.0, False, "北京城"),
]
render_shots(33, SHOTS)
