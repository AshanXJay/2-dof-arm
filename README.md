# 2-DOF Pan-Tilt Laser Arm (SG90)

A direct-drive pan-tilt arm for 3D printing, modelled in FreeCAD. It holds a laser for visual servoing on a tabletop, with targets 30-50 cm away.

![Assembly](docs/assembly.png)

- **Pan:** an SG90 in the riser rotates the yoke about the vertical axis.
- **Tilt:** an SG90 in the yoke drives the cradle, with a fixed axle, printed as part of the cradle, supporting the other side.
- **Laser position:** the beam passes through the point where both axes cross, so aiming has no mechanical offset.
- **Height:** the tilt axis is 120 mm above the table.

## Files

| Path | Contents |
|---|---|
| `cad/arm_2dof.FCStd` | FreeCAD project: full assembly and parameter sheet |
| `cad/arm_2dof.py` | The model. All dimensions are at the top of this file |
| `cad/build_all.py` | Regenerates the FCStd, STEP and STL files |
| `cad/verify.py` | Design checks |
| `cad/render.py` | Regenerates the images in `docs/` |
| `stl/` | Print files, already in print orientation |
| `step/` | One STEP per part, plus the assembly (also opens in SolidWorks) |
| `software/` | Laptop vision (YOLO object and laser dot) and the Arduino servo controller; see [software/README.md](software/README.md) |

## Parts to print

Print `0_fit_test` first. Sizes are as printed. Weights are for solid PLA, so real prints will be lighter.

| File | Size (mm) | Solid weight | Orientation |
|---|---|---|---|
| `0_fit_test_print_first` | 76 x 38 x 5 | 15 g | Flat |
| `0_horn_fit_test` (optional, horn only) | 38 x 13 x 3 | 1.4 g | Flat |
| `0_laser_fit_test` (optional, laser only) | 19 x 23 x 8 | 3 g | Flat |
| `0_camera_fit_test` (optional, webcam clip only) | 38 x 46 x 20 | about 25 g | On its side |
| `1_base_plate` | 181 x 140 x 11 | about 190 g | Flat |
| `2_riser` | 92 x 92 x 83 | 120 g | Flange down |
| `3_pan_yoke` | 60 x 66 x 44 | 38 g | Plate down |
| `4_tilt_cradle` | 28 x 50 x 21 | 10 g | Floor down, support under the axle |
| `5_laser_holder` | 21 x 22 x 20 | 7 g | Front face down, pins sideways |
| `6_camera_stage` (for the webcam) | 38 x 46 x 40 | about 75 g | On its side |

**Suggested settings:** PLA, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 30% infill. Only the cradle's axle needs support. Elsewhere it should not be needed: the riser's internal cone and cable windows are 45 degrees, and the remaining overhangs are short bridges. Check the preview in your slicer.

## Other parts you need

