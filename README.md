# 3D prints

Things I've designed for around the house and workshop. Each folder has print-ready STL files. Most also have STEP files for editing, and many have the CadQuery source.

**Gallery:** https://lankawithanage.github.io/3d-prints/

| Design | Test status |
|---|---|
| [Stacking ring for rocks glasses (81 mm rim)](models/glass-stacking-ring) | Fit confirmed: rim groove and 79.6 mm pocket |
| [ESP32-CAM desk stand with ball joint (OV5640)](models/esp32-cam-desk-stand) | Printed and assembled. The post in this upload has a small fix that hasn't been reprinted |
| [Raspberry Pi Zero camera stand with ball joint](models/pi-zero-camera-stand) | Printed and in use. Revised head and post not separately confirmed |
| [Print-in-place clearance test (0.15 to 0.40 mm)](models/clearance-test) | Printed and used to tune my printer |
| [Espresso cup tree for 6 cups and saucers](models/espresso-cup-tree) | All 3 parts printed. Final assembly and loading not confirmed yet |
| [Tea cup tree for 8 cups and saucers](models/tea-cup-tree) | Most parts printed. Not confirmed assembled and loaded. S-post and pillar have a small fix |
| [Ramekin stacking plate, row of 3](models/ramekin-stacking-plate) | Earlier version's pockets confirmed. This version's rim groove not confirmed yet |
| [Cable management box for power strips (381 mm)](models/cable-management-box) | Finished print not confirmed yet |
| [Strong wall hook for bags, prints on its side](models/strong-bag-hook) | Load not confirmed yet |
| [Tiny caliper clip for 1/4 in pegboard (1.4 g)](models/caliper-pegboard-clip) | Fit not confirmed yet |
| [Wall plate for Bose Solo 5 soundbar](models/bose-solo-5-wall-plate) | Not printed yet |
| [Hanging ring for round plant pots (164 to 174 mm)](models/pot-hanger-ring) | Not printed yet |
| [Fluted base cup for a soap dispenser (70 mm)](models/fluted-soap-dispenser-cup) | Not printed yet |
| [Stepped remote caddy with 3 slots](models/stepped-remote-caddy) | My last printed version. No fit notes recorded |
| [Remote control box with 6 slots](models/six-slot-remote-box) | My last printed version. No fit notes recorded |
| [Slim honeycomb letter holder](models/letter-holder) | Rebuilt from my printed version. The rebuild hasn't been printed |
| [Dish rack for 7 plates](models/dish-rack-7-plates) | My third version. No fit notes recorded |
| [Wide angled phone stand](models/phone-stand) | My last printed version. No fit notes recorded |
| [Raspberry Pi Zero 2 W case with camera cover](models/pi-zero-2w-case) | Base version 5, lid and camera cover version 2. No fit notes recorded |
| [Triangular window blind guide](models/window-blind-guide) | Rebuilt from my fifth version. The rebuild hasn't been printed |
| [Narrow vacuum crevice nozzle (35.6 mm outside, 32 mm inside)](models/vacuum-crevice-nozzle) | Rebuilt from my second version. The rebuild hasn't been printed |
| [Snap-in pegboard bin](models/pegboard-bin) | My last printed version. No fit notes recorded |
| [Snap-in pegboard holder for pencils and leads](models/pegboard-pencil-holder) | My last printed version. No fit notes recorded |
| [Snap-in pegboard ring for a mini vacuum](models/pegboard-mini-vac-ring) | My last printed version. No fit notes recorded |

## Changing a design

In folders with a `.py` script, most sizes are at the top of it. With Python 3.10 or newer:

```
pip install cadquery trimesh
cd models/glass-stacking-ring
python glass_stacker.py
```

## About

The parts were designed around my own measurements. Some I drew in Fusion 360, and others were written as CadQuery code with AI help. Each page says which. Pictures are 3D renders. Parts that carry weight should be tested gently before you rely on them.

## Licence

[CC BY 4.0](LICENSE). Credit "Lanka With" with a link to this page or to my [Printables](https://www.printables.com/@LankaWithana_1868364) or [Thingiverse](https://www.thingiverse.com/lankawithanage) profile.
