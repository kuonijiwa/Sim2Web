from bench import *
vendor=Path("F:/SIMULIA/EstProducts/2020/win_b64")
for k,stem in [("crankshaft","crankshaft_TCD_nodal_averaged_R2020"),("plate","abaqus_plate_single_R2020")]:
    for mode in ("corner","subdivide"):
        name=k+"_"+mode
        folder=TEMP/name
        folder.mkdir(exist_ok=True)
        shutil.copyfile(Path("C:/swv_r4_20261121/abaqus")/(k+".yaml"),folder/(k+".yaml"))
        run("export/"+name,[vendor/"code/bin/ABQLauncher.exe","python",ROOT/"tools/abaqus_odb_to_vtu.py",
            vendor/"Durability_resources/data/Abaqus"/(stem+".odb"),folder/(k+".vtu"),"--quadratic",mode],cwd=folder)
