cd /home/claude/champ; rm -f pv/post_*.jpg; python3 post.py $1 && python3 sheet.py /tmp/s.jpg pv/post_*.jpg && python3 -c "
from PIL import Image
i=Image.open('/tmp/s.jpg'); i.thumbnail((2500,1150)); i.save('/tmp/s.jpg',quality=92)"
