# finish.sh picture.mp4 sound.wav out.mp4 : evens out the sound and joins it to the picture, in the form phones and WeChat like
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$2")
F="acompressor=threshold=-24dB:ratio=2:attack=15:release=250,afade=t=in:d=0.05,afade=t=out:st=$((D-0.8)):d=0.8"
M=$(ffmpeg -hide_banner -i "$2" -af "$F,loudnorm=I=-18:TP=-2:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { print -r -- "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])" }
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -af "$F,loudnorm=I=-18:TP=-2:LRA=9:linear=true:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=48000" -c:v libx264 -preset slow -crf 18 -maxrate 10M -bufsize 20M -profile:v high -level 4.2 -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -t $D -movflags +faststart "$3"
