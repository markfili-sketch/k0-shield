# One thread each: the programs already use one process per core.
export OPENBLAS_NUM_THREADS = 1
.PHONY: install test demo browser exp1 exp2 exp3 exp4 exp6 exp7 exp8 exp9 exp10 check figures paper logo
install:
	python -m pip install -r requirements.lock
	python -m pip install --no-deps -e .
test:
	python -m pytest -q
demo:
	python demo/build.py
	python usertest/build.py
browser:
	node demo/test/browser.cjs $(BROWSER)
	node usertest/browser.cjs $(BROWSER)
exp1:
	python experiments/exp1_run.py build/exp1 --seed 200000 --sizes 4500 700 700 700
	python experiments/exp1_analyze.py build/exp1
	python experiments/exp1_followup.py build/exp1
	diff -r results/exp1-main build/exp1
exp2:
	python experiments/exp2_run.py build/exp2 --seed 500000 --size 1000
	diff -r results/exp2-main build/exp2
exp3:
	python experiments/exp3_run.py build/exp3 --seed 700000 --size 1000
	diff -r results/exp3-main build/exp3
exp4:
	python experiments/exp4_run.py build/exp4 --seed 900000 --size 1000
	diff -r results/exp4-main build/exp4
exp6:
	python experiments/exp6_run.py build/exp6 --seed 3000000 --size 300
	diff -r results/exp6-main build/exp6
exp7:
	python experiments/exp7_run.py build/exp7 --seed 1400000 --size 1000
	python experiments/exp7_followup.py build/exp7
	diff -r results/exp7-main build/exp7
exp8:
	python experiments/exp8_run.py build/exp8 --seed 1600000 --size 1000
	diff -r results/exp8-main build/exp8
exp9:
	python experiments/exp9_run.py build/exp9 --seed 2000000 --size 4500 700
	python experiments/exp9_analyze.py build/exp9
	diff -r results/exp9-main build/exp9
exp10:
	python experiments/exp10_run.py build/exp10 --seed 1500000 --size 2000
	diff -r results/exp10-main build/exp10
check:
	python -m replication.check algebra results/exp1-main
	python -m replication.check spread results/exp1-main 40
	python -m replication.check checkers results/exp3-main 1000
	python -m replication.check detection results/exp2-main
	python -m replication.check separation results/exp4-main
	python -m replication.check early results/exp10-main
	python -m replication.check2 steered results/exp6-main 40
	python -m replication.check2 checkers results/exp7-main
	python -m replication.check2 reversible results/exp8-main 300
	python -m replication.check2 algebra results/exp9-main
	python -m replication.check2 spread results/exp9-main 40
figures:
	python experiments/figures.py
paper:
	node paper/make_pdf.cjs
logo:
	python assets/logo/make.py
