while pgrep -f "film.py jobs_" >/dev/null; do sleep 5; done
for p in s250 s430 tr; do ve/bin/python plate.py $p 100 24 2>&1 | grep -E "png r|Error:"; done
cd ov; for i in 0 1 2; do node o.mjs seq $i 3 & done; wait; cd ..
python3 asm.py && echo ASM_OK
