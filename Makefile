export LC_ALL=en_US.UTF-8
export LANG=en_US.UTF-8
export LC_TYPE=en_US.UTF-8

NEWMAN:= $(shell newman --version 2> /dev/null)


help:
	@echo "Makefile for wi-orm-ms"
	@echo "When running any of run commands ensure that you have activated your python virtual environment"
	@echo "\033[33;36m"
	@echo "init			Install required packages."
	@echo "runserver		Run fastapi server 5000"
	@echo "runtests		Run pytests"
	@echo "installnewman		Install newman"
	@echo "runlocalnewman		Run local newman"
	@echo "runstagnewman		Run stage newman"
	@echo "runprodnewman		Run prod newman"

init:
	git init -q
	pip install -r app/requirements/development.txt --trusted-host pypi.workindia.in
	pre-commit install

runserver:
	export FLAVOUR=dev && python3 app/main.py runserver

runtests:
	cd app/ && python3 -m pytest tests/ && cd ..

installnewman:
	if [ -z "$(NEWMAN)" ]; then \
		brew install newman; \
	fi

runlocalnewman: installnewman
	cd tests && ./runtests.sh local && cd ..

runstagnewman: installnewman
	cd tests && ./runtests.sh stag && cd ..

runprodnewman: installnewman
	cd tests && ./runtests.sh prod && cd ..
