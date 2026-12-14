#!/bin/bash
# run inside b/itNNN after gwrite/parts: markers -> classes, css
sed -i 's/<p>§C§/<p class="bb-center">/;s/<p>§V§/<p class="bb-verse">/;s/<p>§E§/<p class="bb-epi">/;s/<p>§S§/<p class="bb-epi-src">/;s/<p>§D§/<p class="bb-dateline">/' src/text/*.xhtml
sed -i 's|<p>§H§\(.*\)</p>|<h3 class="bb-scene">\1</h3>|;s/<p>§P§/<p class="bb-speaker">/;s/<p>§T§/<p class="bb-stage">/;s/<p>§K§/<p class="bb-scene-cast">/;s/<p>§G§/<p class="bb-setting">/' src/text/*.xhtml
grep -q 'p.bb-verse' src/css/local.css 2>/dev/null || cat >> src/css/local.css <<'C'
p.bb-epi{text-indent:0;font-style:italic;margin:1.6em 1.5em .3em 2.5em;font-size:.95em}
p.bb-epi-src{text-indent:0;text-align:right;margin:0 1.5em 1.8em 2.5em;font-size:.9em}
p.bb-verse{text-indent:0;margin:.8em 0 .8em 2em;text-align:left}
p.bb-center{text-align:center;text-indent:0;margin-top:1.2em}
C
grep -q 'p.bb-speaker' src/css/local.css || cat >> src/css/local.css <<'C'
p.bb-speaker{text-align:center;text-indent:0;font-variant:small-caps;letter-spacing:.05em;margin:1em 0 .2em;page-break-after:avoid;break-after:avoid}
p.bb-stage{text-align:left;text-indent:0;margin:.3em 0}
p.bb-scene-cast,p.bb-setting{text-align:center;text-indent:0;margin:.2em 0 1em}
p.bb-setting{font-style:italic}
h3.bb-scene{text-align:center;font-size:1em;font-weight:normal;font-variant:small-caps;letter-spacing:.08em;margin:1.6em 0 .5em;page-break-after:avoid;break-after:avoid}
C
