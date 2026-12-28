# ESP32-CAM desk stand with ball joint (OV5640)

Desk stand for an ESP32-CAM on its MB base: vented head, clamping ball joint, hidden USB cable and lens cover.

![3D render](render_1.jpg)

Get it on [Printables](https://www.printables.com/model/1980340-esp32-cam-desk-stand-with-ball-joint-ov5640) or [Thingiverse](https://www.thingiverse.com/thing:7461313)

**Test status:** Printed and assembled. The post in this upload has a small fix that hasn't been reprinted

<!-- body -->

A tidy desk stand for an ESP32-CAM that stays plugged into its ESP32-CAM-MB USB base. The board stack sits in a honeycomb-vented head, a 16 mm ball joint sets the angle, and the USB cable runs down a groove in the post. A sliding cover closes over the lens. The lens sits about 22 cm above the desk.

I built it for an OV5640 autofocus camera with a 53 mm ribbon. The camera pocket takes a module body up to about 10 mm square.

## Parts

Print one of each: head, lid, lens slider, ball cup, ball stud, base and post.

## Hardware

- Lid: 2 × M2 heat-set inserts and 2 × M2×6 screws
- Ball cup: 3 × M2.5 heat-set inserts, 2 × M2.5×6 screws and 1 × M2.5×10 screw (clamp)

## Printing

- PETG, 0.2 mm layers, 4 walls, 25% gyroid, 5 mm brim, no supports
- Every part is already in its print orientation

## Assembly

1. Press the inserts into the ball cup and the lid bosses.
2. Screw the cup under the head floor.
3. Put the camera in the front pocket with its ribbon up, then lower the board in with the USB end at the back.
4. Hook the lid's back tab in and fit the two M2 screws.
5. Snap the ball into the cup, push the stud into the post, and push the post into the base with the grooves lined up.
6. Press the USB cable into the groove.

The camera sits ribbon-up, so you may need to flip the image in firmware (vflip / hmirror).

## What's been tested

The stand has been printed and assembled. In this upload I flattened one end of the post so it sits fully on the bed. The original end started 0.25 mm in the air. The fit in the base was checked in CAD, but the new post hasn't been printed.

## About this design

Designed around my own measurements and parts, with AI help writing the CadQuery CAD code. The pictures are 3D renders, not photos of the print.

## Licence

[CC BY 4.0](../../LICENSE): use, change or sell it, as long as you credit Lanka With.
