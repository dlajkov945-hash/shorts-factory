#!/bin/bash
# run.sh имя кадров : компилирует, рендерит двумя частями параллельно, склеивает со звуком
n=$1; N=$2; cd /home/claude/nemo; mkdir -p seg/$n
export OMP_NUM_THREADS=1
h=$((N/2))
./bin/$n 0 $h seg/$n/a.mp4 & ./bin/$n $h $N seg/$n/b.mp4 & wait
printf "file 'a.mp4'\nfile 'b.mp4'\n" > seg/$n/l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i seg/$n/l.txt -i snd/$n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/$n.mp4 && ffprobe -v error -show_entries format=duration,size -of csv=p=0 out/$n.mp4
