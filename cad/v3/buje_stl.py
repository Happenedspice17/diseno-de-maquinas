"""P17: buje roscado 3/4"-12. La rosca se toma del montaje 05 (impreso y probado)."""
import sys, numpy as np, trimesh
sys.path.insert(0, "/home/claude/prensa")
import prensa_c2 as pc
m = trimesh.load("/home/claude/stl_in/05_montaje_Dremel_3300_rosca_3-4-12.stl")
m.apply_translation((0, 0, pc.Z_BJ0 - 10.0))           # rosca del 05: z 10..30 -> z 10.5..30.5
prof = [[0, pc.Z_BJ0], [pc.D_BUJE / 2, pc.Z_BJ0], [pc.D_BUJE / 2, pc.Z_BJC], [pc.D_NECK / 2, pc.Z_BJN], [pc.D_NECK / 2, pc.Z_BJ1], [0, pc.Z_BJ1]]
rev = trimesh.creation.revolve(np.array(prof), sections=180)
b = trimesh.boolean.intersection([m, rev], engine="manifold")
b.apply_translation((0, 0, -pc.Z_BJ0))
print("watertight", b.is_watertight, np.round(b.bounds, 2).tolist(), "cm3", round(b.volume / 1000, 2))
for z in (2, 10, 19.5):
    s = b.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
    print(z, sorted(tuple(np.round([np.hypot(e[:, 0], e[:, 1]).min(), np.hypot(e[:, 0], e[:, 1]).max()], 2)) for e in s.discrete))
b.export("/home/claude/prensa/out/STL/P17_buje_roscado_8250.stl")