| Item | Qty | Used for |
|---|---|---|
| SG90 servo with two-arm horn | 2 | Pan and tilt |
| M2 self-tapping screw, about 6 mm | 4, plus 4 supplied with the servos | Horns to printed parts; servo ears |
| M3 x 6 screw | 1 | Laser set screw |
| M4 screws or clamps | 2-4 | Fix the base to the table |
| Laser pointer, 13 mm diameter | 1 | Laser |
| Logitech C270 webcam | 1 | Camera, clipped onto the stage |
| Arduino Uno or Nano | 1 | Servo controller |
| 5 V supply, at least 1 A | 1 | Servo power (not from the Arduino's 5 V pin) |

## Assembly

![Exploded view](docs/exploded.png)

Centre both servos at 90 degrees with the Arduino before fitting the horns.

1. **Check the fit.** Try the servo, horn and laser in the fit-test piece (see below).
2. **Riser to base.** Align the riser's four flange holes over the four building-block pins on the base plate with the cable windows facing the side you want, and press it straight down until flush. Adjust `FLANGE_PIN_CL` in `cad/arm_2dof.py` if you want a tighter or looser fit.
3. **Pan servo.** Pass the plug down through the riser pocket and out of the lower window, rest the ears on the deck, and screw them into the slots.
4. **Yoke.** Screw a horn into the recess under the yoke, in the long slots. Press the horn onto the servo with the yoke facing the arrow on the base, then fit the centre screw through the hole in the yoke plate.
5. **Cradle.** Screw a horn into the outer recess. Ream the hole in the pivot arm with a 3 mm drill, remove the support from the axle, and check that the axle tip turns loosely in the hole.
6. **Fit the cradle first.** Before the tilt servo, lower the cradle between the arms, about 4 mm towards the servo arm, then slide it towards the pivot arm so the axle goes into the hole.
7. **Tilt servo last.** Push the servo, shaft first, through the window from outside, with the cradle level and the servo at 90 degrees, so the spline goes into the horn. The ears rest on the outer face of the arm; screw them into the slots from outside.
8. **Horn centre screw (optional).** With the laser holder off, a short screwdriver can reach it from inside the cradle. The servo and the axle shoulder hold the cradle in place without it.
9. **Laser.** Press the holder's two pins into the two holes in the cradle floor until the holder sits flat. It is a press fit; if it is loose, add a drop of glue in the holes. Slide in the laser so it is flush at the front, then gently tighten the set screw.
10. **Cables.** Route the tilt servo cable into the upper window and out of the lower one. Leave a loose loop of about 100 mm so it can follow the pan motion. Run the servos slowly the first time, in case anything catches.

11. **Camera stage.** Slide the stage onto the dovetail rail at the front of the base, from the front edge, and push it firmly home until the latch tongue at its front clicks into the pocket in the base. To remove it, lift the tongue tip with a fingernail and slide the stage forward.
12. **Webcam.** Hang the C270 clip over the stage like the top of a monitor: bar in the U slot, long leg down the back, camera facing the arrow. Press the bar down until the snap lips click over its edges. To remove it, spread the two slot walls with your thumbs and lift.

**Safety:** treat the laser as eye-unsafe. Keep the beam below eye level, and test with the laser unpowered first.

## The fit test

Print `0_fit_test` first. It takes little filament and tests every critical fit.

| Feature | Should feel like | If not, change this in `cad/arm_2dof.py` |
|---|---|---|
| Rectangular servo pocket | Slides in by hand, with no rocking | `CL_POCKET` (smaller if loose, larger if tight) |
| Ear slots | Ear holes line up over the slots | `SV_HOLE_SPACING` |
| Dual-arm horn recess (also in `0_horn_fit_test`) | Horn drops in with little play all round | `CL_HORN_W`, `HORN_TIP_LEN`, `HORN_ROOT_W` |
| Larger round hole, 13.2 mm (also `0_laser_fit_test`, with the set screw) | Laser slides in snugly; the set screw holds it without bending the plastic | `LASER_D`, `CL_BORE` |
| Smaller round hole, 3.1 mm | Axle tip turns loosely | `AXLE_TIP_D` |

## Changing the design

Edit the values at the top of `cad/arm_2dof.py`, then regenerate everything:

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/build_all.py
```

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd cad/verify.py
```

You can also open `cad/arm_2dof.py` in FreeCAD with Macro > Macros, and press Execute to rebuild the assembly with part colours.

The parts in the FCStd file are finished solids, not an editable feature history. To change a dimension, edit the script rather than the Spreadsheet sheet, which only lists the values. `build_all.py` saves the FCStd without part colours.

**Different laser:** only `5_laser_holder` needs reprinting, and the cradle if the holder pins move. For another diameter, change `LASER_D` and check the fit with `0_laser_fit_test`. The holder is open at the back. The inner cradle width is 31.5 mm.

## Design limits

- **Pan and tilt:** no collisions at any tested position across pan -90 to 90 and tilt -90 to 90, using a laser no longer than 12 mm. A longer laser sticks out of the back of the holder and could hit the yoke's rear wall at high up-tilt.
- **Downward aim:** the beam is blocked by the yoke plate at 39 degrees down, so the nearest reachable point on the table is about 15 cm from the pan axis. Targets at 30-50 cm need only 14-22 degrees.
- **Pan support:** the pan servo's own shaft carries the upper assembly. The riser's collar sits 0.8 mm below the turntable and only limits wobble. If it rubs, sand it down or increase `COLLAR_GAP`.

- **Webcam:** the camera hangs in front of the stage, below the beam. It blocks the beam only beyond about 30 degrees down, so the nearest reachable point on the table straight ahead becomes about 20 cm. Targets at 30-50 cm are unaffected; limit the tilt to about 25 degrees down in software so the laser never reaches the camera.
- **Webcam clip sizes:** the clip width, leg gap and leg lengths are measured. The bar and leg thickness and the head size around the clip are estimates (marked `est.` in `cad/arm_2dof.py`); print `0_camera_fit_test` first and adjust `CAM_BAR_T`, `LIP_IN` or `STAGE_D` if the snap is too tight or too loose.

## Where the dimensions came from

No parts were measured for this design. Published SG90 sizes disagree slightly between sellers, so the design allows for variation rather than relying on exact numbers.

| Dimension | Value used | Source |
|---|---|---|
| Body 22.7 x 12.1 x 27.1 mm, overall 32.4 x 12.1 x 30.7 mm, 2.2 mm ear holes | Used directly | [SG90 data sheet (Aus Electronics Direct)](https://www.auselectronicsdirect.com.au/assets/brochures/TA0132.pdf) |
| Body 22.8 x 12.2 mm | Cross-check | [Waveshare SG90](https://www.waveshare.com/sg90-servo.htm) |
| Spline about 4.5-4.8 mm | Cross-check | [Sunservo size chart](https://sunservo.com/blog/micro-servo-size-chart/) |
| Laser diameter 13 mm | Used directly | Measured on the owner's laser pointer |
| Ear thickness, ear height, ear hole spacing, shaft offset | Typical values, no published source found | Unverified: check with the fit test |
| All horn dimensions | Typical values, no published source found | Unverified: horns [have no common standard](https://hackaday.io/project/180210/log/200716) |

Features that absorb this variation:

- Ear screws go into slots, not fixed holes.
- Horn screws go into long slots, so they suit any hole position along the arm.
- The yoke and cradle horn recesses follow the SG90 dual-arm horn outline (the same shape as in the fit test). The cradle is shorter than the horn, so the arm tips run out past its ends.
- The axle tip can slide in the yoke. `AXLE_SHOULDER_GAP` takes up differences in servo and horn height; only the cradle needs reprinting.

Pan stack height depends on the unverified horn and ear values, which is why the collar gap is on the generous side.

## Design check results

`cad/verify.py` checks collisions at 35 pan and tilt positions, watertight meshes, bed fit (220 mm bed), beam path, assembly clearances, cradle assembly path, base-to-riser plug pin fit and webcam stage fit. These checks use the model's dimensions, so they do not replace test-fitting real parts. Nothing has been printed yet.
