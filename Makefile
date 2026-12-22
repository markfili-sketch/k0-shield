# One thread each: the programs already use one process per core.
export OPENBLAS_NUM_THREADS = 1
.PHONY: install test demo browser exp1 exp2 exp3 exp4 exp10 check figures paper logo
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
figures:
	python experiments/figures.py
paper:
	node paper/make_pdf.cjs
logo:
	python assets/logo/make.py
