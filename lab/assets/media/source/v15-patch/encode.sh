#!/bin/sh
# إعادة بناء v15 من الإطارات المرقّعة في /tmp/v14q
# المواصفات: 1280x720، 24 إطار/ثانية، H.264 crf 23، faststart
ffmpeg -y -framerate 24 -i /tmp/v14q/f%05d.png \
  -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -movflags +faststart \
  v15-desktop.mp4
