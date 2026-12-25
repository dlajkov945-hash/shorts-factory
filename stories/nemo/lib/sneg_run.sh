cd /home/claude/nemo;mkdir -p seg/sneg
python3 src/sneg_film.py 0 760 seg/sneg/a.mp4 & python3 src/sneg_film.py 760 1455 seg/sneg/b.mp4 & wait
printf "file 'a.mp4'\nfile 'b.mp4'\n" > seg/sneg/l.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i seg/sneg/l.txt -i snd/sneg.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/sneg.mp4
