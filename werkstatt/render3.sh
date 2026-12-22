S=/home/user/wurdest-du-eher/werkstatt
v=$1; out=$2
cd $S/$v && python3 ../wyr/wyr.py cfg.json prev.mp4 1.0 >/dev/null && python3 ../wyr/wyr.py cfg.json video.mp4 >/dev/null && python3 ../wyr2/wyr2_audio.py cfg.json prev.mp4.timeline.json audio.m4a >/dev/null && cmp prev.mp4.timeline.json video.mp4.timeline.json && ffmpeg -v error -y -i video.mp4 -i audio.m4a -map 0:v -map 1:a -c copy -shortest -movflags +faststart /home/user/wurdest-du-eher/was_waehlst_du/$out && echo "OK $v $out $(ffprobe -v error -show_entries format=duration -of csv=p=0 /home/user/wurdest-du-eher/was_waehlst_du/$out)"
