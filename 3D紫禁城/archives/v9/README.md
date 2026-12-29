# v9 原始分卷

[直接打开已解压的模型目录](../../models/v9/) · [查看最初的图片评审](../../v9阶段评审.md)

四个文件是同一个 ZIP 的连续字节分卷。前三卷各 24,000,000 字节（22.89 MiB），最后一卷 18,846,261 字节（17.97 MiB）。合并后共 90,846,261 字节。请保留全部四卷和原始顺序。

## 恢复原包

仅在需要复原交付 ZIP 时执行。在本目录中用 Python 3 运行以下代码，目标文件已存在时会停止，避免覆盖。日常打开模型无需执行。

```python
from pathlib import Path
from hashlib import sha256

name = "qing_refined_delivery_v9.zip"
data = b"".join(Path(f"{name}.part{i:02d}").read_bytes() for i in range(4))
if sha256(data).hexdigest() != "9189cd1ab75bdc887d6b002d64008757c3edef9c3730322c12f222e953790c17":
    raise ValueError("分卷内容不一致，请重新下载")
with open(name, "xb") as out:
    out.write(data)
```

## 分卷 SHA-256

```text
05f7baa7f715dd155be00804500e1a46ab120ba92930c18b03b88290d8687baf  qing_refined_delivery_v9.zip.part00
54e409827e21d6884dfdd0b4d53b6c6c7da394a5ab63c802053253a8ffe5d562  qing_refined_delivery_v9.zip.part01
3200262ba0a378aef4839a502d421c5339c7104de306ea29d8bf76a2ba0ced40  qing_refined_delivery_v9.zip.part02
0bc443383e333e748974f653434c78f99a688a7fc16dc77bb9c48a12e43a555a  qing_refined_delivery_v9.zip.part03
```
