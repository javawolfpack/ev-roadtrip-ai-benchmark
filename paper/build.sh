#!/bin/sh
set -e
P=$1; F=$2; O=$P/out; mkdir -p $O
cp $F/fig1.pdf $F/fig2.pdf $O/
{ cat $P/head.tex $P/abstract.tex $P/body.tex; echo; cat $P/refs.tex; printf '%s\n' '\end{document}'; } > $O/main.tex
docker run --rm -u $(id -u):$(id -g) -v $O:$O --entrypoint sh pandoc/latex:latest -c "cd $O && pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null && pdflatex -interaction=nonstopmode -halt-on-error main.tex > build.log" || { tail -30 $O/main.log; exit 1; }
grep -c "Overfull" $O/main.log || true
grep -A2 "Overfull\|LaTeX Warning" $O/main.log | grep -v "^--" | head -20
