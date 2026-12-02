#!/bin/bash
# Builds the site from src/: index.html + 404.html, plus a copy at every route so clean addresses
# (jackwalkerux.github.io/portfolio-v2/quarters) load directly. Edit src/site.html, then run ./build.sh
set -e
cd "$(dirname "$0")"
{ cat src/head.html; cat src/site.html; printf '</body>\n</html>\n'; } > index.html
cp index.html 404.html
for r in quarters national-park-service savannah-parking nest-thermostat amazon-music stewart-title bandcamp-testing \
         beyond-ux beyond-ux/graphic-design beyond-ux/fridge-research beyond-ux/print-work beyond-ux/industrial-design \
         brand about lab classic; do
  mkdir -p "$r"; cp index.html "$r/index.html"
done
python3 -c "
import re;s=open('index.html').read();m=re.findall(r'<script>(.*?)</script>',s,re.S);open('/tmp/v2-check.js','w').write(max(m,key=len))"
node --check /tmp/v2-check.js && echo "BUILD OK"
