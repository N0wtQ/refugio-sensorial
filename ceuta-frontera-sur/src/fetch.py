import rasterio, numpy as np, json
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
from PIL import Image
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/30/S/TE"
scenes={"2021":"2021/5/S2A_30STE_20210518_0_L2A","2026pre":"2026/7/S2B_30STE_20260729_0_L2A","2026post":"2026/8/S2A_30STE_20260802_0_L2A"}
# lon/lat window around El Tarajal + Ceuta isthmus
W=(-5.42,35.84,-5.20,35.97)
out={}
for k,p in scenes.items():
    s=p.split('/')[-1]
    bands=[]
    for b in ["B04","B03","B02"]:
        with rasterio.open(f"{B}/{p}/{b}.tif") as src:
            if k=="2021" and b=="B04": pass
            bb=transform_bounds("EPSG:4326",src.crs,*W)
            win=from_bounds(*bb,transform=src.transform).round_offsets().round_lengths()
            arr=src.read(1,window=win,out_shape=(1,1100,1900),resampling=rasterio.enums.Resampling.average)
            bands.append(arr.astype(np.float32))
            tf=src.window_transform(win)
    rgb=np.stack(bands,-1)
    out[k]=rgb
    print(k,rgb.shape,np.nanpercentile(rgb,[2,50,98]))
np.savez_compressed("scenes.npz",**out)
