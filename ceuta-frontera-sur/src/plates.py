import rasterio, numpy as np
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
from rasterio.enums import Resampling
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/30/S/TE"
DETAIL=(-5.42,35.84,-5.20,35.97)
SCENES={"d2021":"2021/5/S2B_30STE_20210513_1_L2A","dpre":"2026/7/S2B_30STE_20260716_0_L2A","dpost":"2026/8/S2A_30STE_20260802_0_L2A"}
def read(scene, box, shape):
    chans=[]
    for b in ["B04","B03","B02"]:
        with rasterio.open(f"{B}/{scene}/{b}.tif") as src:
            bb=transform_bounds("EPSG:4326",src.crs,*box)
            win=from_bounds(*bb,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,out_shape=shape,resampling=Resampling.average)
            chans.append(a.astype(np.float32))
    return np.stack(chans,-1)
out={}
for k,p in SCENES.items():
    out[k]=read(p.replace("S2B_30STE_20210513_1_L2A","S2B_30STE_20210513_1_L2A"),DETAIL,(1100,1900)); print(k,out[k].shape)
# overview: whole tile at lower resolution, latest clean scene
TILE=(-6.33,35.11,-5.09,36.13)
out["overview"]=read(SCENES["dpost"],TILE,(1100,1100)); print("overview")
np.savez_compressed("plates.npz",**out)
