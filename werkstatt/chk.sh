cd /home/user/wurdest-du-eher/werkstatt/$1
python3 ../wyr/wyr.py cfg.json prev.mp4 1.0 >/dev/null
L=$(python3 -c "
import json;d=json.load(open('prev.mp4.timeline.json'));print(','.join(str(round(r['t0']+r['reveal']-0.3,2)) for r in d['timeline']))")
python3 ../wyr/wyr.py cfg.json chk.mp4 $L >/dev/null
python3 -c "
from PIL import Image;import glob
L=sorted(glob.glob('chk.mp4_*.png')); W,H=270,480
sh=Image.new('RGB',(len(L)*W,H),'white')
for i,f in enumerate(L): sh.paste(Image.open(f).convert('RGB').resize((W,H)),(i*W,0))
sh.save('chksheet.jpg',quality=80)"
