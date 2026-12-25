cd /home/claude/nemo;mkdir -p seg/find
python3 src/find.py 0 534 seg/find/a.mp4 & python3 src/find.py 534 1068 seg/find/b.mp4 & wait
printf "file 'a.mp4'\nfile 'b.mp4'\n" > seg/find/l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i seg/find/l.txt -i snd/find.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/find.mp4
