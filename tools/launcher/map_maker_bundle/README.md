# Test 2 packaging changes

This directory contains the launcher integration, editor styling and synthetic test adjustments. The full application and game engine source are outside the scope of this repository.

The packaging script requires the original December 15 V1.0 TEST archive with SHA-256 `ee2d2b2551b3ae73a4ad06f3d493916a6a46455c93707d4ddf4f264e40707184`. It reuses the compiled editor and runtime from that specific distribution. Test 2 is the output. The path tests run without the original archive.

From the repository root with Python 3.12 in a virtual environment, run the following commands.

```powershell
python -m unittest discover -s tests/launcher -v
python -m pip install -r tools/launcher/map_maker_bundle/requirements.txt
python tools/launcher/map_maker_bundle/build.py ORIGINAL.zip ../DW1-Paired-Test-2
python -I tools/launcher/map_maker_bundle/verify_package.py "../DW1-Paired-Test-2/Map Maker/DW1MapMaker.exe" -v
```

Use a new output directory. Only verify trusted packages because the verifier loads their code. Rebuilt ZIP timestamps may vary.
