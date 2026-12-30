# assemble: frames + mix -> mp4, then print the checks
cd /tmp/claude-0/s/587167104265/scratchpad; n=$(ls 3d/fr/*.jpg | wc -l); [ $n = 2406 ] || { echo "only $n frames"; exit 1; }
ffmpeg -v error -y -framerate 30 -i 3d/fr/%05d.jpg -i mix.wav -af "loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000" -c:v libx264 -preset fast -crf 19 -maxrate 7500k -bufsize 15M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709" -c:a aac -b:a 192k -movflags +faststart -t 80.2 "$1"
