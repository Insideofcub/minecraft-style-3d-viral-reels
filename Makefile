PYTHON ?= python3
.PHONY: demo preview test
demo: raster.so
	$(PYTHON) render.py
preview: raster.so
	$(PYTHON) render.py --sheet
test: raster.so
	$(PYTHON) -m unittest
raster.so: raster.cpp
	$(CXX) -O3 -std=c++17 -fPIC -shared $< -o $@
